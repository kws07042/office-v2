# compare_sheets.py <who> — 전후 비교 시트(읽기 전용). 결과: comfy-v004/review/<who>/
#   face_<pose>.jpg : 위 줄 원본, 아래 줄 수정본. 얼굴 상자 2.5배, 밝은 배경
#   game_<pose>.jpg : 수정본 표정 전부를 게임 크기(0.91배)로 나란히(몸이 튀지 않는지), 중간 회색 배경
import sys, os, glob, json
from PIL import Image, ImageDraw

ROOT = "C:/Users/rhgks/Documents/Codex/office-v2-comfy"
SRC = f"{ROOT}/Source/game/images/characters"
CAND = f"{ROOT}/CharacterArt/candidates/comfy-v004"
who = sys.argv[1]
OUT = f"{CAND}/review/{who}"; os.makedirs(OUT, exist_ok=True)
D = json.load(open(f"{CAND}/diag_auto_before.json", encoding="utf-8"))


def on(im, col):
    bg = Image.new("RGBA", im.size, col); bg.alpha_composite(im.convert("RGBA")); return bg.convert("RGB")


poses = sorted({os.path.basename(f)[len(who) + 1:].rsplit("_", 1)[0] for f in glob.glob(f"{SRC}/{who}/{who}_*.png")})
for p in poses:
    g = f"{who}_{p}"
    fs = sorted(glob.glob(f"{SRC}/{who}/{g}_*.png"))
    ex = [os.path.basename(f)[len(g) + 1:-4] for f in fs]
    if "neutral" in ex: ex.remove("neutral"); ex.insert(0, "neutral")
    x0, y0, x1, y1 = D[f"{g}_{ex[0]}.png"]["face_box"]
    x0, y0, x1, y1 = x0 - 30, y0 - 25, x1 + 30, y1 + 40
    k = 2.5; tw, th = int((x1 - x0) * k), int((y1 - y0) * k)
    sheet = Image.new("RGB", (tw * len(ex), th * 2 + 4), "white"); d = ImageDraw.Draw(sheet)
    for i, e in enumerate(ex):
        for r, base in enumerate((SRC, f"{CAND}/characters")):
            im = Image.open(f"{base}/{who}/{g}_{e}.png").crop((x0, y0, x1, y1))
            t = on(im, (238, 238, 242, 255)).resize((tw, th), Image.LANCZOS)
            sheet.paste(t, (i * tw, r * (th + 4)))
            d.text((i * tw + 4, r * (th + 4) + 3), ("before " if r == 0 else "after ") + e, fill=(200, 0, 0))
    sheet.save(f"{OUT}/face_{p}.jpg", quality=90)
    # 게임 크기 나란히
    ims = [Image.open(f"{CAND}/characters/{who}/{g}_{e}.png") for e in ex]
    w, h = int(1024 * 0.91), int(1536 * 0.91)
    gs = Image.new("RGB", (w * len(ex) // 2, h // 2 + 20), (128, 128, 134)); d = ImageDraw.Draw(gs)
    for i, (e, im) in enumerate(zip(ex, ims)):
        t = on(im, (128, 128, 134, 255)).resize((w, h), Image.LANCZOS).resize((w // 2, h // 2), Image.LANCZOS)
        gs.paste(t, (i * (w // 2), 20)); d.text((i * (w // 2) + 4, 4), e, fill=(255, 255, 255))
    gs.save(f"{OUT}/game_{p}.jpg", quality=88)
print("review ->", OUT, len(poses), "poses")
