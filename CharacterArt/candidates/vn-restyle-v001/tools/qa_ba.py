"""고치기 전후 비교(읽기 전용): 원래 검사에서 찾은 구멍 위치마다 [전-밝은 배경 | 후-밝은 배경 | 후-어두운 배경].
사용: python -I qa_ba.py <char_dir> <fix_dir> <qa_dir> <이름> <out.jpg>
"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
C, F, Q, h, out = sys.argv[1:6]
fs = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 15); tiles = []
for i, p in enumerate(["pose01", "pose02", "pose03"]):
    n = f"{h}_office_{p}_neutral"; r = json.load(open(f"{Q}/{n}.json", encoding="utf-8"))
    A = Image.open(f"{C}/{h}/{n}.png").convert("RGBA"); B = Image.open(f"{F}/{n}.png").convert("RGBA")
    filled = json.load(open(f"{F}/{n}.json", encoding="utf-8"))["filled"]
    for k, hd in enumerate(r["holes"]):
        cx, cy = hd["x"] + hd["w"] // 2, hd["y"] + hd["h"] // 2; s = min(260, max(70, hd["w"], hd["h"]) + 30)
        b = (cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)
        did = any(abs(f["x"] - hd["x"]) <= 2 and abs(f["y"] - hd["y"]) <= 2 for f in filled)
        t = []
        for img, col in [(A, (235, 235, 235)), (B, (235, 235, 235)), (B, (45, 45, 45))]:
            bg = Image.new("RGBA", img.size, col + (255,)); bg.alpha_composite(img); t.append(bg.crop(b).convert("RGB").resize((150, 150), Image.LANCZOS))
        T = Image.new("RGB", (458, 172), (255, 255, 255))
        for j, x in enumerate(t): T.paste(x, (j * 154, 22))
        ImageDraw.Draw(T).text((2, 2), f"포즈{i+1} #{k+1} ({cx},{cy}) {'메움' if did else '그대로'}", fill=(0, 120, 0) if did else (150, 150, 150), font=fs)
        tiles.append(T)
cols = 3; rows = (len(tiles) + cols - 1) // cols
sh = Image.new("RGB", (cols * 464, rows * 178), (255, 255, 255))
for k, t in enumerate(tiles): sh.paste(t, ((k % cols) * 464, (k // cols) * 178))
sh.save(out, quality=88); print(out, len(tiles))
