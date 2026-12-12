# review_sheets.py <characters 폴더> <diag.json> <out 폴더> — 육안 검수용 시트(읽기 전용).
# body_<pose>.png : neutral 전신을 위/아래 반으로 나눠 밝은·어두운 배경 2x2(1배)
# hair_<pose>.png : 머리·어깨 외곽(위 32%)을 2배로, 밝은(위)·어두운(아래)
# face_<pose>.png : 그 포즈 모든 표정 얼굴을 FS배(기본 3, 시트 표시 후 약 3~4배)로 한 장에(밝은 배경)
import sys, os, json, glob
from PIL import Image, ImageDraw
import numpy as np

root, dj, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
D = json.load(open(dj, encoding="utf-8"))
FS = int(os.environ.get("FS", "3"))
LIGHT, DARK = (238, 238, 242, 255), (34, 30, 38, 255)
ORDER = ["neutral", "smile", "laugh", "blush", "pout", "sad", "serious", "surprise", "teary"]


def on(im, c):
    bg = Image.new("RGBA", im.size, c); bg.alpha_composite(im); return bg.convert("RGB")


groups = {}
for k, r in D.items():
    groups.setdefault(r["pose_group"], []).append(k)
for g, names in sorted(groups.items()):
    who = g.split("_")[0]
    names.sort(key=lambda n: ORDER.index(n.rsplit("_", 1)[1][:-4]) if n.rsplit("_", 1)[1][:-4] in ORDER else 99)
    base = next(n for n in names if n.endswith("_neutral.png")) if any(n.endswith("_neutral.png") for n in names) else names[0]
    im = Image.open(os.path.join(root, who, base)).convert("RGBA")
    A = np.asarray(im)[..., 3]; ys, xs = np.where(A > 16)
    x0, x1, y0, y1 = max(xs.min() - 12, 0), min(xs.max() + 12, 1024), max(ys.min() - 12, 0), min(ys.max() + 12, 1536)
    mid = (y0 + y1) // 2
    up, lo = im.crop((x0, y0, x1, mid)), im.crop((x0, mid, x1, y1))
    w, h = x1 - x0, max(mid - y0, y1 - mid)
    sh = Image.new("RGB", (w * 4 + 24, h), "white")
    for i, (part, c) in enumerate([(up, LIGHT), (up, DARK), (lo, LIGHT), (lo, DARK)]):
        sh.paste(on(part, c), (i * (w + 8), 0))
    ImageDraw.Draw(sh).text((4, 4), g + " (neutral)", fill=(180, 0, 40))
    sh.save(os.path.join(out, f"body_{g}.png"))
    hy1 = y0 + int((y1 - y0) * 0.32)
    hair = im.crop((x0, y0, x1, hy1)); hw, hh = hair.size
    hs = Image.new("RGB", (hw * 2, hh * 4 + 8), "white")
    hs.paste(on(hair, LIGHT).resize((hw * 2, hh * 2), Image.NEAREST), (0, 0))
    hs.paste(on(hair, DARK).resize((hw * 2, hh * 2), Image.NEAREST), (0, hh * 2 + 8))
    ImageDraw.Draw(hs).text((4, 4), g + " hair 2x", fill=(180, 0, 40))
    hs.save(os.path.join(out, f"hair_{g}.png"))
    fb = D[base].get("face_box")
    if not fb:
        continue
    cx, cy = (fb[0] + fb[2]) // 2, (fb[1] + fb[3]) // 2
    fw, fh = max(fb[2] - fb[0] + 40, 170), max(fb[3] - fb[1] + 50, 180)
    box = (cx - fw // 2, cy - fh // 2, cx + fw // 2, cy + fh // 2)
    tiles = []
    for n in names:
        f = Image.open(os.path.join(root, who, n)).convert("RGBA").crop(box)
        t = on(f, LIGHT).resize((f.width * FS, f.height * FS), Image.LANCZOS)
        ImageDraw.Draw(t).text((6, 6), n[:-4], fill=(180, 0, 40)); tiles.append(t)
    tw, th = tiles[0].size; cols = 4; rows = (len(tiles) + cols - 1) // cols
    s = Image.new("RGB", (tw * cols + 6 * (cols - 1), th * rows + 6 * (rows - 1)), "white")
    for i, t in enumerate(tiles):
        s.paste(t, ((i % cols) * (tw + 6), (i // cols) * (th + 6)))
    s.save(os.path.join(out, f"face_{g}.png"))
print("sheets ->", out, len(groups), "poses")
