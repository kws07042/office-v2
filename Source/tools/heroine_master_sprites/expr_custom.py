"""표정 하나를 프롬프트·denoise·마스크 범위를 바꿔 여러 안으로 만든다(서윤 마스터 머리 기준).
사용: python expr_custom.py <base.png> <out_dir> <tag> <denoise> <mask: em|m> "<prompt>" seeds...
  em = 눈+입, m = 입만, e = 눈만, emc = 눈+입+뺨
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG, WHO, EYES, MOUTH, CHEEKS, MOLE, FACE_BOX, keep_mask

base_p, D, TAG, DEN, MK, TEXT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], float(sys.argv[4]), sys.argv[5], sys.argv[6]
SEEDS = [int(x) for x in sys.argv[7:] if x.isdigit()]
boxes = (EYES if "e" in MK else []) + (MOUTH if "m" in MK else []) + (CHEEKS if "c" in MK else [])
base = Image.open(base_p).convert("RGBA")
flat = Image.new("RGBA", base.size, E.GRAY); flat.alpha_composite(base); flat = flat.convert("RGB")
full = Image.new("L", base.size, 0); dd = ImageDraw.Draw(full)
for b in boxes:
    dd.ellipse(b, fill=255)
mb = FACE_BOX  # 크롭은 항상 얼굴 전체 기준
cx, cy = (mb[0] + mb[2]) / 2, (mb[1] + mb[3]) / 2
side = int(max(mb[2] - mb[0], mb[3] - mb[1]) * 1.9)
x0, y0 = int(cx - side / 2), int(cy - side / 2); box = (x0, y0, x0 + side, y0 + side)
cn = E.upload("cus_crop.png", flat.crop(box).resize((1024, 1024), Image.LANCZOS))
mn = E.upload("cus_mask.png", full.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0).convert("RGB"))
feather = full.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(side / 1024 * 5))
moleM = Image.new("L", base.size, 0)
if MOLE:  # 매력점(있는 히로인만) 원본 복원
    ImageDraw.Draw(moleM).ellipse((MOLE[0] - 7, MOLE[1] - 7, MOLE[0] + 7, MOLE[1] + 7), fill=255)
moleM = moleM.filter(ImageFilter.GaussianBlur(2))
D.mkdir(parents=True, exist_ok=True)
for seed in SEEDS:
    op = D / f"{WHO}_office_{sys.argv[sys.argv.index("--pose") + 1] if "--pose" in sys.argv else "pose02"}_{sys.argv[sys.argv.index("--expr") + 1] if "--expr" in sys.argv else "surprise"}_{TAG}_s{seed}.png"
    if op.exists():
        print("건너뜀:", op.name); continue
    gen = E.run(E.workflow(cn, mn, E.BASE + E.SEOYUN + ", " + TEXT, seed, DEN)).resize((side, side), Image.LANCZOS)
    canvas = flat.copy(); canvas.paste(gen, (x0, y0))
    res = Image.composite(canvas, flat, feather)
    km = keep_mask(flat)
    if km is not None:
        res = Image.composite(flat, res, km)
    res = Image.composite(flat, res, moleM).convert("RGBA"); res.putalpha(base.getchannel("A"))
    res.save(op); print("저장:", op.name)
