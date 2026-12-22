"""새 입상의 얼굴을 같은 인물의 실시간 리깅 얼굴로 바꾼다(눈·눈썹·코·입·볼·안경·귀·앞머리). 그림을 다시 그리지 않는다.

finish_sprites.py로 마감한 입상을 넣는다. 리깅 층을 두 배 크기로 겹쳐 얼굴 쪽만 떼어 내고, 크기·회전·이동만으로(찌그러뜨리지 않고)
새 입상의 얼굴 윤곽에 맞춰 얹는다. 얼굴 앞의 손은 새 입상 것을 다시 위에 얹는다.

몸과 옷은 살색과 칠(음영 경계·주황 띠·선 색)만 리깅 쪽으로 옮긴다. 옷 모양과 무늬는 바꾸지 않는다.

분할 모델은 그래픽 메모리를 많이 쓴다(약 3.6GB). 먼저 --cache <폴더> --parse-only로 한 프로세스에서 한 번만 돌리고, 그다음 합성은 CPU로 나눠 돌린다.

사용: python -I graft_rig_face.py --src <폴더> --out <새 폴더> --parser <checkpoint-18000.pt> [--config faces.json] [--only yujin]
faces.json: {"파일 이름": {"pose": "casual_pose01", "face": "neutral", "nudge": [dx, dy], "protect": [[x0,y0,x1,y1], ...], "shine": 0.6}} (1040x1560 좌표)
"""
import argparse, hashlib, json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import finish_sprites as F

FACE = [2, 3, 4, 5, 7, 8]          # 얼굴·눈·안경·귀·코·입
POSE = {"ria": "casual_pose01", "jihyun": "casual_pose02", "yujin": "casual_pose01", "seoyun": "casual_pose02"}
U = 2
HAIRS = [F.HAIR]


def over(dst, src):
    return src + dst * (1 - src[..., 3:])


def rig_layers(who, pose, face):
    """리깅 층을 2080x3120에 편다. 알파를 곱한 RGBA와 층 기록의 목록."""
    d = F.LIVE / who / "live" / pose
    m = json.loads((d / "live.json").read_text(encoding="utf-8"))
    out = []
    for r in m["layers"]:
        v = np.fromfile(d / r["mesh"], np.float32).reshape(-1, 4)
        im = F.load(d / (r.get("image") or "sheets/%s.png" % m["sheets"][r["sheet"] + "_" + face]))
        im = np.dstack([im[..., :3] * im[..., 3:], im[..., 3]])
        x0, x1, y0, y1 = v[:, 0].min() + 660, v[:, 0].max() + 660, v[:, 1].min(), v[:, 1].max()
        h, w = im.shape[:2]
        sx, sy = w / (x1 - x0), h / (y1 - y0)
        M = np.float32([[sx, 0, -x0 * sx + .5 * sx - .5], [0, sy, -y0 * sy + .5 * sy - .5]])
        out.append((r, cv2.warpAffine(im, M, (2080, 3120), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)))
    return out


