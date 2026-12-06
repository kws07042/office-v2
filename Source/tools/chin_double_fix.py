"""턱 이중선 정리(1024, 로컬 픽셀만, 생성 모델 없음). 얼굴을 얼굴형째 옮긴 뒤 원래 몸의 턱선·밝은 턱 띠가 새 턱선 아래에 남아 턱이 두 개로 보일 때.
열마다(x X0~X1): y=Y0에서 얼굴 피부(밝기 200 이상)로 시작하는 열만 본다. 피부가 끝나는 곳 c(턱)를 찾고, 턱선(최대 3px)을 지난 뒤 c+14까지
그 열의 목 색(c+15~c+20 중앙값)과 밝기가 9 넘게 다른 픽셀을 목 색으로 바꾼다. 머리카락으로 시작하는 열은 건드리지 않는다. 알파는 그대로.
처음 쓴 곳: 유진 집옷 pose02(2026-12-06), X0=484, X1=548, Y0=240. 다른 그림은 상수를 그 턱 위치에 맞춰 바꿔 쓴다.
사용: python chin_double_fix.py <out_dir> <in.png> [...]
"""
import sys, os, numpy as np, cv2
from PIL import Image
out_dir = sys.argv[1]; os.makedirs(out_dir, exist_ok=True)
X0, X1, Y0 = 484, 548, 240
for p in sys.argv[2:]:
    a = np.asarray(Image.open(p).convert("RGBA")).copy(); rgb = a[..., :3].astype(np.float32); lum = rgb.mean(-1)
    m = np.zeros(lum.shape, np.float32); fill = rgb.copy()
    for x in range(X0, X1):
        if lum[Y0, x] < 200: continue
        c = Y0
        while lum[c, x] >= 200 and c < Y0 + 30: c += 1
        s = c
        d = next((y for y in range(c, c + 3) if lum[y, x] < 130), None)
        if d is None: s = c + 3
        else:
            s = d
            while lum[s, x] < 150 and s < d + 3: s += 1
        ref = np.median(rgb[c + 15:c + 21, x], 0)
        for y in range(s, c + 15):
            if abs(lum[y, x] - ref.mean()) > 9: m[y, x] = 1; fill[y, x] = ref
    w = np.clip(cv2.GaussianBlur(m, (0, 0), 0.8) * 1.6, 0, 1)[..., None]
    sm = cv2.GaussianBlur(fill, (0, 0), 1.0)
    out = rgb * (1 - w) + np.where(m[..., None] > 0, fill, sm) * w
    a[..., :3] = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(os.path.join(out_dir, os.path.basename(p))); print(os.path.basename(p), "px", int(m.sum()))
