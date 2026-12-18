"""다시 그리기 전에 셔츠 가슴 부분의 비치는 속옷 레이스·살빛을 지운다(입력 정리, 다시 그리기 없음).
상자 안을 큰 미디언 필터로 평평하게 만들되, 진한 선(V<75: 윤곽·검은 끈), 살·머리(따뜻한 색, 채도 0.25 이상),
끈 색(--hue-keep 범위, 채도 0.2 이상), 반투명 가장자리는 원래 픽셀을 남긴다.
--wipe 상자는 그 안의 진한 픽셀(레이스 띠)까지 주변 셔츠 색으로 메운다.
사용: python preclean_shirt.py <in.png> <out.png> --box=x0,y0,x1,y1 [--hue-keep=150-215] [--wipe=x0,y0,x1,y1 ...] [--skip=x0,y0,x1,y1 ...] [--k=25]
"""
import sys
import numpy as np, cv2
from PIL import Image

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = pos[0], pos[1]
opt = lambda k: [a[len(k) + 3:] for a in sys.argv if a.startswith("--" + k + "=")]
x0, y0, x1, y1 = [int(v) for v in opt("box")[0].split(",")]
hk = opt("hue-keep"); hlo, hhi = (int(v) for v in hk[0].split("-")) if hk else (150, 215)
k = int(opt("k")[0]) if opt("k") else 25
im = np.asarray(Image.open(src).convert("RGBA")).copy()
rgb = np.ascontiguousarray(im[..., :3]); a = im[..., 3]
crop = np.ascontiguousarray(rgb[y0:y1, x0:x1])
med = cv2.medianBlur(crop, k | 1)
hsv = cv2.cvtColor(crop, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
H, S, V = hsv[..., 0] * 360 / 256, hsv[..., 1] / 255, hsv[..., 2]
keep = (V < 75) | ((S > 0.25) & ((H < 45) | (H > 330))) | ((S > 0.2) & (H >= hlo) & (H <= hhi)) | (a[y0:y1, x0:x1] < 250)
keep = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8))
w = cv2.GaussianBlur(1 - keep.astype(np.float32), (0, 0), 1.0)[..., None]
rgb[y0:y1, x0:x1] = (med * w + crop * (1 - w)).astype(np.uint8)
for b in opt("wipe"):
    wx0, wy0, wx1, wy1 = [int(v) for v in b.split(",")]
    sub = rgb[wy0:wy1, wx0:wx1]
    dark = (cv2.cvtColor(sub, cv2.COLOR_RGB2HSV)[..., 2] < 170).astype(np.uint8)
    m = np.zeros(a.shape, np.uint8); m[wy0:wy1, wx0:wx1] = cv2.dilate(dark, np.ones((5, 5), np.uint8))
    rgb = cv2.inpaint(np.ascontiguousarray(rgb), m, 9, cv2.INPAINT_TELEA)
orig = np.asarray(Image.open(src).convert("RGB"))
for b in opt("skip"):  # 사원증 등은 손대지 않음
    sx0, sy0, sx1, sy1 = [int(v) for v in b.split(",")]
    rgb[sy0:sy1, sx0:sx1] = orig[sy0:sy1, sx0:sx1]
im[..., :3] = rgb
Image.fromarray(im, "RGBA").save(out)
print("cleaned", out)
