"""regen_pose 결과의 초록 배경 흔적 정리: 배경색(150,190,160)에 가까운 픽셀은 투명하게, 초록 기운이 남은 가장자리 픽셀은 초록을 뺀다.
사용: python degreen.py <in.png> <out.png>
"""
import sys
import numpy as np, cv2
from PIL import Image

BG = np.array([150, 190, 160], np.float32)
im = np.asarray(Image.open(sys.argv[1]).convert("RGBA")).astype(np.float32)
rgb, a = im[..., :3], im[..., 3]
dist = np.abs(rgb - BG).max(-1)
green = rgb[..., 1] - (rgb[..., 0] + rgb[..., 2]) / 2
# 배경색과 거의 같은 픽셀(머리카락 사이 틈 등): 투명
a = np.where(dist < 30, 0, a)
# 초록 기운: 몸 안쪽이 아닌 곳(윤곽에서 40px 이내)만 초록 성분을 R·B 평균으로 낮춤
near = cv2.dilate((a < 128).astype(np.uint8), np.ones((81, 81), np.uint8)) > 0
fix = near & (green > 6) & (rgb[..., 1] > rgb[..., 0] - 8)  # 따뜻한 색(머스터드·낙타색, R이 G보다 큼)은 초록 흔적이 아님
rgb[..., 1] = np.where(fix, (rgb[..., 0] + rgb[..., 2]) / 2 + np.clip(green, 0, None) * 0.15, rgb[..., 1])
a = cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
Image.fromarray(np.dstack([rgb, a]).clip(0, 255).astype(np.uint8), "RGBA").save(sys.argv[2])
print("degreen", sys.argv[2], "cleared", int((dist < 30).sum()), "fixed", int(fix.sum()))
