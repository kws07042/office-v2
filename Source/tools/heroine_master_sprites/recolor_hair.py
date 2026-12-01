"""서윤 안쪽 분홍 머리를 어두운 머리색으로 바꾼다(픽셀 색 변환, 다시 그리기 없음).
범위: 머리 높이(y < y_max)의 분홍(색상 310~360·0~12도, 채도 0.22 이상) 픽셀만. 얼굴 상자(눈·입·볼)는 제외.
채도에 따라 부드럽게 섞어 경계가 티 나지 않게 한다. 알파는 그대로.
사용: python recolor_hair.py <in.png> <out.png> [y_max=1300]  (다시 그린 몸은 분홍이 없으니 y_max=560으로 머리만)
"""
import sys
import numpy as np, cv2
from PIL import Image

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = pos[0], pos[1]
y_max = int(pos[2]) if len(pos) > 2 else 1300
EXTRA = [tuple(int(v) for v in a[7:].split(",")) for a in sys.argv if a.startswith("--excl=")]  # 손 등 추가 제외 사각형
# 제외: 눈·입·볼 타원(서윤 v2 마스터), 목 아래 몸 가운데(손·목 피부)
EXCL_ELL = [(922, 326, 1032, 384), (1070, 322, 1172, 386), (990, 422, 1090, 476), (930, 380, 1010, 430), (1080, 380, 1160, 430),
            (1160, 270, 1252, 445)]  # 마지막: 오른쪽 귀
CENTER = (975, 560, 1195, 760)  # 목 앞 손(pose01)
im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32)
rgb = im[..., :3]
hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
H, S, V = hsv[..., 0] * 360 / 256, hsv[..., 1] / 255, hsv[..., 2] / 255
pink = ((H > 310) | (H < 12)).astype(np.float32)
w = pink * np.clip((S - 0.22) / 0.18, 0, 1)
w[y_max:] = 0
ex = np.zeros(w.shape, np.uint8)
for x0, y0, x1, y1 in EXCL_ELL:
    cv2.ellipse(ex, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2 + 6, (y1 - y0) // 2 + 6), 0, 0, 360, 1, -1)
ex[CENTER[1]:CENTER[3], CENTER[0]:CENTER[2]] = 1
for x0, y0, x1, y1 in EXTRA:
    ex[y0:y1, x0:x1] = 1
w[ex > 0] = 0
w = cv2.GaussianBlur(w, (0, 0), 1.2)
base = np.array([40, 34, 56], np.float32)  # 어두운 자줏빛 검정(머리 기본색)
new = np.clip(base[None, None] * (0.55 + 1.1 * V[..., None]), 0, 255)
rgb2 = rgb * (1 - w[..., None]) + new * w[..., None]
res = np.dstack([rgb2, im[..., 3]]).clip(0, 255).astype(np.uint8)
Image.fromarray(res, "RGBA").save(out)
print("recolored", out, "pixels", int((w > 0.5).sum()))
