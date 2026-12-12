# crops.py out.png scale "path:x0,y0,x1,y1" ...  — 밝은(위)/어두운(아래) 배경 두 줄로 확대 크롭. 읽기 전용.
import sys
from PIL import Image, ImageDraw
out, k = sys.argv[1], float(sys.argv[2]); tiles = []
for a in sys.argv[3:]:
    p, b = a.rsplit(":", 1); box = tuple(map(int, b.split(",")))
    im = Image.open(p).convert("RGBA").crop(box)
    pair = []
    for bgc in ((238, 238, 242, 255), (34, 30, 38, 255)):
        bg = Image.new("RGBA", im.size, bgc); bg.alpha_composite(im)
        pair.append(bg.convert("RGB").resize((int(im.width * k), int(im.height * k)), Image.NEAREST if k >= 3 else Image.LANCZOS))
    lab = p.replace("\\", "/").split("/")[-1].replace(".png", "")
    ImageDraw.Draw(pair[0]).text((4, 4), lab, fill=(180, 0, 40))
    tiles.append(pair)
W = sum(t[0].width for t in tiles) + 8 * (len(tiles) - 1); H = max(t[0].height for t in tiles)
sh = Image.new("RGB", (W, H * 2 + 8), "white"); x = 0
for a, b in tiles:
    sh.paste(a, (x, 0)); sh.paste(b, (x, H + 8)); x += a.width + 8
sh.save(out); print(sh.size)
