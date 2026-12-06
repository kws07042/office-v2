"""집옷 pose01 바지 색을 pose02 바지(진회색)에 맞춘다(Lab 평균·표준편차 옮기기). 피부·슬리퍼는 건드리지 않는다. 로컬 처리만."""
import sys
import numpy as np, cv2
from PIL import Image
src, ref, out = sys.argv[1:4]
def pants(a, y0, y1, no_purple=False):
    hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV)
    m = (a[..., 3] > 200) & (hsv[..., 1] < 60) & (hsv[..., 2] < 170)   # 저채도·어두운 천(피부·크림 슬리퍼 제외)
    if no_purple:   # 바꿀 쪽: 보라 후드 그늘은 빼고 갈색빛 바지만
        m &= ~((hsv[..., 0] > 105) & (hsv[..., 1] > 12))
    m[:y0] = False; m[y1:] = False
    return m
a = np.array(Image.open(src).convert('RGBA')); r = np.array(Image.open(ref).convert('RGBA'))
ma, mr = pants(a, 1540, 2800, True), pants(r, 1750, 2800)
la = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2LAB).astype(float); lr = cv2.cvtColor(r[..., :3], cv2.COLOR_RGB2LAB).astype(float)
o = la.copy()
for c in range(3):
    sa, sr = la[..., c][ma], lr[..., c][mr]
    o[..., c][ma] = (sa - sa.mean()) / (sa.std() + 1e-6) * sr.std() + sr.mean()
    print(c, round(sa.mean(), 1), '->', round(sr.mean(), 1))
# 경계는 부드럽게 섞는다
w = cv2.GaussianBlur(ma.astype(np.float32), (0, 0), 1.5)[..., None]
rgb = cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(float)
a[..., :3] = np.clip(rgb * w + a[..., :3] * (1 - w), 0, 255).astype(np.uint8)
Image.fromarray(a).save(out); print('pixels', ma.sum(), mr.sum())
