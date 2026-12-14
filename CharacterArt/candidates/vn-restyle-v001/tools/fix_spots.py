"""작은 국소 결함 손보기(2026-12-14).
  --erase=x0,y0,x1,y1  상자 안 가는(두께 4px 이하) 불투명 선을 투명으로 지움(꺾인 머리 가닥 등)
  --dot=x0,y0,x1,y1    상자 안 회색(채도 낮은) 점을 주변 색으로 칠함
사용: python -I fix_spots.py <in.png> <out.png> [--erase=...] [--dot=...]
"""
import sys
import numpy as np, cv2
from PIL import Image
src, dst = [a for a in sys.argv[1:] if not a.startswith("--")]
im = np.array(Image.open(src).convert("RGBA")); rgb = im[..., :3].copy(); a = im[..., 3].copy()
for arg in sys.argv[1:]:
    if not arg.startswith("--"): continue
    k, v = arg[2:].split("="); x0, y0, x1, y1 = (int(t) for t in v.split(","))
    if k == "erase":
        m = (a[y0:y1, x0:x1] > 0).astype(np.uint8)
        thick = cv2.dilate(cv2.erode(m, np.ones((5, 5), np.uint8)), np.ones((5, 5), np.uint8))
        thin = m & (1 - thick); a[y0:y1, x0:x1][thin > 0] = 0
        print("지운 가는 선", int(thin.sum()))
    if k == "dot":
        sub = rgb[y0:y1, x0:x1].astype(np.float32); sat = (sub.max(2) - sub.min(2)) / np.maximum(sub.max(2), 1)
        m = np.zeros(a.shape, np.uint8); m[y0:y1, x0:x1] = ((sat < 0.18) & (a[y0:y1, x0:x1] > 0)).astype(np.uint8)
        m = cv2.dilate(m, np.ones((3, 3), np.uint8)); rgb = np.where(m[..., None] > 0, cv2.inpaint(rgb, m, 3, cv2.INPAINT_TELEA), rgb)
        print("칠한 점", int(m.sum()))
Image.fromarray(np.dstack([rgb, a]), "RGBA").save(dst)