def half(x):
    return cv2.resize(x, (x.shape[1] // 2, x.shape[0] // 2), interpolation=cv2.INTER_AREA)


def straight(x):
    return np.dstack([x[..., :3] / np.maximum(x[..., 3:], 1e-4), x[..., 3]]).clip(0, 1)


def biggest(m):
    n, lb, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    return lb == 1 + st[1:, 4].argmax() if n > 1 else m


def face_mask(part, alpha, who):
    ids = [k for k in FACE if k != 5] if who == "ria" else FACE
    return biggest(cv2.morphologyEx((np.isin(part, ids) & (alpha > .5)).astype(np.uint8), cv2.MORPH_CLOSE, F.disk(4)) > 0)


def gray(x):
    return F.gb((x[..., :3] * x[..., 3:] + .5 * (1 - x[..., 3:])).mean(-1), 1.2)


def fit(new, nf, hand, rig, rf):
    """rig 얼굴을 new 얼굴에 맞추는 크기·회전·이동(1040 좌표, rig = M·new). 윤곽 거리와 밝기 무늬를 함께 본다."""
    ys, xs = np.where(nf)
    c = np.array([xs.mean(), ys.mean()])
    ry, rx = np.where(rf)
    r0 = np.array([rx.mean(), ry.mean()])
    edge = lambda m: cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_GRADIENT, F.disk(1)) > 0
    near = cv2.dilate(hand.astype(np.uint8), F.disk(9)) > 0
    e = edge(nf) & ~near
    ey, ex = np.where(e)
    P = np.stack([ex, ey], 1).astype(np.float64)
    wt = np.where(P[:, 1] > c[1], 1.6, .5)                                   # 턱선을 더 중요하게
    dt = cv2.distanceTransform((~edge(rf)).astype(np.uint8), cv2.DIST_L2, 5)
    box = np.zeros_like(nf)
    y0, y1, x0, x1 = ys.min() - 25, ys.max() + 4, xs.min() - 12, xs.max() + 12
    box[y0:y1, x0:x1] = True
    by, bx = np.where(box & ~near)
    by, bx = by[::3], bx[::3]
    gn, gr = gray(new), gray(rig)
    vn = gn[by, bx] - gn[by, bx].mean()

    def mat(q):
        s, t = np.exp(q[2]), q[3]
        A = s * np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
        return np.column_stack([A, r0 + q[:2] - A @ c])

    def cost(q):
        M = mat(q)
        p = P @ M[:, :2].T + M[:, 2]
        d = cv2.remap(dt, p[:, 0].astype(np.float32)[None], p[:, 1].astype(np.float32)[None], cv2.INTER_LINEAR, borderValue=30)[0]
        g = np.stack([bx, by], 1) @ M[:, :2].T + M[:, 2]
        v = cv2.remap(gr, g[:, 0].astype(np.float32)[:, None], g[:, 1].astype(np.float32)[:, None], cv2.INTER_LINEAR)[:, 0]
        v = v - v.mean()
        ncc = (v * vn).sum() / np.sqrt((v * v).sum() * (vn * vn).sum() + 1e-9)
        return (np.minimum(d, 12) * wt).sum() / wt.sum() + 7 * (1 - ncc), ncc, d.mean()

    q = np.zeros(4)
    best = cost(q)[0]
    step = np.array([8, 8, .04, .04])
    while step[0] > .08:                                                     # 좌표별 직접 탐색
        moved = False
        for k in range(4):
            for sg in (1, -1):
                t = q.copy()
                t[k] += sg * step[k]
                v = cost(t)[0]
                if v < best - 1e-5:
                    q, best, moved = t, v, True
        if not moved:
            step = step / 2
    return mat(q), float(np.exp(-q[2])), float(np.degrees(q[3])), cost(q)[1:]


def fill_from(rgb, need, ok):
    _, lb = cv2.distanceTransformWithLabels((~ok).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(ok)
    ix = np.zeros(lb.max() + 1, int)
    ix[lb[ys, xs]] = np.arange(len(ys))
    src = rgb[ys[ix[lb]], xs[ix[lb]]]
    src = np.stack([F.gb(src[..., c], 2.5) for c in range(3)], -1)
    k = F.gb(need, .7)[..., None]
    return rgb * (1 - k) + src * k


SKIN_L = np.arange(48, 99, 3.)


def curve(px):
    """밝기별 살색(a, b)의 가운데 값."""
    out = []
    for c in (1, 2):
        v = np.array([np.median(px[abs(px[:, 0] - l) < 3.5, c]) if (abs(px[:, 0] - l) < 3.5).sum() > 40 else np.nan for l in SKIN_L])
        ok = ~np.isnan(v)
        v = np.interp(SKIN_L, SKIN_L[ok], v[ok])
        out.append(np.convolve(np.pad(v, 1, mode="edge"), (.25, .5, .25), "valid"))
    return out


def skin_px(img, part, ids):
    m = cv2.erode((np.isin(part, ids) & (img[..., 3] > .98)).astype(np.uint8), F.disk(2)) > 0
    px = F.lab(img[..., :3])[m]
    return px[(px[:, 0] > 48) & (px[:, 1] > 3) & (px[:, 1] < 30) & (px[:, 2] > 1) & (px[:, 2] < 24)]


def rig_skin(who, parse):
    """리깅 여러 포즈의 목·얼굴 살색. 볼터치는 뺀다."""
    px = []
    for q in POSES:
        x = F.rig_still(who, q)
        pt = parse(x)
        px.append(skin_px(x, pt, [9]))
        f = skin_px(x, pt, [2])
        lit = f[f[:, 0] > 80]
        px.append(np.concatenate([lit[lit[:, 1] < np.percentile(lit[:, 1], 45)][::3], f[f[:, 0] <= 80][::3]]))
    return curve(np.concatenate(px))


def match_skin(img, part, target, cfg):
    H, W = img.shape[:2]
    z = W / 1040
    L = F.lab(img[..., :3])
    own = curve(np.concatenate([skin_px(img, part, [9]), skin_px(img, part, [2])]))
    at = lambda cv, c: np.interp(L[..., 0], SKIN_L, cv[c])
    da, db = L[..., 1] - at(own, 0), L[..., 2] - at(own, 1)
    near = np.exp(-(np.maximum(np.hypot(da, db * .9) - 5, 0) / 3.5) ** 2) * np.clip((L[..., 0] - 46) / 8, 0, 1)
    near *= ~np.isin(part, [F.HAIR, 1, 3, 4]) & (img[..., 3] > 0)
    if "skin" in cfg:                       # 옷을 입은 그림: 살이 보이는 사각형 안에서만
        ok = np.zeros((H, W), np.float32)
        for x0, y0, x1, y1 in cfg["skin"]:
            ok[round(y0 * z):round(y1 * z), round(x0 * z):round(x1 * z)] = 1
        near = near * ok
    seed = cv2.morphologyEx((near > .6).astype(np.uint8), cv2.MORPH_OPEN, F.disk(1))
    n, lb, st, _ = cv2.connectedComponentsWithStats(seed)
    big = np.zeros(n, np.float32)
    big[1:] = st[1:, 4] >= 60
    near = near * cv2.dilate(big[lb], F.disk(2))
    w = F.gb(near, .8)
    O = L.copy()
    O[..., 1] += w * (at(target, 0) - at(own, 0))
    O[..., 2] += w * (at(target, 1) - at(own, 1))
    if cfg.get("bare"):                                             # 살 그림자의 잿빛: 리깅 살색보다 모자란 만큼 채운다
        flesh = w * np.isin(part, [9, 11, 12, 13, 14])
        for c in (1, 2):
            O[..., c] += flesh * np.clip(at(target, c - 1) - O[..., c] - 1, 0, None) * .85
    # 목·귀에 남은 주황 얼룩: 리깅 살색보다 진한 만큼만 누른다
    hot = F.gb(cv2.erode((np.isin(part, [5, 9]) & (img[..., 3] > .9)).astype(np.uint8), F.disk(1)), .8) * ramp(L[..., 0], 38, 50)
    for c, room in ((1, 3), (2, 2)):
        O[..., c] -= hot * np.clip(O[..., c] - at(target, c - 1) - room, 0, None) * .9
    ear = F.gb((part == 5) & (img[..., 3] > .9), .8) * ramp(L[..., 0], 38, 50)
    O[..., 0] += ear * (np.clip(66 - O[..., 0], 0, None) * .6 - np.clip(O[..., 0] - 88, 0, None) * .6)
    for c in (1, 2):
        O[..., c] += ear * (at(target, c - 1) - O[..., c]) * .8
    w = np.maximum(w, np.maximum(hot, ear))
    out = img.copy()
    k = np.clip(w * 4, 0, 1)[..., None]
    out[..., :3] = img[..., :3] * (1 - k) + cv2.cvtColor(O.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * k
    i = [int(np.abs(SKIN_L - v).argmin()) for v in (60, 75, 90)]
    return out, w, [[round(float(target[c][j] - own[c][j]), 1) for c in (0, 1)] for j in i]


def ramp(x, lo, hi):
    v = np.clip((x - lo) / (hi - lo), 0, 1)
    return v * v * (3 - 2 * v)


def soften(L, line, sl, sc, r, ss):
    """선을 넘지 않고, 색이 다른 천끼리 섞지 않으면서 음영 경계만 푸는 평균."""
    acc, tot = np.zeros_like(L), np.full(L.shape[:2], 1e-4, np.float32)
    free = (1 - line).astype(np.float32)
    H, W = free.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r:
                continue
            T = np.float32([[1, 0, dx], [0, 1, dy]])
            q = cv2.warpAffine(L, T, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
            f = cv2.warpAffine(free, T, (W, H), flags=cv2.INTER_NEAREST)
            d = q - L
            w = f * np.exp(-(dx * dx + dy * dy) / (2 * ss * ss) - d[..., 0] ** 2 / (2 * sl * sl)
                           - (d[..., 1] ** 2 + d[..., 2] ** 2) / (2 * sc * sc))
            acc += q * w[..., None]
            tot += w
    return acc / tot[..., None]


def rebuild(seed, limit, down):
    """재구성: seed를 limit을 넘지 않게 되살린다. 모양은 지키고 가는 조각만 사라진다."""
    k = np.ones((3, 3), np.uint8)
    for _ in range(400):
        n = np.maximum(cv2.erode(seed, k), limit) if down else np.minimum(cv2.dilate(seed, k), limit)
        if np.array_equal(n, seed):
            break
        seed = n
    return seed


def merge_folds(base, r):
    """폭이 2r보다 좁은 밝고 어두운 음영 조각을 둘레 음영에 합친다."""
    v = np.round(base * 2).clip(0, 200).astype(np.uint8)
    v = rebuild(cv2.erode(v, F.disk(r)), v, False)
    v = rebuild(cv2.dilate(v, F.disk(r)), v, True)
    return v.astype(np.float32) / 2


PLUM = ([8, 15, 22, 30, 38, 46, 60], [8, 12, 15, 17, 18, 18, 17], [-4, -6, -7.5, -8.5, -8.5, -7, -5])


def solid(m, r, z):
    """가는 선은 빼고 천 덩어리만 남긴 뒤 레이스 구멍까지 채운 자리."""
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, F.disk(round(2 * z)))
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, F.disk(round(r * z)))


def lingerie(img, part, stock_y, parse, straps=()):
    """한서윤 속옷은 짙은 자두색, 스타킹은 리깅 업무복 스타킹 색으로."""
    H, W = img.shape[:2]
    z = W / 1040
    L = F.lab(img[..., :3]).astype(np.float32)
    l, on = L[..., 0], img[..., 3] > .02
    yy = np.arange(H)[:, None] / z
    leg = np.isin(part, [14, 15, 16])
    body = (np.isin(part, [11, 13, 16]) | leg) & on
    top = solid(body & (l < 47) & (yy < stock_y), 5, z)
    top = (top > 0) & (l < 64) & body & (yy < stock_y)
    for x0, y0, x1, y1 in straps:                                   # 머리카락으로 잘못 잡힌 어깨끈
        q = (slice(round(y0 * z), round(y1 * z)), slice(round(x0 * z), round(x1 * z)))
        top[q] |= (l[q] < 55) & on[q]
    low = (solid(leg & on & (l < 66), 7, z) > 0) & (yy >= stock_y) & leg
    px = []
    for q in ("office_pose01", "office_pose02"):
        x = F.rig_still("seoyun", q)
        pt = parse(x)
        px.append(F.lab(x[..., :3])[(pt == 14) & (x[..., 3] > .98)])
    px = np.concatenate(px)
    g = np.arange(6, 62, 4.)
    rig = [np.array([np.median(px[abs(px[:, 0] - v) < 4, c]) for v in g]) for c in (1, 2)]
    for m, curve_ in ((top, PLUM), (low, (g, *rig))):
        w = F.gb(m, .9) * ramp(l, 1, 6)
        for c in (1, 2):
            goal = np.interp(l, curve_[0], curve_[c])
            L[..., c] += w * (goal - L[..., c])
    out = img.copy()
    k = np.clip((F.gb(top, .9) + F.gb(low, .9)) * 3, 0, 1)[..., None]
    out[..., :3] = img[..., :3] * (1 - k) + cv2.cvtColor(L, cv2.COLOR_LAB2RGB).clip(0, 1) * k
    return out


def even_cloth(img, part, dull, dark):
    """치마의 잿빛 조각을 같은 치마의 천 색으로: 채도가 dull보다 낮은 큰 덩어리만, 밝기는 dark배."""
    z = img.shape[1] / 1040
    L = F.lab(img[..., :3]).astype(np.float32)
    cloth = (part == 13) & (img[..., 3] > .02)
    sat = cv2.GaussianBlur(np.hypot(L[..., 1], L[..., 2]), (0, 0), 3 * z)
    m = cv2.morphologyEx((cloth & (sat < dull) & (L[..., 0] < 60)).astype(np.uint8), cv2.MORPH_OPEN, F.disk(round(5 * z)))
    n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.isin(lb, [i for i in range(1, n) if st[i, 4] > 1500 * z * z]).astype(np.uint8)
    m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, F.disk(round(8 * z))), F.disk(round(3 * z))) & cv2.dilate(cloth.astype(np.uint8), F.disk(2))
    px = L[cloth & (m == 0) & (sat > dull + 2)]
    g = np.arange(6, 66, 5.)
    k = F.gb(m, 1.2 * z)
    l = L[..., 0] * (1 - k * (1 - dark))
    for c in (1, 2):
        v = np.array([np.median(px[abs(px[:, 0] - q) < 5, c]) if (abs(px[:, 0] - q) < 5).sum() > 50 else np.nan for q in g])
        ok = ~np.isnan(v)
        L[..., c] += k * (np.interp(l, g[ok], v[ok]) - L[..., c])
    L[..., 0] = l
    out = img.copy()
    w = np.clip(k * 4, 0, 1)[..., None]
    out[..., :3] = img[..., :3] * (1 - w) + cv2.cvtColor(L, cv2.COLOR_LAB2RGB).clip(0, 1) * w
    return out


