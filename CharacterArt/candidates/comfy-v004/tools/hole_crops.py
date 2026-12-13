# hole_crops.py <characters> <diag.json> <who> <out.png> [min_area] — neutral의 작은 투명 구멍마다 주변 64px를 3배로(밝은/어두운). 읽기 전용.
import sys, os, json
from PIL import Image, ImageDraw

root, dj, who, out = sys.argv[1:5]
mn = int(sys.argv[5]) if len(sys.argv) > 5 else 20
D = json.load(open(dj, encoding="utf-8"))
tiles = []
for k, r in sorted(D.items()):
    if not (k.startswith(who + "_") and k.endswith("_neutral.png") or (k.startswith(who + "_") and r["base"] == k.rsplit("_", 1)[1][:-4])):
        continue
    im = Image.open(os.path.join(root, who, k)).convert("RGBA")
    for i, h in enumerate(r["holes_list"]):
        if h["area"] < mn: continue
        cx, cy = h["x"] + h["w"] // 2, h["y"] + h["h"] // 2; s = max(32, max(h["w"], h["h"]) // 2 + 14)
        c = im.crop((cx - s, cy - s, cx + s, cy + s))
        pair = []
        for bgc in ((238, 238, 242, 255), (34, 30, 38, 255)):
            bg = Image.new("RGBA", c.size, bgc); bg.alpha_composite(c); pair.append(bg.convert("RGB").resize((192, 192), Image.NEAREST))
        t = Image.new("RGB", (192, 398), "white"); t.paste(pair[0], (0, 0)); t.paste(pair[1], (0, 206))
        ImageDraw.Draw(t).text((3, 3), f"{k.split('_',1)[1][:-12]} #{i} a{h['area']}", fill=(200, 0, 60))
        tiles.append(t)
cols = 12; rows = (len(tiles) + cols - 1) // cols
sh = Image.new("RGB", (cols * 196, max(rows, 1) * 402), "white")
for i, t in enumerate(tiles):
    sh.paste(t, ((i % cols) * 196, (i // cols) * 402))
sh.save(out); print(out, len(tiles))
