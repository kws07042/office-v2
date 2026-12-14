"""다시 그린 손의 살색·외곽선을 원래 그림에 맞추기(2026-12-14).
- 원래 그림(다시 그리기 전)과 새 그림을 받아, 상자 안에서
  1) 살색: 외곽에서 3px 넘게 안쪽인 불투명 픽셀의 Lab 평균·표준편차를 원래 값에 맞춘다(명암 결은 유지).
  2) 외곽선: 원래 그림의 '외곽에서 거리별 색'(0~1px, 1~2px, 2~3px)을 재서 새 그림의 같은 거리 픽셀에 입힌다.
- 상자 경계 안쪽 8px에 걸쳐 부드럽게 원본과 섞는다.
사용: python -I -X utf8 hand_match.py <orig.png> <new.png> <out.png> --box=x0,y0,x1,y1 [--line=0.9,0.75,0.3]
"""
import sys
import numpy as np, cv2
from PIL import Image

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
orig_p, new_p, out_p = pos
x0, y0, x1, y1 = (int(v) for v in opt["box"].split(","))
ls = [float(v) for v in opt.get("line", "0.9,0.75,0.3").split(",")]

O = np.asarray(Image.open(orig_p).convert("RGBA")).astype(np.float32)
N = np.asarray(Image.open(new_p).convert("RGBA")).astype(np.float32)
out = N.copy()
o, n = O[y0:y1, x0:x1], N[y0:y1, x0:x1]
do = cv2.distanceTransform((o[..., 3] >= 128).astype(np.uint8), cv2.DIST_L2, 5)
dn = cv2.distanceTransform((n[..., 3] >= 128).astype(np.uint8), cv2.DIST_L2, 5)

# 1) 살색: Lab 평균·표준편차 맞추기
def lab(rgb): return cv2.cvtColor((rgb / 255).astype(np.float32), cv2.COLOR_RGB2LAB)
def rgbf(l): return cv2.cvtColor(l.astype(np.float32), cv2.COLOR_LAB2RGB) * 255
mo, mn = (do > 3) & (o[..., 3] >= 250), (dn > 3) & (n[..., 3] >= 250)
Lo, Ln = lab(o[..., :3]), lab(n[..., :3])
res = Ln.copy()
for c in range(3):
    so, sn = Lo[..., c][mo].std(), max(Ln[..., c][mn].std(), 1e-3)
    k = min(so / sn, 1.5)
    res[..., c] = (Ln[..., c] - Ln[..., c][mn].mean()) * k + Lo[..., c][mo].mean()
rgb = np.clip(rgbf(res), 0, 255)

# 2) 외곽선: 원래 그림의 거리별 색을 같은 거리에 입힘
prof = []
for lo, hi in [(0, 1), (1, 2), (2, 3)]:
    m = (do > lo) & (do <= hi) & (o[..., 3] >= 128)
    prof.append(np.median(o[..., :3][m], 0))
for (lo, hi), col, s in zip([(0, 1), (1, 2), (2, 3)], prof, ls):
    m = (dn > lo) & (dn <= hi)
    rgb[m] = rgb[m] * (1 - s) + col * s
semi = (n[..., 3] > 0) & (n[..., 3] < 128)  # 반투명 가장자리도 외곽선 색
rgb[semi] = rgb[semi] * (1 - ls[0]) + prof[0] * ls[0]

# 상자 경계에서 부드럽게 섞기
h, w = y1 - y0, x1 - x0
wgt = np.ones((h, w), np.float32)
yy, xx = np.mgrid[0:h, 0:w]
edge = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
wgt = np.clip(edge / 8, 0, 1)[..., None]
# 외곽 계단 완화: 알파를 살짝 흐리고(원래 그림의 부드러운 외곽과 맞춤), 새로 생긴 반투명 픽셀은 외곽선 색으로
sig = float(opt.get("asmooth", 0.9))
na = cv2.GaussianBlur(n[..., 3], (0, 0), sig) if sig > 0 else n[..., 3].copy()
grown = (na > 0) & (n[..., 3] < 128)
rgb[grown] = prof[0]
out[y0:y1, x0:x1, :3] = rgb * wgt + n[..., :3] * (1 - wgt)
out[y0:y1, x0:x1, 3] = na * wgt[..., 0] + n[..., 3] * (1 - wgt[..., 0])
Image.fromarray(out.round().clip(0, 255).astype(np.uint8), "RGBA").save(out_p)
print("저장", out_p, "외곽 색", [tuple(int(v) for v in p) for p in prof])