def fill_holes(img, part, biggest_hole):
    """머리카락 사이에 뚫린 작은 배경 구멍을 안쪽 머리색으로 메운다."""
    a = img[..., 3]
    z = img.shape[1] / 1040
    n, lb, st, _ = cv2.connectedComponentsWithStats((a < .6).astype(np.uint8), connectivity=4)
    sea = np.isin(lb, [i for i in range(1, n) if st[i, 4] > biggest_hole * z * z]).astype(np.uint8)
    far = cv2.distanceTransform(1 - sea, cv2.DIST_L2, 5)                  # 바깥 배경까지의 거리: 가는 머리가닥은 뭉개지 않게
    hair = (part == F.HAIR) & (a > .9)
    todo = np.zeros(a.shape, np.uint8)
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if area > biggest_hole * z * z or x == 0 or y == 0 or x + w == a.shape[1] or y + h == a.shape[0]:
            continue
        box = (slice(max(0, y - 6), y + h + 6), slice(max(0, x - 6), x + w + 6))
        m = (lb[box] == i).astype(np.uint8)
        ring = (cv2.dilate(m, F.disk(4)) > 0) & (cv2.dilate(m, F.disk(1)) == 0)
        if (part[box][ring] == F.HAIR).mean() > .97 and far[box][m > 0].min() > 7 * z:
            todo[box] |= m
    if not todo.any():
        return img, 0
    fat = cv2.dilate(todo, F.disk(round(2 * z)))
    L = F.lab(img[..., :3])
    ok = hair & (fat == 0) & (L[..., 0] < np.percentile(L[..., 0][hair], 55)) & (L[..., 0] > np.percentile(L[..., 0][hair], 12))
    out = img.copy()
    out[..., :3] = fill_from(img[..., :3], fat > 0, ok)
    out[..., 3] = np.maximum(a, F.gb(fat, .6))
    out[..., 3][todo > 0] = 1
    return out, int(cv2.connectedComponents(todo)[0] - 1)


