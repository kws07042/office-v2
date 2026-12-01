"""마스터 머리를 쓴 입상(base)에서 표정 7종을 한 번에 만든다. 눈(꼬리까지)·입(·뺨) 마스크, denoise 0.85, 매력점 원본 복원.
마스크·매력점 좌표는 서윤 마스터 2048x3072 머리 위치 기준(머리가 마스터 픽셀인 입상에만 쓴다).
사용: python expr_set.py <base.png> <out_dir> <pose_tag> [seeds...]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG, WHO, EYES, MOUTH, CHEEKS, MOLE, FACE_BOX, keep_mask

base_p, D, POSE = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
SEEDS = [int(x) for x in sys.argv[4:] if x.isdigit()] or [303, 404, 505]
DEN = 0.85
EXPR = {
    "smile": ("gentle warm closed-mouth smile, soft smiling eyes narrowed into gentle crescents, relaxed eyebrows", EYES + MOUTH),
    "laugh": ("laughing happily, open mouth smile showing teeth slightly, both eyes closed in happy upward arcs, symmetrical closed eyes, raised cheeks", EYES + MOUTH),
    "surprise": ("surprised expression, wide open round eyes, eyebrows raised, small open round mouth", EYES + MOUTH),
    "serious": ("serious focused expression, sharp narrowed eyes, eyebrows furrowed and angled down, mouth closed in a straight line", EYES + MOUTH),
    "blush": ("embarrassed shy expression, deep red blush across both cheeks, bashful small closed-mouth smile, eyes glancing slightly away, eyebrows slightly raised", EYES + MOUTH + CHEEKS),
    "pout": ("pouting with puffed out cheeks, small wavy frowning mouth, annoyed sulky expression, eyebrows angled down, glaring slightly to the side", EYES + MOUTH),
    "sad": ("hurt sad expression on the verge of tears, glossy moist eyes, eyebrows raised at the inner ends, small trembling frown, looking slightly down", EYES + MOUTH),
}
only = [a[7:] for a in sys.argv if a.startswith("--only=")]
base = Image.open(base_p).convert("RGBA")
flat = Image.new("RGBA", base.size, E.GRAY); flat.alpha_composite(base); flat = flat.convert("RGB")
moleM = Image.new("L", base.size, 0)
if MOLE:  # 매력점(있는 히로인만) 원본 복원
    ImageDraw.Draw(moleM).ellipse((MOLE[0] - 7, MOLE[1] - 7, MOLE[0] + 7, MOLE[1] + 7), fill=255)
moleM = moleM.filter(ImageFilter.GaussianBlur(2))
D.mkdir(parents=True, exist_ok=True)
for name, (text, boxes) in EXPR.items():
    if only and name not in only[0].split(","):
        continue
    full = Image.new("L", base.size, 0); dd = ImageDraw.Draw(full)
    for b in boxes:
        dd.ellipse(b, fill=255)
    mb = full.getbbox(); cx, cy = (mb[0] + mb[2]) / 2, (mb[1] + mb[3]) / 2
    side = int(max(mb[2] - mb[0], mb[3] - mb[1]) * 1.9)
    x0, y0 = int(cx - side / 2), int(cy - side / 2); box = (x0, y0, x0 + side, y0 + side)
    cn = E.upload("set_crop.png", flat.crop(box).resize((1024, 1024), Image.LANCZOS))
    mn = E.upload("set_mask.png", full.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0).convert("RGB"))
    feather = full.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(side / 1024 * 5))
    for seed in SEEDS:
        op = D / f"{WHO}_office_{POSE}_{name}_s{seed}.png"
        if op.exists():
            print("건너뜀:", op.name); continue
        gen = E.run(E.workflow(cn, mn, E.BASE + E.SEOYUN + ", " + text, seed, DEN)).resize((side, side), Image.LANCZOS)
        canvas = flat.copy(); canvas.paste(gen, (x0, y0))
        res = Image.composite(canvas, flat, feather)
        km = keep_mask(flat)
        if km is not None:
            res = Image.composite(flat, res, km)
        res = Image.composite(flat, res, moleM).convert("RGBA"); res.putalpha(base.getchannel("A"))
        res.save(op); print("저장:", op.name)
