"""기존 실시간 리그의 얼굴·앞머리·안경 층과 움직임 계수를 새 입상의 머리 위치에 맞춰 옮겨, 새 의상 리그 폴더를 만든다.

swap_body.py는 머리가 기존 리그와 같은 자리일 때만 쓴다. 이 도구는 크기·회전·위치가 조금 다른 입상에 쓴다. CPU만 쓴다.
- 얼굴 층: 그림은 그대로 두고 격자만 --fit 변환(리그 캔버스 px -> 입상 캔버스 px, 2x3)으로 옮긴다.
- 몸 층: 캔버스 전체를 덮는 새 격자에, 변환을 거꾸로 거친 자리의 계수를 옮겨 담는다. 그림은 얼굴·앞머리 자리를 비운 새 입상이다.
- 머리카락 계수는 새 입상의 머리카락 둘레에만 남긴다. 얼굴·머리카락에 닿은 손은 따라 늘어나지 않게 고정한다.
- 유진: 기존 리그는 머리(tex_1)와 몸이 두 장이지만, 새 의상은 한 장으로 합치고 머리 자리에는 머리 층의 계수를 이어 붙인다(목 옆이 비지 않는다). 안경을 잡은 손은 맨 위 층으로 떼고, 가려져 있던 머리는 옆 머리카락 색으로 이어 채운다.

사용: python fit_outfit.py <jobs.json> [이름 ...]
jobs.json: {"이름": {"rig":폴더, "sprite":png, "part":부위 npy, "fit":변환 npy 또는 숫자 2x3, "out":새 폴더, "drop":[뺄 그림], "front":[[[x,y],...]](앞머리보다 앞에 둘 소품의 테두리),
           "hand":[[x,y],...](맨 위로 뗄 손의 테두리. 마지막 두 점이 아래 자름선), "hole":[[x,y],...](손가락 사이 틈), "behind":[[x,y],...](손 뒤에 있는 머리카락의 테두리), "free":true(손 고정 안 함), "reach":38}}
"""
import json, shutil, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comfyui"))
import finish_sprites as F

COLS, ROWS, W, H = 131, 196, 1040, 1560
FACE, HAIR, HAND, NECK = [2, 3, 4, 7, 8], 0, 12, 9
u8 = lambda m: m.astype(np.uint8)
grow = lambda m, r: cv2.dilate(u8(m), F.disk(r)) > 0
far = lambda m: cv2.distanceTransform(1 - u8(m), cv2.DIST_L2, 5) if m.any() else np.full(m.shape, 1e3, np.float32)
ease = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
pre = lambda i: np.dstack([i[..., :3] * i[..., 3:], i[..., 3]])
straight = lambda i: np.dstack([i[..., :3] / np.maximum(i[..., 3:], 1e-4), i[..., 3]]).clip(0, 1)