def heal(img, rects):
    """지정한 작은 네모 안을 둘레 색으로 잇는다(머리 사이로 보이던 귀 조각 등). 다섯째 값이 있으면 그보다 밝은 둘레(살)는 쓰지 않는다."""
    if not rects:
        return img
    z = img.shape[1] / 1040
    m = np.zeros(img.shape[:2], np.uint8)
    rgb = (img[..., :3].clip(0, 1) * 255 + .5).astype(np.uint8)
    skip = np.zeros_like(m)
    for x0, y0, x1, y1, *lim in rects:
        q = (slice(round(y0 * z), round(y1 * z)), slice(round(x0 * z), round(x1 * z)))
        m[q] = 1
        if lim:
            r = round(8 * z)
            q = (slice(q[0].start - r, q[0].stop + r), slice(q[1].start - r, q[1].stop + r))
            skip[q] |= cv2.dilate((rgb[q].mean(-1) > lim[0]).astype(np.uint8), F.disk(1))
    calm = cv2.inpaint(rgb, m | skip, 3, cv2.INPAINT_TELEA).astype(np.float32) / 255
    g = np.clip(F.gb(m, 1.0) * 1.2, 0, 1)[..., None]
    out = img.copy()
    out[..., :3] = img[..., :3] * (1 - g) + calm * g
    return out


def clone(img, jobs):
    """작은 네모를 옆의 같은 결로 덮는다: x0, y0, x1, y1, dx, dy."""
    z = img.shape[1] / 1040
    for x0, y0, x1, y1, dx, dy in jobs or ():
        m = np.zeros(img.shape[:2], np.float32)
        m[round(y0 * z):round(y1 * z), round(x0 * z):round(x1 * z)] = 1
        m = F.gb(m, 1.6)[..., None]
        img = img * (1 - m) + np.roll(img, (-round(dy * z), -round(dx * z)), (0, 1)) * m
    return img


def comb(img, rects):
    """세로로 흐르는 머리 사이의 틈을 위아래 머리결을 이어서 메운다: x0, y0, x1, y1, 기울기(아래로 갈 때 x 이동)."""
    z = img.shape[1] / 1040
    for x0, y0, x1, y1, lean in rects or ():
        a, b = round(y0 * z), round(y1 * z)
        yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32)
        f = ((yy - a) / (b - a)).clip(0, 1)
        up = cv2.remap(img.astype(np.float32), xx - f * lean * z, np.full_like(xx, a), cv2.INTER_LINEAR)
        dn = cv2.remap(img.astype(np.float32), xx + (1 - f) * lean * z, np.full_like(xx, b), cv2.INTER_LINEAR)
        m = np.zeros(img.shape[:2], np.float32)
        m[a:b, :] = np.clip(np.minimum(xx - x0 * z, x1 * z - xx) / (2 * z) + .5, 0, 1)[a:b, :]
        w = (f * f * (3 - 2 * f))[..., None]
        img = img * (1 - m[..., None]) + (up * (1 - w) + dn * w) * m[..., None]
    return img


def taper(img, jobs):
    """뭉툭하게 끊긴 머리끝을 뾰족하게: edge(새 가장자리), over(덮을 바깥쪽 점들), at(뒤쪽 색을 뽑을 점)."""
    z, k = img.shape[1] / 1040, 8
    for j in jobs or ():
        x, y = (round(v * z) for v in j["at"])
        tone = np.median(img[y - 1:y + 2, x - 1:x + 2, :3].reshape(-1, 3), 0)
        e, o = np.float32(j["edge"]) * z, np.float32(j["over"]) * z
        x0, y0 = np.floor(np.vstack([e, o]).min(0)).astype(int) - 4
        w, h = np.ceil(np.vstack([e, o]).max(0)).astype(int) + 4 - (x0, y0)
        big = lambda q: np.round((q - (x0, y0) + .5) * k).astype(np.int32)
        m, ln = np.zeros((h * k, w * k), np.uint8), np.zeros((h * k, w * k), np.uint8)
        cv2.fillPoly(m, [big(np.vstack([e, o]))], 255)
        cv2.polylines(ln, [big(e)], False, 255, round(1.1 * z * k), cv2.LINE_AA)
        q = (slice(y0, y0 + h), slice(x0, x0 + w))
        img = img.copy()
        for a, c in ((m, tone), (ln, tone * .6)):
            a = F.gb(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, .5)[..., None]
            img[q][..., :3] = img[q][..., :3] * (1 - a) + c * a
    return img


def erase(img, polys):
    """떠 있는 머리카락 토막을 지운다(다각형, 1040 좌표)."""
    z = img.shape[1] / 1040
    for q in polys or ():
        m = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.round(np.float32(q) * z).astype(np.int32)], 1)
        img = img.copy()
        img[..., 3] *= 1 - F.gb(m, .6)
    return img


def ink(img, jobs):
    """조각을 지우며 사라진 윤곽선을 다시 긋는다: line(1040 좌표), rgb, width."""
    z, k = img.shape[1] / 1040, 4
    for j in jobs or ():
        ln = np.zeros((img.shape[0] * k, img.shape[1] * k), np.uint8)
        cv2.polylines(ln, [np.round((np.float32(j["line"]) * z + .5) * k).astype(np.int32)], False, 255, round(j.get("width", 1.4) * z * k), cv2.LINE_AA)
        a = F.gb(cv2.resize(ln, img.shape[1::-1], interpolation=cv2.INTER_AREA).astype(np.float32) / 255, .5)
        img = img.copy()
        img[..., :3] = img[..., :3] * (1 - a[..., None]) + np.float32(j["rgb"]) / 255 * a[..., None]
        img[..., 3] = np.maximum(img[..., 3], a)
    return img


