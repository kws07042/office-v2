"""검사 결과 그림(읽기 전용). 인물마다: 위 3포즈 전신(어두운 배경, 문제 표시) / 아래 갇힌 구멍 확대(어두운·밝은 배경 나란히).
사용: python -I qa_sheet.py <char_dir> <qa_dir> <이름> <out.jpg>
"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
C, Q, h, out = sys.argv[1:5]
f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 22); fs = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 16)
poses = ["pose01", "pose02", "pose03"]; TW, TH = 440, 660
crops = []
top = Image.new("RGB", (TW * 3, TH + 30), (255, 255, 255)); d = ImageDraw.Draw(top)
for i, p in enumerate(poses):
    n = f"{h}_office_{p}_neutral"
    m = Image.open(f"{Q}/{n}_mark.png").convert("RGB")
    top.paste(m.crop((100, 0, 924, 1536)).resize((int(824 * TH / 1536), TH), Image.LANCZOS), (i * TW, 30))
    d.text((i * TW + 6, 2), f"포즈{i+1}", fill=(0, 0, 0), font=f)
    r = json.load(open(f"{Q}/{n}.json", encoding="utf-8"))
    src = Image.open(f"{C}/{h}/{n}.png").convert("RGBA")
    for k, hd in enumerate(r["holes"] + [dict(fr, kind="떠다니는조각") for fr in r["fragments"]]):
        cx, cy = hd["x"] + hd["w"] // 2, hd["y"] + hd["h"] // 2; s = max(70, hd["w"], hd["h"]) + 30
        b = (cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2); t = []
        for col in [(45, 45, 45), (235, 235, 235)]:
            bg = Image.new("RGBA", src.size, col + (255,)); bg.alpha_composite(src); t.append(bg.crop(b).convert("RGB").resize((180, 180), Image.NEAREST if s < 90 else Image.LANCZOS))
        tile = Image.new("RGB", (364, 206), (255, 255, 255)); tile.paste(t[0], (0, 26)); tile.paste(t[1], (184, 26))
        ImageDraw.Draw(tile).text((2, 2), f"포즈{i+1} #{k+1} {hd['kind']} {hd['area']}px ({cx},{cy})", fill=(200, 0, 0), font=fs)
        crops.append(tile)
cols = 4; rows = (len(crops) + cols - 1) // cols
sh = Image.new("RGB", (max(TW * 3, cols * 370), TH + 30 + rows * 212 + 10), (255, 255, 255)); sh.paste(top, (0, 0))
for k, t in enumerate(crops): sh.paste(t, ((k % cols) * 370, TH + 40 + (k // cols) * 212))
sh.save(out, quality=90); print(out, len(crops))
