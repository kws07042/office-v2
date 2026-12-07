"""v002 작은 수정(로컬 처리만).
1) 생활복 pose01 컵의 브랜드 같은 원형 로고를 지워 무지 컵으로(손가락 픽셀은 보호).
2) 집옷 pose02 바지 옆 흰 줄을 지워 pose01과 같은 무지 조거로(손·머그 아래부터만).
"""
import numpy as np, cv2
from PIL import Image
D = 'CharacterArt/candidates/yujin-outfits-redraw-v002/base_2048/'
def load(n): return np.array(Image.open(D + n).convert('RGBA'))
# 1) 컵 로고: 원 안을 바로 위 무지 줄(y=950)의 열별 색으로 채운다(컵 음영은 세로 방향). 분홍 손가락은 보호.
a = load('yujin_casual_pose01_dg.png'); rgb = a[..., :3].copy()
m = np.zeros(a.shape[:2], np.uint8); cv2.circle(m, (1520, 1013), 54, 255, -1)
r, g, b = [rgb[..., i].astype(int) for i in range(3)]
finger = (r > 200) & (r - g > 35) & (r - b > 45)
m[finger] = 0
ys, xs = np.nonzero(m)
rgb[ys, xs] = rgb[950, xs]
rgb = cv2.GaussianBlur(rgb, (0, 0), 0.8) * (m[..., None] > 0) + rgb * (m[..., None] == 0)
a[..., :3] = rgb.astype(np.uint8)
# 컵 안 알파 구멍 메우기(배경 정리 때 흰 컵 일부가 투명해짐)
x0, y0, x1, y1 = 1440, 870, 1610, 1125
sub = (a[y0:y1, x0:x1, 3] > 128).astype(np.uint8)
ff = np.pad(sub, 1); h, w = ff.shape; mk = np.zeros((h + 2, w + 2), np.uint8)   # 테두리를 비워 바깥과 이어진 투명은 모두 바깥으로
cv2.floodFill(ff, mk, (0, 0), 1); holes = (ff == 0)[1:-1, 1:-1]
closed = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
fillm = holes   # 둘러싸인 구멍만(바깥 틈은 그대로)
a[y0:y1, x0:x1, 3][fillm] = 255
Image.fromarray(a).save(D + 'yujin_casual_pose01.png'); print('logo px', int((m > 0).sum()), 'alpha fill', int(fillm.sum()))
# 2) 바지 흰 줄
a = load('yujin_home_pose02_dg.png'); rgb = a[..., :3].copy()
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
m = ((hsv[..., 2] > 125) & (hsv[..., 1] < 40) & (a[..., 3] > 128)).astype(np.uint8) * 255
m[:1560] = 0; m[2760:] = 0
m = cv2.dilate(m, np.ones((5, 5), np.uint8))
m[a[..., 3] < 20] = 0
pants = (a[..., 3] > 200) & (hsv[..., 2] < 110); pants[:1560] = False
fill = np.median(rgb[pants], 0).astype(np.uint8)
tmp = rgb.copy(); tmp[a[..., 3] < 128] = fill       # 바깥(투명)은 바지색으로 채워 번짐 방지
tmp = cv2.inpaint(tmp, m, 6, cv2.INPAINT_TELEA)
rgb[m > 0] = tmp[m > 0]
a[..., :3] = rgb; Image.fromarray(a).save(D + 'yujin_home_pose02.png'); print('stripe px', int((m > 0).sum()), fill)