def smooth_edges(img, part, reach=5.0):
    """계단처럼 각진 선과 윤곽을 선이 흐르는 방향으로만 고르게 편다(선을 가로질러 흐리지 않는다)."""
    H, W = img.shape[:2]
    z = W / 1040
    ys, xs = np.where(img[..., 3] > 0)
    q = (slice(max(0, ys.min() - 8), ys.max() + 9), slice(max(0, xs.min() - 8), xs.max() + 9))
    pm = np.dstack([img[..., :3] * img[..., 3:], img[..., 3]])[q].astype(np.float32)
    big = cv2.resize(pm, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    base = cv2.GaussianBlur(big, (0, 0), 1.2)
    gx, gy = cv2.Scharr(base, cv2.CV_32F, 1, 0) / 32, cv2.Scharr(base, cv2.CV_32F, 0, 1) / 32
    J = [cv2.GaussianBlur((u * v).sum(-1), (0, 0), 4.0 * z) for u, v in ((gx, gx), (gx, gy), (gy, gy))]
    d = np.sqrt((J[0] - J[2]) ** 2 + 4 * J[1] ** 2)
    ang = .5 * np.arctan2(2 * J[1], J[0] - J[2]) + np.pi / 2           # 선의 방향
    vx, vy = np.cos(ang).astype(np.float32), np.sin(ang).astype(np.float32)
    coh = d / (J[0] + J[2] + 1e-6)
    h, w = vx.shape
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    acc, tot = big.copy(), 1.0
    n, step = int(round(reach * z)), 2.0
    for sgn in (1, -1):
        px, py, ux, uy = X.copy(), Y.copy(), vx * sgn, vy * sgn
        for i in range(1, n + 1):
            px, py = px + ux * step, py + uy * step
            nx, ny = cv2.remap(vx, px, py, cv2.INTER_NEAREST), cv2.remap(vy, px, py, cv2.INTER_NEAREST)
            s = np.where(nx * ux + ny * uy < 0, -1, 1).astype(np.float32)
            ux, uy = nx * s, ny * s
            g = float(np.exp(-(i / (n * .55)) ** 2 / 2))
            acc += g * cv2.remap(big, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            tot += g
    k = ramp(coh, .55, .85) * ramp(np.sqrt(J[0] + J[2]), .004, .012)
    keep = np.isin(part[q], [3, 8]).astype(np.float32)                  # 눈동자와 입은 그대로
    k *= 1 - cv2.resize(F.gb(cv2.dilate(keep, F.disk(2)), 1.0), (w, h))
    # 가는 선 끝과 모서리: 앞뒤 색이 크게 다르면 약하게
    new = acc / tot
    k *= 1 - ramp(np.abs(new - big).max(-1), .22, .4)
    delta = cv2.resize((new - big) * k[..., None], (pm.shape[1], pm.shape[0]), interpolation=cv2.INTER_AREA)
    out = np.zeros_like(img)
    out[q] = straight((pm + delta).clip(0, 1))                       # 손대지 않은 자리는 원래 픽셀 그대로
    return out


def trim(img, part, pad=48):
    """인물이 있는 자리만 잘라 계산을 줄인다."""
    ys, xs = np.where(img[..., 3] > 0)
    return (slice(max(0, ys.min() - pad), ys.max() + pad), slice(max(0, xs.min() - pad), xs.max() + pad))


def match_paint(img, part, k=1.0, shine=0.0, glint=False, folds=1.0, z=None):
    """몸·옷의 칠을 리깅처럼: 날카로운 음영 조각을 풀고, 경계의 주황 띠와 번쩍임을 줄이고, 밝은 천 안쪽 선에 갈색을 준다."""
    a = img[..., 3]
    z = z or img.shape[1] / 1040
    L = F.lab(img[..., :3]).astype(np.float32)
    body = np.isin(part, [F.HAIR] + list(range(9, 19))) & (a > .5)
    near = F.gb(cv2.erode(body.astype(np.uint8), F.disk(1)), 1.0) * ramp(cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5), 2 * z, 5 * z)
    # 어두운 바지·스타킹의 흰 번쩍임: 가장 먼저 둘레 색으로
    l = L[..., 0]
    op = cv2.morphologyEx(l, cv2.MORPH_OPEN, F.disk(round(14 * z)))
    gl = (np.isin(part, [13, 14, 15]) & (l - op > 22) & (op < 32) & (F.gb(l < 38, 18 * z) > .5)
          & (np.hypot(L[..., 1], L[..., 2]) < 9)).astype(np.uint8)          # 무채색만: 체크무늬는 건드리지 않는다
    n, lb, st, _ = cv2.connectedComponentsWithStats(gl)
    pick = np.zeros(n, np.uint8)
    pick[1:] = [st[i, 4] > 12 * z * z and l[lb == i].max() > 75 for i in range(1, n)]
    gl = cv2.dilate(pick[lb], F.disk(round(2 * z)))
    if glint and gl.any():
        calm = cv2.inpaint((cv2.cvtColor(L, cv2.COLOR_LAB2RGB).clip(0, 1) * 255).astype(np.uint8), gl, 4, cv2.INPAINT_TELEA) / 255
        g = (F.gb(gl, .8) * .9)[..., None]
        L = L * (1 - g) + F.lab(calm.astype(np.float32)).astype(np.float32) * g
        l = L[..., 0]
    if shine:                                                       # 비닐처럼 번들거리는 천의 광택을 누른다
        op = F.gb(cv2.morphologyEx(cv2.morphologyEx(l, cv2.MORPH_CLOSE, F.disk(round(3 * z))), cv2.MORPH_OPEN, F.disk(round(16 * z))), 5 * z)
        thin = cv2.dilate(((l - cv2.morphologyEx(l, cv2.MORPH_OPEN, F.disk(round(3 * z)))) > 8).astype(np.uint8), F.disk(1))
        on = F.gb(np.isin(part, [11, 13]) & (thin == 0), .8)          # 가는 파이핑과 단추 테는 그대로
        up_ = np.clip(l - op - 2, 0, None)
        L[..., 0] = l = l - up_ * shine * on
        cloth = np.isin(part, [11, 13]) & (a > .9)
        for c in (1, 2):
            tint = np.median(L[..., c][cloth & (l > 58) & (l < 78)])                         # 희게 뜬 자리는 천의 중간색으로
            L[..., c] += (tint - L[..., c]) * on * ramp(up_, 2, 7)
    base = cv2.morphologyEx(l, cv2.MORPH_CLOSE, F.disk(max(2, round(4 * z))))
    line = ramp(base - l, 6, 14)
    O = L.copy()
    # 주황 띠: 둘레보다 붉고 노란 가는 줄만 둘레 색으로
    for c in (1, 2):
        m = cv2.medianBlur(np.clip(L[..., c] + 128, 0, 255).astype(np.uint8), 2 * round(5 * z) + 1).astype(np.float32) - 128
        O[..., c] = L[..., c] - np.clip(L[..., c] - m - 2, 0, None) * (1 - line) * .85
    # 잘게 쪼개진 주름을 큰 음영으로(천과 뒷머리만, 촘촘한 무늬와 단추는 빼고)
    if folds:
        hue = np.hypot(L[..., 1] - 12, L[..., 2] - 9)
        skin = (l > 50) & (hue < 9) & np.isin(part, [9, 11, 12, 13, 14])
        cloth = np.isin(part, [11, 12, 13, 14, 15]) & (F.gb(skin, 4 * z) < .5)
        busy = ramp(F.gb(line, 9 * z), .22, .38)
        flat = merge_folds(base, round(8 * z)) - base
        flat *= 1 - cv2.dilate(ramp(flat, 14, 20), F.disk(round(3 * z)))      # 단추처럼 또렷하게 어두운 것은 그대로
        fine = merge_folds(base, max(1, round(2 * z))) - base
        O[..., 0] += folds * (1 - line) * (1 - busy) * (F.gb(cloth, 1.5 * z) * flat.clip(-22, 22) + F.gb(part == F.HAIR, 1.5 * z) * fine.clip(-14, 14))
    # 음영 경계: 한 번은 넓게, 한 번은 좁게
    s = soften(O, line, 11, 7, round(6 * z), 3.4 * z)
    s = soften(s, line, 9, 7, round(4 * z), 2.4 * z)
    # 선 옆, 뚜렷한 경계, 체크·짜임 무늬는 그대로 둔다(계단 방지)
    jump = cv2.morphologyEx(O[..., 0], cv2.MORPH_GRADIENT, F.disk(1))
    hold = np.maximum(cv2.dilate(line.astype(np.float32), F.disk(1)), ramp(jump, 13, 24))
    hold = np.maximum(F.gb(hold, .7), ramp(F.gb(line, 7 * z), .3, .5))[..., None]
    O = O * hold + s * (1 - hold)
    # 살 안쪽의 새빨간 선(배꼽·쇄골)은 리깅처럼 붉은 갈색으로
    red = np.isin(part, [9, 11, 12, 13, 14]) * ramp(L[..., 1] - 20, 0, 10) * ramp(cv2.GaussianBlur(base, (0, 0), 3 * z), 62, 76) * ramp(L[..., 2] - 8, 0, 8)
    O[..., 1] -= red * np.clip(O[..., 1] - 20, 0, None) * .8
    O[..., 2] -= red * np.clip(O[..., 2] - 9, 0, None) * .8
    # 밝은 천·살 안쪽의 새까만 선에 갈색
    bright = cv2.GaussianBlur(base, (0, 0), 3 * z)
    thin = cv2.morphologyEx(l, cv2.MORPH_CLOSE, F.disk(max(1, round(2 * z)))) - l
    t = ramp(base - l, 25, 50) * ramp(bright, 50, 75) * ramp(thin, 14, 30) * (1 - F.gb(cv2.dilate((part == F.HAIR).astype(np.uint8), F.disk(round(5 * z))), 2 * z))
    O[..., 0] += t * np.clip(17 - O[..., 0], 0, None) * .8
    O[..., 1] += t * np.clip(11 - O[..., 1], 0, None) * .7
    O[..., 2] += t * np.clip(3 - O[..., 2], 0, None) * .7
    w = (near * k)[..., None]
    out = img.copy()
    out[..., :3] = img[..., :3] * (1 - w) + cv2.cvtColor(O.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * w
    return out


def cut_seam(new, rig, core, can, face):
    """can 안에서 새 머리와 리깅 머리의 경계를 고른다(최소 절단). 돌려주는 자리는 리깅 것을 쓴다."""
    ids = -np.ones(can.shape, np.int64)
    ys, xs = np.where(can)
    out = core | face
    if not len(ys):
        return out
    ids[ys, xs] = np.arange(len(ys))
    n = len(ys)
    A, B = F.lab(new).astype(np.float32), F.lab(rig).astype(np.float32)
    D = np.linalg.norm(A - B, axis=-1)
    for q in (0, 1):
        D = D + 1.5 * np.abs(cv2.Sobel(A[..., 0], cv2.CV_32F, q, 1 - q, scale=.25) - cv2.Sobel(B[..., 0], cv2.CV_32F, q, 1 - q, scale=.25))
    D = F.gb(D, .7) + 1.
    r, c, w = [], [], []
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        y2, x2 = ys + dy, xs + dx
        i = np.arange(n)
        t = ids[y2, x2]
        m = t >= 0
        r.append(i[m]), c.append(t[m]), w.append((D[ys[m], xs[m]] + D[y2[m], x2[m]]) * 10)
        s = ~m & out[y2, x2]
        r.append(np.full(s.sum(), n)), c.append(i[s]), w.append(np.full(s.sum(), 1e6))
        e = ~m & ~out[y2, x2]
        r.append(i[e]), c.append(np.full(e.sum(), n + 1)), w.append(np.full(e.sum(), 1e6))
    G = coo_matrix((np.concatenate(w).astype(np.int32), (np.concatenate(r), np.concatenate(c))), shape=(n + 2, n + 2)).tocsr()
    R = G - maximum_flow(G, n, n + 1).flow
    R.data[R.data < 0] = 0
    R.eliminate_zeros()
    seen = breadth_first_order(R, n, return_predecessors=False)
    seen = seen[seen < n]
    out = out.copy()
    out[ys[seen], xs[seen]] = True
    return out


def graft(img, part, who, cfg, parse):
    H, W = img.shape[:2]
    z = W / 1040
    pile = lambda face: rig_layers(who, cfg.get("pose", POSE[who]), face)
    def stack(ls):
        full = np.zeros((3120, 2080, 4), np.float32)
        for r, t in ls:
            full = over(full, t)
        return full
    layers = pile("neutral")
    full = stack(layers)
    still = straight(half(full))
    rp = parse(still)
    if "face" in cfg:
        full = stack(pile(cfg["face"]))
    rf = face_mask(rp, still[..., 3], who)
    nf = face_mask(part, img[..., 3], who)
    hand = (part == 12) & (img[..., 3] > .1)
    small = lambda m: cv2.resize(m.astype(np.uint8), (1040, 1560), interpolation=cv2.INTER_NEAREST) > 0
    M, scale, deg, score = fit(cv2.resize(img, (1040, 1560), interpolation=cv2.INTER_AREA), small(nf), small(hand), still, rf)
    dx, dy = cfg.get("nudge", (0, 0))
    M[:, 2] -= M[:, :2] @ np.array([dx, dy])
    # 떼어 낼 자리
    up = lambda m: cv2.resize(m.astype(np.float32), (2080, 3120), interpolation=cv2.INTER_LINEAR)
    hull = np.zeros(rf.shape, np.uint8)
    cs, _ = cv2.findContours(rf.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.fillConvexPoly(hull, cv2.convexHull(max(cs, key=len)), 1)
    bangs = half(next(t for r, t in layers[1:] if r.get("image")))[..., 3] > .5
    ys = np.where(rf)[0]
    low = round(ys.min() + .62 * (ys.max() - ys.min()))
    rh = np.isin(rp, HAIRS) & (still[..., 3] > .98)
    wide = cv2.dilate(((hull > 0) | bangs).astype(np.uint8), F.disk(cfg.get("grow", 16))) > 0
    wide[low:] = False                                                                          # 옆머리는 새 입상 것을 둔다
    must = cv2.dilate((rf | (hull > 0)).astype(np.uint8), F.disk(3)) > 0
    must[low:] &= hull[low:] > 0
    must &= np.cumsum(rf[::-1], 0)[::-1] > 0                                                    # 턱선 아래로 삐져나온 뒷머리 토막은 빼고
    # 새 입상 좌표로
    A = M[:, :2] * 2 / z
    b = 2 * (M[:, :2] @ np.array([.5 / z - .5, .5 / z - .5]) + M[:, 2]) + .5
    A2 = A / U
    b2 = b + A @ np.array([.25 - .5 + 0., .25 - .5 + 0.])
    warp = lambda q: half(cv2.warpAffine(q, np.float32(np.column_stack([A2, b2])), (W * U, H * U), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP))
    g = straight(warp(full))
    fine = np.stack([F.gb(g[..., c], 1.0) for c in range(3)], -1)
    g[..., :3] = np.clip(g[..., :3] + .55 * (g[..., :3] - fine) * (g[..., 3:] > .97), 0, 1)          # 두 번 옮기며 흐려진 만큼만
    face, rhair = warp(up(rf)), warp(up(rh)) > .5
    wide, must = warp(up(wide)) > .5, warp(up(must)) > .5
    rgb, alpha = img[..., :3].copy(), img[..., 3].copy()
    yy = np.arange(H)[:, None]
    # 새 얼굴 가운데 리깅 얼굴 밖으로 남는 자리: 턱 아래는 바로 밑의 목·머리를 그대로 위로 잇고, 나머지는 가까운 색으로
    old = cv2.dilate(nf.astype(np.uint8), F.disk(round(4 * z))) > 0
    left = cv2.dilate(nf.astype(np.uint8), F.disk(round(3 * z))) > 0
    for x0, y0, x1, y1 in cfg.get("keep", ()):                                                   # 얼굴로 잘못 잡힌 머리가닥
        left[round(y0 * z):round(y1 * z), round(x0 * z):round(x1 * z)] = False
    ok = np.isin(part, [9, F.HAIR]) & (alpha > .98) & ~old
    rgb = fill_from(rgb, left, ok)
    fy = np.where(nf)[0]
    jaw = round(fy.min() + .6 * (fy.max() - fy.min()))
    first = np.full((H + 1, W), H - 1)
    for y in range(H - 1, -1, -1):
        first[y] = np.where(~old[y] & (alpha[y] > .98), y, first[y + 1])
    first = first[:H]
    reach = first - yy
    necky = (cv2.dilate((part == 9).astype(np.uint8), np.ones((1, 2 * round(3 * z) + 1), np.uint8)) > 0) & (part != 12)
    below = left & (yy > jaw) & (reach < 26 * z) & necky[first, np.arange(W)[None]]                # 손가락과 머리 끝선은 늘이지 않는다
    lift = img[np.minimum(first + 1, H - 1), np.arange(W)[None], :3]
    k = F.gb(below, .6)[..., None]
    rgb = rgb * (1 - k) + lift * k
    # 머리카락 경계: 두 그림이 가장 비슷한 결을 따라 자른다
    d = cv2.distanceTransform((alpha > .5).astype(np.uint8), cv2.DIST_L2, 5)
    mine = (part == F.HAIR) | nf | ((part == 1) & (who == "yujin"))
    can = wide & rhair & mine & (d > 6 * z) & (g[..., 3] > .98) & ~(cv2.dilate(hand.astype(np.uint8), F.disk(4)) > 0)
    if "hair_top" in cfg:
        can &= yy / z > cfg["hair_top"]
    core = (must | (nf & wide)) & rhair & (d > 3 * z)
    if "hair_top" in cfg:
        core &= yy / z > cfg["hair_top"]
    pick = cut_seam(rgb, g[..., :3], core, can & ~core, face > .5)
    hairm = pick & (face < .5)
    # 경계 둘레의 넓은 색 차이를 양쪽에서 반씩 좁힌다
    both = rhair & (part == F.HAIR) & (g[..., 3] > .98) & (alpha > .98)
    rim = (cv2.dilate(pick.astype(np.uint8), F.disk(4)) > 0) & (cv2.erode(pick.astype(np.uint8), F.disk(4)) == 0) & both & (cv2.dilate(face, F.disk(5)) < .5)
    LN, LG = F.lab(rgb).astype(np.float32), F.lab(g[..., :3]).astype(np.float32)
    flat = lambda q: cv2.medianBlur(q.clip(0, 1).astype(np.float32), 5)
    gap = np.clip(F.lab(flat(rgb)) - F.lab(flat(g[..., :3])), -14, 14) * rim[..., None]
    near = cv2.GaussianBlur(rim.astype(np.float32), (0, 0), 7 * z)
    gap = np.stack([cv2.GaussianBlur(gap[..., c].astype(np.float32), (0, 0), 7 * z) for c in range(3)], -1) / np.maximum(near, 1e-3)[..., None]
    fade = np.exp(-cv2.distanceTransform((~rim).astype(np.uint8), cv2.DIST_L2, 5) / (12 * z))[..., None] * ramp(near, .02, .12)[..., None]
    back = lambda q: cv2.cvtColor(q.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1)
    hk = F.gb(hairm, .8)[..., None]
    g[..., :3] = g[..., :3] * (1 - hk) + back(LG + gap * fade * .5) * hk
    nk = F.gb((part == F.HAIR) & (alpha > .9), .8)[..., None] * np.clip(fade * 4, 0, 1)
    rgb = rgb * (1 - nk) + back(LN - gap * fade * .5) * nk
    # 얼굴은 턱선까지: 윤곽선 바깥으로는 어두운 선만 가져온다
    away = cv2.distanceTransform((face < .5).astype(np.uint8), cv2.DIST_L2, 5) / z
    ring = np.clip(np.where(rhair & (part != F.HAIR), 1.6, 3.2) - away + .5, 0, 1) * ramp(55 - LG[..., 0], 0, 22)
    ring = np.minimum(ring, cv2.morphologyEx(np.maximum(ring, (face > .5)).astype(np.float32), cv2.MORPH_OPEN, F.disk(round(4 * z))))   # 턱선에서 삐져나온 점은 뺀다
    s = np.maximum(np.maximum(F.gb(face > .5, .7), ring), F.gb(pick, .8))
    s = np.where(yy / z > cfg.get("hair_top", -1), s, 0)[..., None] * (g[..., 3:] > .5)
    pm = np.dstack([rgb * alpha[..., None], alpha])
    pm = over(pm, np.dstack([g[..., :3], np.ones((H, W, 1), np.float32)]) * s * np.maximum(alpha, face)[..., None])
    # 손과 보호할 소품은 새 입상 것을 위에
    top = np.zeros((H, W), np.uint8)
    if hand.any():
        n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(cv2.morphologyEx(hand.astype(np.uint8), cv2.MORPH_OPEN, F.disk(2)), F.disk(2)))
        for i in range(1, n):
            if st[i, 4] > 150:
                top[lb == i] = 1
    for x0, y0, x1, y1 in cfg.get("protect", ()):
        top[round(y0 * z):round(y1 * z), round(x0 * z):round(x1 * z)] = 1
    t = F.gb(top, .7)[..., None]
    src = np.dstack([img[..., :3] * img[..., 3:], img[..., 3]])
    pm = pm * (1 - t) + (src + pm * (1 - src[..., 3:])) * t
    out = straight(pm)
    out[out[..., 3] < .004] = 0
    # 이음새 띠: 옮겨 온 머리·얼굴 덩어리의 바깥 둘레만 (리깅 안쪽의 앞머리·눈, 손, 배경은 뺀다)
    u8 = lambda q: q.astype(np.uint8)
    lump = cv2.morphologyEx(u8(pick | (face > .5)), cv2.MORPH_CLOSE, F.disk(round(4 * z)))
    n, lb, st, _ = cv2.connectedComponentsWithStats(1 - lump)
    lump[np.isin(lb, [i for i in range(1, n) if st[i, 4] < 900 * z * z])] = 1          # 안쪽 작은 틈은 이음새가 아니다
    lump[face > .5] = 1
    inner = cv2.distanceTransform(lump, cv2.DIST_L2, 5) / z
    outer = cv2.distanceTransform(1 - lump, cv2.DIST_L2, 5) / z
    skinside = cv2.dilate(u8(face > .5), F.disk(round(3 * z))) > 0
    seam = np.where(lump > 0, inner < np.where(skinside, 1.6, 6), outer < np.where(cv2.dilate(u8(face > .5), F.disk(round(14 * z))) > 0, 13, 7))
    seam &= (cv2.dilate(top, F.disk(round(2 * z))) == 0) & (alpha > .5)
    graft.seam = seam
    return out, dict(scale=round(scale, 3), deg=round(deg, 2), ncc=round(float(score[0]), 3), edge=round(float(score[1]), 2))


POSES = ("casual_pose01", "casual_pose02", "office_pose01", "office_pose02", "office_pose03")


def cached_parser(ckpt, cache):
    """부위 분할 결과를 파일로 남긴다. 모델은 처음 필요할 때만 올린다(한 번에 한 프로세스만 올릴 것: 그래픽 메모리)."""
    box = []

    def run(x):
        f = cache and cache / (hashlib.sha256((x * 255 + .5).astype(np.uint8).tobytes()).hexdigest()[:24] + ".npy")
        if f and f.exists():
            return np.load(f, allow_pickle=False).astype(int)
        if not box:
            box.append(F.make_parser(ckpt))
        y = box[0](x)
        if f:
            cache.mkdir(parents=True, exist_ok=True)
            np.save(f, y.astype(np.uint8))
        return y
    return run


def main():
    ap = argparse.ArgumentParser()
    for k in ("src", "out", "parser"):
        ap.add_argument("--" + k, type=Path, required=True)
    ap.add_argument("--config", type=Path)
    ap.add_argument("--only", default="")
    ap.add_argument("--cache", type=Path, help="부위 분할 결과를 저장해 다시 쓸 폴더")
    ap.add_argument("--parse-only", action="store_true", help="분할 결과만 저장하고 끝낸다")
    ap.add_argument("--seams", type=Path, help="이음새 띠 마스크를 저장할 폴더 (repaint_seams.py 입력)")
    ap.add_argument("--debug", type=Path, help="살색으로 본 자리를 저장할 폴더")
    a = ap.parse_args()
    cfg = json.loads(a.config.read_text(encoding="utf-8")) if a.config else {}
    a.out.mkdir(parents=True, exist_ok=True)
    parse, skins = cached_parser(a.parser, a.cache), {}
    if a.parse_only:
        files = [p for p in sorted(a.src.glob("*.png")) if p.name.startswith(a.only)]
        for p in files:
            parse(F.load(p))
        for who in sorted({p.name.split("_")[0] for p in files}):
            for q in POSES:
                parse(F.rig_still(who, q))
        return
    for p in sorted(a.src.glob("*.png")):
        if not p.name.startswith(a.only) or (a.out / p.name).exists():
            continue
        x = F.load(p)
        who, c, part = p.name.split("_")[0], cfg.get(p.name, {}), parse(x)
        if who not in skins:
            skins[who] = rig_skin(who, parse)
        c.setdefault("bare", "everyday" in p.name)
        x, w, shift = match_skin(x, part, skins[who], c)
        if "even" in c:
            x = even_cloth(x, part, *c["even"])
        if a.debug:
            a.debug.mkdir(parents=True, exist_ok=True)
            Image.fromarray((w * 255).astype(np.uint8)).save(a.debug / p.name)
        if "stock_y" in c:
            x = lingerie(x, part, c["stock_y"], parse, c.get("straps", ()))
        x, holes = fill_holes(x, part, c.get("holes", 350))
        q = trim(x, part)
        x[q] = match_paint(x[q], part[q], c.get("paint", 1.0), c.get("shine", 0.0), c.get("glint", False), c.get("folds", 1.0), x.shape[1] / 1040)
        y, info = graft(x, part, who, c, parse)
        y = ink(erase(taper(comb(clone(heal(y, c.get("heal")), c.get("clone")), c.get("comb")), c.get("taper")), c.get("erase")), c.get("ink"))
        y = smooth_edges(y, part)
        n, lb, st, _ = cv2.connectedComponentsWithStats((y[..., 3] > .02).astype(np.uint8))
        y[np.isin(lb, [i for i in range(1, n) if st[i, 4] < 60 * (x.shape[1] / 1040) ** 2])] = 0      # 떨어진 점
        y[y[..., 3] < 10 / 255] = 0
        info["skin"], info["holes"] = shift, holes
        if a.seams:
            a.seams.mkdir(parents=True, exist_ok=True)
            Image.fromarray(graft.seam.astype(np.uint8) * 255).save(a.seams / p.name)
        Image.fromarray((y * 255 + .5).astype(np.uint8)).save(a.out / p.name, optimize=True)
        print("완료", p.name, info, flush=True)


if __name__ == "__main__":
    main()
