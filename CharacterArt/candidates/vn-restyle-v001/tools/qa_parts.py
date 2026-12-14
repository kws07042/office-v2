"""부위 확대(읽기 전용): 손(피부색 덩어리 끝)·얼굴·발을 2배로 잘라 어두운/밝은 배경에 나란히 보여 준다.
사용: python -I qa_parts.py <char_dir> <face_json> <이름> <out.jpg>
"""
import sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
C, FJ, h, out = sys.argv[1:5]
fb = json.load(open(FJ, encoding="utf-8")); fs = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 18)
tiles = []
def tile(src, box, label):
    t = []
    for col in [(45, 45, 45), (235, 235, 235)]:
        bg = Image.new("RGBA", src.size, col + (255,)); bg.alpha_composite(src); t.append(bg.crop(box).convert("RGB").resize((260, 260), Image.LANCZOS))
    T = Image.new("RGB", (524, 286), (255, 255, 255)); T.paste(t[0], (0, 26)); T.paste(t[1], (264, 26))
    ImageDraw.Draw(T).text((2, 2), label, fill=(200, 0, 0), font=fs); return T
for i, p in enumerate(["pose01", "pose02", "pose03"]):
    n = f"{h}_office_{p}_neutral"; src = Image.open(f"{C}/{h}/{n}.png").convert("RGBA"); a = np.asarray(src)
    x0, y0, x1, y1 = fb[n + ".png"]["face_box"]
    tiles.append(tile(src, (x0 - 30, y0 - 30, x1 + 30, y0 - 30 + (x1 - x0 + 60)), f"포즈{i+1} 얼굴"))
    hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV)
    sk = ((hsv[..., 0] <= 22) | (hsv[..., 0] >= 170)) & (hsv[..., 1] > 25) & (hsv[..., 1] < 150) & (hsv[..., 2] > 150) & (a[..., 3] > 200)
    sk[: y1 + 20] = False
    sk = cv2.morphologyEx(sk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    nn, lb, st, cen = cv2.connectedComponentsWithStats(sk)
    cand = sorted([k for k in range(1, nn) if st[k, 4] > 900], key=lambda k: -st[k, 4])[:4]
    pts = []
    for k in cand:
        ys, xs = np.where(lb == k); d = (xs - 512) ** 2 + ((ys - 560) * 0.6) ** 2; j = int(np.argmax(d)); cx, cy = int(xs[j]), int(ys[j])
        # 손끝에서 몸 쪽으로 조금 들어간 곳을 중심으로
        mx, my = int(xs.mean()), int(ys.mean()); cx, cy = int(cx * 0.7 + mx * 0.3), int(cy * 0.7 + my * 0.3)
        if all((cx - u) ** 2 + (cy - v) ** 2 > 110 ** 2 for u, v in pts): pts.append((cx, cy))
    for k, (cx, cy) in enumerate(pts[:3]):
        tiles.append(tile(src, (cx - 110, cy - 110, cx + 110, cy + 110), f"포즈{i+1} 피부 끝{k+1} ({cx},{cy})"))
    ys, xs = np.where(a[..., 3] > 128); yb = ys.max()
    tiles.append(tile(src, (512 - 150, yb - 250, 512 + 150, yb + 50), f"포즈{i+1} 발"))
cols = 3; rows = (len(tiles) + cols - 1) // cols
sh = Image.new("RGB", (cols * 530, rows * 292), (255, 255, 255))
for k, t in enumerate(tiles): sh.paste(t, ((k % cols) * 530, (k // cols) * 292))
sh.save(out, quality=90); print(out, len(tiles))
