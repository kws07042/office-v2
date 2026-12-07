# hand_tone.py in out x0,y0,x1,y1 [box ...] [--k=0.7]
# 5차: 다시 그린 손의 손가락 쪽 진한 갈색 그림자를 얼굴 그림자 정도의 밝은 살색 그림자로 올린다.
# 상자 안에서 '어두운 살색'(붉은 기 있는 갈색) 픽셀만 고르고, 외곽선(검정)·옷(올리브·베이지·회색)은 건드리지 않는다.
import sys
import numpy as np
from PIL import Image, ImageFilter

a = [x for x in sys.argv[1:] if not x.startswith("--")]
k = float(next((x.split("=")[1] for x in sys.argv[1:] if x.startswith("--k=")), 0.7))
src, dst, boxes = a[0], a[1], [tuple(map(int, b.split(","))) for b in a[2:]]
im = Image.open(src).convert("RGBA")
px = np.asarray(im).astype(np.float32)
r, g, b, al = px[..., 0], px[..., 1], px[..., 2], px[..., 3]
inbox = np.zeros(r.shape, bool)
for x0, y0, x1, y1 in boxes:
    inbox[y0:y1, x0:x1] = True
gr = g / np.maximum(r, 1); br = b / np.maximum(r, 1)
dark_skin = inbox & (al > 160) & (r > 95) & (r < 205) & (gr > 0.52) & (gr < 0.76) & (br > 0.45) & (br < 0.75) & (r - g > 30)
# 목표 그림자색: 같은 상자 안 밝은 살색의 0.9배 정도
light = inbox & (al > 200) & (r > 215) & (gr > 0.70) & (gr < 0.90) & (br > 0.6)
ref = px[light][:, :3].mean(0) if light.sum() > 200 else np.array([246, 200, 184], np.float32)
target = ref * np.array([0.93, 0.84, 0.84])
m = Image.fromarray((dark_skin * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
m = np.asarray(m).astype(np.float32)[..., None] / 255 * inbox[..., None]
cur = px[dark_skin][:, :3].mean(0) if dark_skin.sum() else target
# 색 비율로 밝게 올리고(질감 유지) 목표색 쪽으로 섞기
scaled = np.clip(px[..., :3] * (target / np.maximum(cur, 1)), 0, 255)
# 외곽선 근처 어두운 픽셀(밝기<70)은 그대로
lum = px[..., :3].mean(-1, keepdims=True)
w = m * k * (lum > 70)
px[..., :3] = px[..., :3] * (1 - w) + scaled * w
Image.fromarray(px.astype(np.uint8), "RGBA").save(dst)
print(dst, "dark", int(dark_skin.sum()), "cur", cur.round(), "target", target.round())
