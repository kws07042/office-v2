# shorten_hand.py in out  — 6차: 캐주얼1 늘어뜨린 손(2048)의 손가락을 짧고 모이게 줄인다(손목 위는 그대로).
# 손목선 y0 아래를 세로 sy배로 줄이고, 아래로 갈수록 가로를 cx 쪽으로 sx배까지 모은다. 바지(x>=XMAX)는 건드리지 않는다.
import sys
import numpy as np, cv2
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
X0, X1, Y0, Y1, XMAX, CX = 585, 772, 1555, 1730, 768, 690
import os
SY, SX = float(os.environ.get("SY", 0.80)), float(os.environ.get("SX", 0.82))
a = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
h, w = a.shape[:2]
layer = np.zeros_like(a)
layer[Y0 - 20:Y1, X0:XMAX] = a[Y0 - 20:Y1, X0:XMAX]
# 목적 좌표 → 원본 좌표 맵
ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
t = np.clip((ys - Y0) / (Y1 - Y0), 0, 1)
s = 1 - (1 - SX) * t
mapy = np.where(ys >= Y0, Y0 + (ys - Y0) / SY, ys)
mapx = np.where(ys >= Y0, CX + (xs - CX) / s, xs)
# 프리멀티플라이로 경계 번짐 없이 변형
pm = layer.copy(); pm[..., :3] *= pm[..., 3:4] / 255
warped = cv2.remap(pm, mapx, mapy, cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
warped = np.clip(warped, 0, 255)
out = a.copy()
reg = (slice(Y0, Y1 + 40), slice(X0 - 10, XMAX))
out[reg] = 0  # 원래 손가락 지우고
wa = warped[..., 3:4] / 255
base = out[..., :3] * out[..., 3:4] / 255
col = warped[..., :3] + base * (1 - wa)
al = warped[..., 3:4] + out[..., 3:4] * (1 - wa)
out[..., :3] = np.where(al > 0, col / np.maximum(al / 255, 1e-3), 0)
out[..., 3:4] = al
# 손목선 위(Y0-20~Y0)는 원본 유지
out[Y0 - 20:Y0, X0:XMAX] = a[Y0 - 20:Y0, X0:XMAX]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA").save(dst)
print(dst)
