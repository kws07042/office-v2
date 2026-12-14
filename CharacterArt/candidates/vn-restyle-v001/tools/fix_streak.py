"""밝은 줄(누끼·합성 이음매) 지우기(2026-12-14). 상자 안의 밝은 픽셀(평균 > 기준)을 주변의 어두운 색(재킷·머리 선)으로 바꾼다.
상자 끝에 ':thin'을 붙이면 두께 5px 넘는 밝은 덩어리(손·피부)는 남긴다.
사용: python -I fix_streak.py <in.png> <out.png> [--lum=110] x0,y0,x1,y1[:thin] ...
"""
import sys
import numpy as np, cv2
from PIL import Image
args = [a for a in sys.argv[1:] if not a.startswith("--")]; opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
src, dst = args[:2]; lum = float(opt.get("lum", 110))
im = np.array(Image.open(src).convert("RGBA")); rgb = im[..., :3].copy(); a = im[..., 3].copy()
mask = np.zeros(a.shape, np.uint8)
for b in args[2:]:
    thin = b.endswith(":thin"); x0, y0, x1, y1 = (int(v) for v in b.split(":")[0].split(","))
    m = ((rgb[y0:y1, x0:x1].mean(2) > lum) & (a[y0:y1, x0:x1] > 60)).astype(np.uint8)
    if thin:
        m &= 1 - cv2.dilate(cv2.erode(m, np.ones((5, 5), np.uint8)), np.ones((7, 7), np.uint8))
    mask[y0:y1, x0:x1] |= m
mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
# 마스크 밖 이웃 중 어두운 색으로: 마스크를 흰색으로 두고 최소값 필터를 반복해 안쪽까지 채운다
work = rgb.astype(np.int16); work[mask > 0] = 999; out = work.copy()
for _ in range(12):
    mn = np.stack([cv2.erode(np.where(out[..., c] > 255, 255, out[..., c]).astype(np.uint8), np.ones((3, 3), np.uint8)) for c in range(3)], -1).astype(np.int16)
    todo = (out[..., 0] > 255) & (mn.max(2) < 255)
    out[todo] = mn[todo]
    if not (out[..., 0] > 255).any(): break
out = np.where(out > 255, rgb, out).astype(np.uint8)
sm = cv2.GaussianBlur(out, (3, 3), 0); out = np.where(mask[..., None] > 0, sm, rgb)
a[mask > 0] = 255
Image.fromarray(np.dstack([out, a]), "RGBA").save(dst)
print(dst.split("/")[-1], "바꾼 픽셀", int(mask.sum()))
