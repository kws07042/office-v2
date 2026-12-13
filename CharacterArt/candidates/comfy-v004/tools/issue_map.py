# issue_map.py <characters> <diag.json> <who> <out.png> — 캐릭터 포즈별 neutral 위에 자동 검사 표시(읽기 전용)
# 자홍 원: 몸 안 작은 투명 구멍 / 노랑 원: 떨어진 조각 / 하늘색 점: 경계의 초록·파랑·보라·분홍 픽셀
# 빨강 점: 같은 포즈 다른 표정과 얼굴 상자 밖에서 다른 픽셀 / 초록 상자: 얼굴 상자
import sys, os, json, glob
import numpy as np, cv2
from PIL import Image, ImageDraw

root, dj, who, out = sys.argv[1:5]
D = json.load(open(dj, encoding="utf-8"))
K3 = np.ones((3, 3), np.uint8)
poses = sorted({r["pose_group"] for k, r in D.items() if k.startswith(who + "_")})
tiles = []
for g in poses:
    names = [k for k, r in D.items() if r["pose_group"] == g]
    base = next((n for n in names if n.endswith("_neutral.png")), names[0])
    a = np.asarray(Image.open(os.path.join(root, who, base)).convert("RGBA"))
    A = a[..., 3]; body = A > 16
    bg = np.zeros_like(a[..., :3]); bg[:] = (34, 30, 38)
    al = A[..., None] / 255.0
    rgb = (a[..., :3] * al + bg * (1 - al)).astype(np.uint8)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    edge = body & (cv2.dilate((~body).astype(np.uint8), K3) > 0)
    band = (cv2.dilate(edge.astype(np.uint8), K3) > 0) & body
    r_, g_, b_ = [a[..., i].astype(int) for i in range(3)]
    fringe = band & (((g_ > r_ + 25) & (g_ > b_ + 15)) | ((b_ > r_ + 30) & (b_ > g_ + 10)) |
                     ((b_ > g_ + 25) & (r_ > g_ + 15) & (abs(r_ - b_) < 50)) | ((r_ > g_ + 45) & (b_ > g_ + 20) & (r_ > b_ + 10) & (r_ > 170)))
    ys, xs = np.where(fringe)
    for x, y in zip(xs, ys):
        d.point((x, y), fill=(0, 230, 255))
    union = np.zeros(A.shape, bool)
    for n in names:
        if n == base: continue
        b2 = np.asarray(Image.open(os.path.join(root, who, n)).convert("RGBA"))
        union |= np.abs(b2.astype(int) - a.astype(int)).max(-1) > 8
    fb = D[base].get("face_box")
    if fb:
        union[max(fb[1], 0):fb[3], max(fb[0], 0):fb[2]] = False
        d.rectangle(fb, outline=(0, 255, 0), width=2)
    ys, xs = np.where(union)
    for x, y in zip(xs, ys):
        d.point((x, y), fill=(255, 40, 40))
    r = D[base]
    for h in r["holes_list"]:
        cx, cy = h["x"] + h["w"] / 2, h["y"] + h["h"] / 2; rr = max(h["w"], h["h"]) / 2 + 10
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 0, 255), width=3)
    for f in r["fragments_list"]:
        cx, cy = f["x"] + f["w"] / 2, f["y"] + f["h"] / 2; rr = max(f["w"], f["h"]) / 2 + 12
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 230, 0), width=3)
    ys, xs = np.where(body)
    im = im.crop((max(xs.min() - 20, 0), 0, min(xs.max() + 20, 1024), 1536))
    d = ImageDraw.Draw(im); d.text((6, 6), g.split("_", 1)[1], fill=(255, 255, 255))
    tiles.append(im)
k = 0.5
tiles = [t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS) for t in tiles]
W = sum(t.width for t in tiles) + 6 * (len(tiles) - 1)
sh = Image.new("RGB", (W, tiles[0].height), "white"); x = 0
for t in tiles:
    sh.paste(t, (x, 0)); x += t.width + 6
sh.save(out); print(out, sh.size)
