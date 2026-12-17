# 리그 프레임(2080x3120)을 게임용 몸 입상(1040x1560)과 얼굴 파츠(표정·깜빡임·입 모양)로 나눈다.
import sys, os, json, hashlib
import numpy as np
from PIL import Image, ImageFilter
FR, GAME, who = sys.argv[1], sys.argv[2], sys.argv[3]
POSES = ["casual_pose01", "casual_pose02", "office_pose01", "office_pose02", "office_pose03"]
EXPRS = ["neutral", "smile", "laugh", "blush", "sad", "serious", "surprise", "pout", "teary"]
SUFFIX = ["", "_blink1", "_blink", "_talk1", "_talk2"]
HALF = (1040, 1560)
rig_dir = os.path.join(GAME, "images/characters", who, "rig")
os.makedirs(rig_dir, exist_ok=True)

def load(name):
    p = os.path.join(FR, name + ".png")
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert("RGBA")
    assert im.size == (2080, 3120), (p, im.size)
    return im.convert("RGBa").resize(HALF, Image.LANCZOS).convert("RGBA")

def arr(im):
    return np.asarray(im).astype(np.int16)

def diff_mask(a, b, thr=4):
    pa, pb = arr(a), arr(b)
    # 미리 곱한 색으로 비교해 투명한 곳의 색 차이는 무시한다.
    pa = pa[..., :3] * pa[..., 3:4] // 255
    pb = pb[..., :3] * pb[..., 3:4] // 255
    d = np.abs(pa - pb).max(axis=2)
    return d > thr

def soft(mask, grow=3, blur=1.2):
    m = Image.fromarray((mask * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(grow * 2 + 1)).filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m).astype(np.float32) / 255.0

meta = {}
for outfit_pose in POSES:
    outfit, pose = outfit_pose.split("_")
    key = "%s_%s_%s" % (who, outfit, pose)
    base = load(outfit_pose + "_neutral")
    frames = {}
    for e in EXPRS:
        for s in SUFFIX:
            im = load(outfit_pose + "_" + e + s)
            if im is not None:
                frames[e + s] = im
    # 이 포즈에서 바뀌는 곳 전체를 덮는 하나의 상자
    union = np.zeros((HALF[1], HALF[0]), bool)
    for im in frames.values():
        union |= diff_mask(im, base)
    ys, xs = np.nonzero(union)
    pad = 10
    x0, y0 = max(0, xs.min() - pad) & ~1, max(0, ys.min() - pad) & ~1
    x1, y1 = min(HALF[0], xs.max() + pad + 1), min(HALF[1], ys.max() + pad + 1)
    opaque = np.asarray(base)[..., 3] >= 250
    lost = int((union & ~opaque).sum())
    body_path = os.path.join(rig_dir, key + "_body.png")
    base.save(body_path, optimize=True)
    alpha = np.asarray(base)[..., 3]
    rows = np.nonzero((alpha > 16).any(axis=1))[0]
    face_dir = os.path.join(rig_dir, "face")
    os.makedirs(face_dir, exist_ok=True)

    def write(name, im, ref):
        m = diff_mask(im, ref)
        a = soft(m) * opaque
        px = np.asarray(im).copy()
        px[..., 3] = (a * 255).round().astype(np.uint8)
        crop = Image.fromarray(px).crop((x0, y0, x1, y1))
        crop.save(os.path.join(face_dir, "%s_%s.png" % (key, name)), optimize=True)

    for e in EXPRS:
        fe = frames[e]
        write(e, fe, base)                       # 표정: 기본 얼굴과 다른 곳만
        for s in SUFFIX[1:]:
            if e + s in frames:
                write(e + s, frames[e + s], fe)  # 깜빡임·입: 그 표정과 다른 곳만
    meta[key] = {"box": [int(x0), int(y0), int(x1 - x0), int(y1 - y0)], "metrics": [int(rows.min()), int(rows.max()) + 1],
                 "lost_px": lost, "body_sha256": hashlib.sha256(open(body_path, "rb").read()).hexdigest()}
    print(key, meta[key]["box"], "lost", lost, "frames", len(frames))
json.dump(meta, open(os.path.join(FR, "meta.json"), "w"), indent=1)