def read_coef(rig, r):
    img = np.asarray(Image.open(rig / r["basis"]).convert("RGB")).astype(int).reshape(-1, 3); K, V = len(r["features"]), r["verts"]
    c = img[(np.arange(V) // r["per_row"])[:, None] * r["tex_size"][0] + (np.arange(V) % r["per_row"])[:, None] * K + np.arange(K)]
    q = np.stack([c[..., 0] * 16 + c[..., 1] // 16, (c[..., 1] % 16) * 256 + c[..., 2]], -1) - 2048
    return (q / 2047. * np.array(r["scales"])[None, :, None]).reshape(r["rows"], r["cols"], K, 2)


def write_coef(path, coef, r):
    K = coef.shape[2]; c = coef.reshape(-1, K, 2); V = len(c); sc = np.maximum(np.abs(c).max((0, 2)), 1e-6)
    q = np.rint(c / sc[None, :, None] * 2047).astype(int) + 2048; x, y = q[..., 0], q[..., 1]; per = 2048 // K; tw, th = per * K, (V + per - 1) // per
    img = np.zeros((th * tw, 3), np.uint8); img[(np.arange(V) // per)[:, None] * tw + (np.arange(V) % per)[:, None] * K + np.arange(K)] = np.stack([x >> 4, ((x & 15) << 4) | (y >> 8), y & 255], -1)
    Image.fromarray(img.reshape(th, tw, 3)).save(path, optimize=True); r.update(verts=V, per_row=per, tex_size=[tw, th], scales=[float(k) for k in sc])


def place(rig, r, T, name=None):
    """층 그림을 변환을 거쳐 캔버스에 편다(알파를 곱한 RGBA)."""
    v = np.fromfile(rig / r["mesh"], np.float32).reshape(-1, 4); im = pre(F.load(rig / (name or r["image"]))); h, w = im.shape[:2]
    x0, x1, y0, y1 = (v[:, 0].min() + 660) / 2, (v[:, 0].max() + 660) / 2, v[:, 1].min() / 2, v[:, 1].max() / 2
    A = np.array([[(x1 - x0) / w, 0, x0 + .5 * (x1 - x0) / w - .5], [0, (y1 - y0) / h, y0 + .5 * (y1 - y0) / h - .5], [0, 0, 1]])   # 그림 px -> 캔버스 px
    if (x1 - x0) / w < .8: im = cv2.GaussianBlur(im, (0, 0), .45 * w / (x1 - x0))
    return cv2.warpAffine(im, (np.vstack([T, [0, 0, 1]]) @ A)[:2].astype(np.float32), (W, H), flags=cv2.INTER_CUBIC).clip(0, 1)


def build(job):
    rig, out = Path(job["rig"]), Path(job["out"]); T = np.array(np.load(job["fit"]) if isinstance(job["fit"], str) else job["fit"], float); s = float(np.hypot(T[0, 0], T[1, 0])); inv = cv2.invertAffineTransform(T)
    if out.exists(): raise SystemExit("이미 있는 폴더: %s" % out)
    meta = json.loads((rig / "live.json").read_text(encoding="utf-8")); new, part = F.load(job["sprite"]), np.load(job["part"]); alpha = new[..., 3]; names = meta["names"]; yujin = meta["who"] == "yujin"
    keep = [r for r in meta["layers"] if r.get("image") not in job.get("drop", ())]; body = keep[0]; stills = [r for r in keep[1:] if r.get("image")]
    box = lambda bs: np.any([(np.arange(H)[:, None] >= b[1]) & (np.arange(H)[:, None] < b[3]) & (np.arange(W)[None] >= b[0]) & (np.arange(W)[None] < b[2]) for b in bs], 0) if len(bs) else np.zeros((H, W), bool)
    poly = lambda *ps: cv2.fillPoly(np.zeros((H, W), np.uint8), [np.array(p, np.int32) for p in ps], 1) > 0 if ps else np.zeros((H, W), bool)
    hand = (part == HAND) & (alpha > .25); front = poly(*job.get("front", ())) & (alpha > .5); shutil.copytree(rig, out); extra = {}
    base = place(rig, body, T); top = None
    if yujin: top = stills.pop(0); keep = [r for r in keep if r is not top]; q = place(rig, top, T); base = q + base * (1 - q[..., 3:]); cover = q[..., 3]
    base = straight(base); Y = np.arange(H)[:, None]
    if "hand" in job:                                                     # 안경을 잡은 손: 맨 위 층으로 떼고 뒤의 머리를 잇는다
        y1 = max(y for _, y in job["hand"]); cut = y1 - 22; arm = poly(job["hand"]) & ~poly(job["hole"]); a = F.gb(arm, .5) * alpha; a[y1 - 1:] = 0; extra[keep[-1]["image"]] = ("canvas", np.dstack([new[..., :3], a]))
        gone = grow(arm, 2) & (Y < cut); hair = gone & poly(job["behind"]); src = u8(~((part == HAIR) & (alpha > .98) & ~grow(arm, 3))); fill = cv2.inpaint((new[..., :3] * 255).astype(np.uint8), src * u8(grow(hair, 6)), 4, cv2.INPAINT_TELEA) / 255.
        new = np.dstack([np.where(gone[..., None], fill, new[..., :3]), np.where(gone, F.gb(poly(job["behind"]), .7), alpha)]).astype(np.float32); part = np.where(gone, HAIR, part); alpha = new[..., 3]; hand &= ~grow(arm, 3)
    bangs = place(rig, stills[0], T)[..., 3]; face = cv2.morphologyEx(u8(np.isin(part, FACE) & (alpha > .5)), cv2.MORPH_CLOSE, F.disk(4)) > 0
    # 눈 둘레에서 새 입상이 리그 그림과 같은 곳은 함께 비운다(속눈썹·눈썹 끝 조각이 남지 않게). 턱선은 새 입상 것을 지킨다
    still = cv2.warpAffine(pre(F.rig_still(meta["who"], rig.name)).astype(np.float32), T.astype(np.float32), (W, H), flags=cv2.INTER_CUBIC); ey, ex = np.where((part == 3) & (alpha > .5)); near = grow(face, 9) & box([[ex.min() - 10, ey.min() - 28, ex.max() + 11, ey.max() + 14]]) & (F.gb(np.abs(pre(new) - still).max(-1), 1.2) < .13)
    low = Y > ey.max() + 14                                                 # 눈 아래는 턱선에서 더 물러난다
    m = np.where(low, cv2.erode(u8(face), F.disk(6)), cv2.erode(u8(face), F.disk(2))) > 0; m = m | near | (bangs > .35); m = (cv2.morphologyEx(u8(m), cv2.MORPH_CLOSE, F.disk(3)) > 0) & ~grow(hand, 2) & ~grow(front, 1) & (base[..., 3] > .9) & (alpha > .9)
    _, lb, st, _ = cv2.connectedComponentsWithStats(u8(m)); m = F.gb(lb == 1 + st[1:, 4].argmax(), 1.2)[..., None]
    tex = np.dstack([new[..., :3] * (1 - m) + base[..., :3] * m, np.maximum(new[..., 3:], m * base[..., 3:])])
    if front.any():                                                       # 소품이 앞머리보다 앞: 그 자리의 앞머리 층을 비운다
        r = stills[0]; v = np.fromfile(rig / r["mesh"], np.float32).reshape(-1, 4); b = F.load(rig / r["image"]); h, w = b.shape[:2]; ux, uy = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
        cx, cy = (v[:, 0].min() + ux * np.ptp(v[:, 0]) + 660) / 2 - .5, (v[:, 1].min() + uy * np.ptp(v[:, 1])) / 2 - .5
        f = cv2.remap(F.gb(grow(front, 1), .7).astype(np.float32), *[(T[i, 0] * cx + T[i, 1] * cy + T[i, 2]).astype(np.float32) for i in (0, 1)], cv2.INTER_LINEAR); b[..., 3] *= 1 - f.clip(0, 1); extra[r["image"]] = b
    tex[tex[..., 3] < .004] = 0; Image.fromarray((tex * 255 + .5).astype(np.uint8)).save(out / body["image"], optimize=True)

    # 몸 격자와 계수
    gx, gy = np.meshgrid(np.linspace(0, W, COLS), np.linspace(0, H, ROWS)); q = inv @ np.stack([gx.ravel() - .5, gy.ravel() - .5, np.ones(COLS * ROWS)]); X, Z = (q[0] + .5) * 2 - 660, (q[1] + .5) * 2
    def moved(r):                                                         # 모든 특징 순서의 계수
        v = np.fromfile(rig / r["mesh"], np.float32).reshape(r["rows"], r["cols"], 4); mx, my = [((p - v[0, 0, i]) / (v[-1, -1, i] - v[0, 0, i]) * (n - 1)).astype(np.float32).reshape(ROWS, COLS) for p, i, n in ((X, 0, r["cols"]), (Z, 1, r["rows"]))]
        C = read_coef(rig, r); o = np.zeros((ROWS, COLS, len(names), 2)); o[:, :, r["features"]] = np.stack([cv2.remap(C[:, :, k].astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k in range(C.shape[2])], 2) * s; return o
    N = moved(body)
    at = lambda m: cv2.remap(m.astype(np.float32), (gx - .5).astype(np.float32), (gy - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); lab = names
    if top: g = at(1 - ease(far((np.isin(part, FACE + [HAIR, 5]) | ((part == 1) & (Y < 330))) & (alpha > .5) & (Y < 380)), 2, job.get("neck", 30))); g = np.maximum(g, 1 - ease(gy, 215, 250)); N = moved(top) * g[..., None, None] + N * (1 - g[..., None, None])
    gh = at(1 - ease(far((part == HAIR) & (alpha > .5)), 6, 40)); hot = np.zeros_like(hand)
    if not job.get("free"):
        n, lb, st, _ = cv2.connectedComponentsWithStats(u8(hand)); hot = np.isin(lb, [i for i in range(1, n) if st[i, 4] > 200 and st[i, 1] < 620])
    gp = at(ease(far(hot), 3, job.get("reach", 38)))
    for k, nm in enumerate(lab):
        if nm[0] == "h" or nm.startswith("abs"): N[:, :, k] *= (gh * gp)[..., None]
        elif nm in ("cm1", "sin", "nod", "neck"): N[:, :, k] *= gp[..., None]
    np.dstack([gx * 2 - 660, gy * 2, gx / W, gy / H]).astype(np.float32).reshape(-1, 4).tofile(out / body["mesh"]); use = [k for k in range(len(names)) if np.abs(N[:, :, k]).max() > .05]; body.update(cols=COLS, rows=ROWS, features=use); write_coef(out / body["basis"], N[:, :, use], body)

    for r in keep[1:]:                                                    # 얼굴 층: 격자만 옮긴다
        v = np.fromfile(rig / r["mesh"], np.float32).reshape(-1, 4); p = T @ np.stack([(v[:, 0] + 660) / 2 - .5, v[:, 1] / 2 - .5, np.ones(len(v))]); v[:, 0], v[:, 1] = (p[0] + .5) * 2 - 660, (p[1] + .5) * 2; v.tofile(out / r["mesh"]); r["scales"] = [k * s for k in r["scales"]]
        e = extra.get(r.get("image"))
        if e is None: continue
        if isinstance(e, tuple):                                          # 캔버스에서 떼어 낸 손을 층 그림 좌표로
            o = np.fromfile(rig / r["mesh"], np.float32).reshape(-1, 4); w, h = Image.open(rig / r["image"]).size; ux, uy = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); cx, cy = (o[:, 0].min() + ux * np.ptp(o[:, 0]) + 660) / 2 - .5, (o[:, 1].min() + uy * np.ptp(o[:, 1])) / 2 - .5
            mxy = [(T[i, 0] * cx + T[i, 1] * cy + T[i, 2]).astype(np.float32) for i in (0, 1)]; e = straight(cv2.remap(pre(e[1]).astype(np.float32), *mxy, cv2.INTER_CUBIC).clip(0, 1))
        e[e[..., 3] < .004] = 0; Image.fromarray((e * 255 + .5).astype(np.uint8)).save(out / r["image"], optimize=True)
    for r in meta["layers"]:                                              # 뺀 층의 파일 정리
        if not any(r is k for k in keep): [(out / r[k]).unlink(missing_ok=True) for k in ("image", "mesh", "basis") if r.get(k)]
    meta["layers"] = keep; meta["key"] = out.name; (out / "live.json").write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); print("완료", out, flush=True)


if __name__ == "__main__":
    jobs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for k in sys.argv[2:] or jobs: build(jobs[k])
