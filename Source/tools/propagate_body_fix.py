"""2048 기본 몸에서 바뀐 부분만 1024 표정 그림 전부에 넣는다(바뀐 픽셀 마스크 9px 팽창, INTER_AREA 축소, 흐림 1.0, x1.5).
사용: python propagate_body_fix.py <base_2048.png> <fixed_2048.png> "<final_1024 glob>" [ymin_2048=640]
"""
import sys, glob, os, numpy as np, cv2
from PIL import Image
base, fix, pat = sys.argv[1:4]; ymin = int(sys.argv[4]) if len(sys.argv) > 4 else 640
b = np.asarray(Image.open(base).convert('RGBA')).astype(np.int16); f = np.asarray(Image.open(fix).convert('RGBA')).astype(np.int16)
m = (np.abs(f[..., :3] - b[..., :3]).max(-1) > 3) & ((b[..., 3] > 250) | (f[..., 3] > 250)); m[:ymin] = False
m = cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
H, W = b.shape[:2]
m1 = cv2.resize(m, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
m1 = np.clip(cv2.GaussianBlur(m1, (0, 0), 1.0) * 1.5, 0, 1)
f1 = np.asarray(Image.fromarray(f.astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS)).astype(np.float32)
b1 = np.asarray(Image.fromarray(b.astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS)).astype(np.float32)
sel = m1 > 0.01
for p in sorted(glob.glob(pat)):
    a = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
    # 정렬 확인: 바뀐 영역 바로 바깥 띠에서 최종본과 원본 축소본 차이
    ring = (cv2.dilate(sel.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & ~sel & (b1[..., 3] > 250)
    err = np.abs(a[..., :3][ring] - b1[..., :3][ring]).mean()
    o = a.copy(); o[..., :3] = a[..., :3] * (1 - m1[..., None]) + f1[..., :3] * m1[..., None]
    o[..., 3] = np.maximum(a[..., 3], f1[..., 3] * m1)
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(p)
    print(os.path.basename(p), 'align err %.2f' % err, 'px', int(sel.sum()))
