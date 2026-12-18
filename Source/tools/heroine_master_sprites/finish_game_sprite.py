"""2048x3072 투명 입상을 윤곽 정리 후 게임 규격 1024x1536(머리끝 44·발끝 1509, 가운데)으로 만든다. 로컬 처리만.
윤곽 정리: 가장 큰 덩어리만, 작은 구멍 메움, 알파 미디언(울퉁불퉁한 돌기 제거), 가장자리 가파른 곡선, 반투명 가장자리 색 보정.
사용: python finish_game_sprite.py <in_2048.png> <out_1024.png> [--median=7]
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(pos[0]), Path(pos[1])
med = int(next((a[9:] for a in sys.argv if a.startswith("--median=")), 7))
if out.exists():
    sys.exit("이미 있음: %s" % out)
im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
rgb, a = im[..., :3], im[..., 3]
solid = (a > 128).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
solid = (lab == keep).astype(np.uint8)
# 작은 구멍(<400px) 메움: 배경과 이어지지 않은 작은 투명 덩어리
inv = 1 - solid
n2, lab2, st2, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
for i in range(1, n2):
    if st2[i, cv2.CC_STAT_AREA] < 400:
        solid[lab2 == i] = 1
# 돌기 제거: 미디언 후 가우시안으로 가장자리 1~2px 부드럽게
sm = cv2.medianBlur(solid * 255, med).astype(np.float32) / 255
sm = cv2.GaussianBlur(sm, (0, 0), 1.2)
na = np.clip((sm - 0.5) * 2.2 + 0.5, 0, 1)
# 새 가장자리 색: 원래 반투명/바깥 픽셀은 안쪽 색으로 번지게(배경색 테 방지)
inner = (a > 230) & (solid > 0)
fill = rgb.copy()
mask = (~inner).astype(np.uint8)
for c in range(3):
    fill[..., c] = cv2.inpaint(np.clip(rgb[..., c], 0, 255).astype(np.uint8), mask * (cv2.dilate(solid, np.ones((9, 9), np.uint8)) > 0).astype(np.uint8), 3, cv2.INPAINT_TELEA)
rgb2 = np.where(inner[..., None], rgb, fill)
# 축소(premultiplied)
ys, xs = np.nonzero(na > 0.06)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
s = (1509 - 44) / float(y1 - y0)
pm = np.dstack([rgb2 * na[..., None], na * 255])
nw, nh = round(2048 * s), round(3072 * s)
pm = cv2.resize(pm, (nw, nh), interpolation=cv2.INTER_AREA)
al = pm[..., 3:4]
col = np.where(al > 0, np.clip(pm[..., :3] * 255 / np.maximum(al, 1e-3), 0, 255), 0)
small = np.dstack([col, np.clip(al, 0, 255)]).astype(np.uint8)
canvas = np.zeros((1536, 1024, 4), np.uint8)
ox = round(512 - (x0 + x1) / 2 * s); oy = round(44 - y0 * s)
sy0, sx0 = max(0, -oy), max(0, -ox)
dy0, dx0 = max(0, oy), max(0, ox)
hh = min(nh - sy0, 1536 - dy0); ww = min(nw - sx0, 1024 - dx0)
canvas[dy0:dy0 + hh, dx0:dx0 + ww] = small[sy0:sy0 + hh, sx0:sx0 + ww]
out.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray(canvas, "RGBA").save(out)
A = canvas[..., 3]; ys, xs = np.nonzero(A > 16)
print("saved", out.name, "bbox", xs.min(), ys.min(), xs.max(), ys.max())
