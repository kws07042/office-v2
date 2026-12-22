"""새 입상의 마감을 실시간 리깅 입상(images/characters/<인물>/live) 수준으로 맞춘다. 그림을 다시 그리지 않는다.

1. 머리색: 밝기별 색조를 같은 인물의 리깅 머리에 맞춘다(얼굴·옷·피부는 건드리지 않는다).
2. 외곽: 얼룩진 맨 바깥 테두리를 걷고 안쪽 색을 채운 뒤, 매끈한 윤곽을 따라 얇은 선을 한 번 긋는다.
   가는 머리 가닥은 원래 윤곽을 그대로 쓰고 색만 고른다.

사용: python -I finish_sprites.py --src <입상 폴더> --out <새 폴더> --parser <checkpoint-18000.pt> [--only ria_home]
입력 이름은 <인물>_<의상>_<포즈>_<표정>.png, 1040x1560 또는 1024x1536 투명 PNG. 기존 파일은 덮어쓰지 않는다.
"""
import argparse, importlib.util, json, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
LIVE = HERE.parents[1] / "game" / "images" / "characters"
HAIR = 0


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float32) / 255


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def gb(x, s):
    return cv2.GaussianBlur(np.asarray(x, np.float32), (0, 0), s)


def lab(x):
    return cv2.cvtColor(np.clip(x, 0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)


def rig_still(who, pose="office_pose01"):
    """리깅 층을 움직임 없이 그대로 겹친 1040x1560 그림(무표정)."""
    d = LIVE / who / "live" / pose
    m = json.loads((d / "live.json").read_text(encoding="utf-8"))
    out = np.zeros((1560, 1040, 4), np.float32)     # 알파를 곱한 색
    for r in m["layers"]:
        v = np.fromfile(d / r["mesh"], np.float32).reshape(-1, 4)
        im = load(d / (r.get("image") or "sheets/%s.png" % m["sheets"][r["sheet"] + "_neutral"]))
        im = np.dstack([im[..., :3] * im[..., 3:], im[..., 3]])
        x0, x1 = (v[:, 0].min() + 660) / 2, (v[:, 0].max() + 660) / 2
        y0, y1 = v[:, 1].min() / 2, v[:, 1].max() / 2
        h, w = im.shape[:2]
        M = np.float32([[w / (x1 - x0), 0, -x0 * w / (x1 - x0)], [0, h / (y1 - y0), -y0 * h / (y1 - y0)]])
        t = cv2.warpAffine(im, M, (1040, 1560), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        out = t + out * (1 - t[..., 3:])
    a = out[..., 3:]
    return np.dstack([out[..., :3] / np.maximum(a, 1e-4), out[..., 3]]).clip(0, 1)


def make_parser(ckpt):
    p = HERE / "nodes" / "ComfyUI-HeroineClothesMask" / "__init__.py"
    spec = importlib.util.spec_from_file_location("hcm", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return lambda x: mod.parse_parts(((x[..., :3] * x[..., 3:] + 1 - x[..., 3:]) * 255).astype(np.uint8), str(ckpt)).argmax(0)


BINS = np.arange(3, 100, 4.)


def hair_ref(img, part):
    m = (part == HAIR) & (img[..., 3] > .98)
    rim = cv2.distanceTransform((img[..., 3] > .5).astype(np.uint8), cv2.DIST_L2, 5)
    edge = (part == HAIR) & (img[..., 3] > .5) & (rim < 1.6)
    return lab(img[..., :3])[m], np.median(img[..., :3][edge], 0)


def tone(px, c):
    v = np.array([np.median(px[abs(px[:, 0] - l) < 5, c]) if (abs(px[:, 0] - l) < 5).sum() > 60 else np.nan for l in BINS])
    ok = ~np.isnan(v)
    return np.interp(BINS, BINS[ok], v[ok])


def clear_piece(img, x, y, tol=16):
    """(x, y)에서 이어진 비슷한 색 조각(머리 사이에 갇힌 흰 배경)을 투명하게 한다."""
    L = lab(img[..., :3])
    near = (np.linalg.norm(L - np.median(L[y - 1:y + 2, x - 1:x + 2].reshape(-1, 3), 0), axis=-1) < tol).astype(np.uint8)
    n, lb = cv2.connectedComponents(near)
    m = lb == lb[y, x]
    if not lb[y, x] or m.sum() > 1500:
        raise RuntimeError("지울 조각이 아님: (%d, %d) %d픽셀" % (x, y, m.sum()))
    img = img.copy()
    img[..., 3][cv2.dilate(m.astype(np.uint8), disk(2)) > 0] = 0
    return img, int(m.sum())


def finish(img, part, ref, line, light=.6):
    H, W = img.shape[:2]
    A = img[..., 3]
    rgb = img[..., :3].copy()
    # 0) 머리 가장자리의 흰 점(누끼 찌꺼기)을 둘레 머리색으로
    d0 = cv2.distanceTransform((A > .5).astype(np.uint8), cv2.DIST_L2, 5)
    u8 = (np.where(A[..., None] > .5, rgb, line) * 255).astype(np.uint8)
    med = np.stack([cv2.medianBlur(u8[..., c], 9) for c in range(3)], -1).astype(np.float32) / 255
    s = gb((part == HAIR) & (d0 < 4.5) & (A > 0) & (lab(rgb)[..., 0] > lab(med)[..., 0] + 16), .7)[..., None]
    s = np.clip(s * 1.6, 0, 1)
    rgb = rgb * (1 - s) + med * s
    # 1) 머리색
    LN = lab(rgb)
    px = LN[(part == HAIR) & (A > .98)]
    qs = np.linspace(1, 99, 33)
    O = LN.copy()
    O[..., 0] += light * (np.interp(LN[..., 0], np.percentile(px[:, 0], qs), np.percentile(ref[:, 0], qs)) - LN[..., 0])
    for c in (1, 2):
        O[..., c] = np.interp(O[..., 0], BINS, tone(ref, c)) + .5 * (LN[..., c] - np.interp(LN[..., 0], BINS, tone(px, c)))
    hair = (part == HAIR) & (A > 0)
    # 머리카락 사이로 보이는 손가락은 분할 모델이 머리로 보기도 한다. 살색은 머리색으로 물들이지 않는다(금발은 구분이 안 되어 제외)
    top = 40 if np.median(np.hypot(ref[:, 1], ref[:, 2])) < 15 else 32      # 붉은 머리는 분홍 윤기와 헷갈리므로 좁게
    skin = (LN[..., 0] > 52) & (LN[..., 1] > 7) & (LN[..., 1] < top) & (LN[..., 2] > 4) & (LN[..., 2] < 30)
    if (skin & hair).sum() < .2 * hair.sum():
        skin = cv2.morphologyEx((skin & hair).astype(np.uint8), cv2.MORPH_OPEN, disk(1))
        n, lb, st, _ = cv2.connectedComponentsWithStats(skin)
        for i in range(1, n):
            if st[i, 4] >= 24:
                hair &= cv2.dilate((lb == i).astype(np.uint8), disk(2)) == 0
    if np.percentile(ref[:, 0], 99) < 75:           # 어두운 머리: 거의 흰 반사광(선글라스 등)은 그대로 둔다
        hair &= ~((LN[..., 0] > 80) & (np.hypot(LN[..., 1], LN[..., 2]) < 10))
    k = gb(hair, .8)[..., None]
    rgb = rgb * (1 - k) + cv2.cvtColor(O.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1) * k
    # 2) 윤곽: 4배로 키워 매끈하게. 가는 가닥은 원래 윤곽을 쓴다
    U = 4
    big = cv2.resize(A, None, fx=U, fy=U, interpolation=cv2.INTER_CUBIC)
    keep = (big > .5).astype(np.uint8)
    hi = cv2.morphologyEx((gb(big, 1.4 * U) > .5).astype(np.uint8), cv2.MORPH_CLOSE, disk(3))
    core = cv2.dilate(cv2.erode(keep, disk(2 * U)), disk(4 * U))
    hi = (gb(np.where(core > 0, hi, keep), .5 * U) > .5).astype(np.uint8)
    di = cv2.distanceTransform(hi, cv2.DIST_L2, 5) / U
    down = lambda x: cv2.resize(x.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    cut = .35
    A2 = down(np.clip((di - cut) * U + .5, 0, 1))
    dn = down(di) - cut
    wide = gb(down(cv2.dilate(cv2.erode(hi, disk(int(3.2 * U))), disk(int(4.5 * U)))), .8)     # 1 넓은 면, 0 가는 가닥
    # 반지름 4 안의 가장 어두운 색 = 원래 외곽선 색
    L = rgb.mean(-1).copy()
    L[A < .9] = 9
    best, dk = L.copy(), rgb.copy()
    for oy in range(-4, 5):
        for ox in range(-4, 5):
            if ox * ox + oy * oy <= 17:
                s = np.roll(L, (oy, ox), (0, 1))
                q = s < best - 1e-6
                best = np.where(q, s, best)
                dk = np.where(q[..., None], np.roll(rgb, (oy, ox), (0, 1)), dk)
    ok = (dn > 2.6) & (A > .97)
    _, lb = cv2.distanceTransformWithLabels((~ok).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(ok)
    ix = np.zeros(lb.max() + 1, int)
    ix[lb[ys, xs]] = np.arange(len(ys))
    inn = rgb[ys[ix[lb]], xs[ix[lb]]]
    inn = np.stack([cv2.medianBlur((inn[..., c] * 255).astype(np.uint8), 5) for c in range(3)], -1).astype(np.float32) / 255
    r = (np.clip((2.8 - dn) / .8, 0, 1) * wide)[..., None]
    rgb = rgb * (1 - r) + inn * r
    sm = np.stack([gb(rgb[..., c] * (A > .6), 1.2) / np.maximum(gb(A > .6, 1.2), 1e-3) for c in range(3)], -1)
    t = (.6 * (1 - wide) * (dn > -1) * (dn < 3) * (A > 0))[..., None]
    rgb = rgb * (1 - t) + sm * t
    hz = gb(cv2.dilate((part == HAIR).astype(np.uint8), disk(2)), 1.2)[..., None]
    dk = np.stack([gb(dk[..., c], 1.5) for c in range(3)], -1)
    lc = dk * (1 - hz) + (.65 * line + .35 * dk) * hz
    w = (np.clip(1.75 - dn, 0, 1) * (.9 * wide + .35 * (1 - wide)))[..., None] * (1 - .18 * hz)
    out = np.dstack([(rgb * (1 - w) + lc * w).clip(0, 1), A2])
    out[A2 < .004] = 0
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--parser", type=Path, required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--clear", type=Path, help='{"파일 이름": [[x, y], ...]} 갇힌 배경 조각. 좌표는 1040x1560 기준')
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    clear = json.loads(a.clear.read_text(encoding="utf-8")) if a.clear else {}
    parse, refs = make_parser(a.parser), {}
    for p in sorted(a.src.glob("*.png")):
        if not p.name.startswith(a.only):
            continue
        dst = a.out / p.name
        if dst.exists():
            print("건너뜀(이미 있음)", dst.name)
            continue
        who = p.name.split("_")[0]
        if who not in refs:
            r = rig_still(who)
            refs[who] = hair_ref(r, parse(r))
        x = load(p)
        for cx, cy in clear.get(p.name, ()):
            k = x.shape[1] / 1040
            x, n = clear_piece(x, round(cx * k), round(cy * k))
            print("  배경 조각 지움", p.name, (cx, cy), n)
        y = finish(x, parse(x), *refs[who])
        Image.fromarray((y * 255 + .5).astype(np.uint8)).save(dst, optimize=True)
        print("완료", dst.name, flush=True)


if __name__ == "__main__":
    main()
