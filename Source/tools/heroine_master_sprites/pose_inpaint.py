"""재료 그림 없이 새 팔 자세를 그린다(마스터 몸 위 인페인트).
마스크 안을 Anima(LLLite inpainting + 노이즈 마스크 + 마스터 IP-Adapter)로 새로 그리고,
새 윤곽은 ToonOut(애니 누끼)으로 만든다. 마스크 밖은 마스터 픽셀·윤곽 그대로. out에만 쓴다(덮어쓰지 않음).
사용: python pose_inpaint.py <base.png> <out_dir> <tag> <denoise> "<rects_1024>" "<pose 문구>" seeds...
  rects_1024: "x0,y0,x1,y1,r|e|x;..." (1024x1536 미리보기 좌표, x는 마스크에서 빼기)
"""
import io, json, sys, time, urllib.parse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG, WHO

base_p, OUT, TAG, DEN, RECTS, POSE_TXT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], float(sys.argv[4]), sys.argv[5], sys.argv[6]
SEEDS = [int(x) for x in sys.argv[7:] if x.isdigit()]
OUT.mkdir(parents=True, exist_ok=True)
B = Image.open(base_p).convert("RGBA")
k = B.width / 1024.0
mask = Image.new("L", B.size, 0); d = ImageDraw.Draw(mask)
items = [r.split(",") for r in RECTS.split(";")]
for a0, b0, a1, b1, kd in sorted(items, key=lambda t: t[4] == "x"):  # x = 빼는 사각형(사원증 등 그대로 둘 곳)
    box = [float(a0) * k, float(b0) * k, float(a1) * k, float(b1) * k]
    if kd == "x":
        d.rectangle(box, fill=0)
    else:
        (d.rectangle if kd == "r" else d.ellipse)(box, fill=255)
flat = Image.new("RGBA", B.size, E.GRAY); flat.alpha_composite(B); flat = flat.convert("RGB")
bx = mask.getbbox(); pad = int(48 * k)
x0, y0 = max(0, bx[0] - pad), max(0, bx[1] - pad)
x1, y1 = min(B.width, bx[2] + pad), min(B.height, bx[3] + pad)
x1 = x0 + (x1 - x0) // 16 * 16; y1 = y0 + (y1 - y0) // 16 * 16
crop = flat.crop((x0, y0, x1, y1)); cw, ch = crop.size
sc = min(4.0, (1.0e6 / (cw * ch)) ** 0.5); tw, th = int(cw * sc) // 16 * 16, int(ch * sc) // 16 * 16  # 작은 영역은 키워서 그린다
cn = E.upload("pin_crop.png", crop.resize((tw, th), Image.LANCZOS))
mn = E.upload("pin_mask.png", mask.filter(ImageFilter.MaxFilter(9)).crop((x0, y0, x1, y1)).resize((tw, th), Image.LANCZOS).point(lambda v: 255 if v > 64 else 0).convert("RGB"))
PROMPT = (E.BASE.replace("close-up face portrait, beautiful detailed face, detailed eyes, ", "upper body, ") + E.SEOYUN + ", " + CFG["outfit"] +
          ", " + POSE_TXT + ", detailed hands with five fingers, correct anatomy")


def wf(seed):
    w = E.workflow(cn, mn, PROMPT, seed, DEN)        # 1~26: 인페인트(LLLite inpainting) + 디코드 + 저장
    w["30"] = {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": "toonout_anime.safetensors"}}
    w["31"] = {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["30", 0], "image": ["25", 0]}}
    w["32"] = {"class_type": "MaskToImage", "inputs": {"mask": ["31", 0]}}
    w["33"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/pin_mask", "images": ["32", 0]}}
    return w


def fetch(img):
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"]})
    return Image.open(io.BytesIO(E.http("/view?" + q)))


hard = mask.filter(ImageFilter.MaxFilter(9))
soft = hard.filter(ImageFilter.GaussianBlur(6 * k))
for seed in SEEDS:
    op = OUT / f"{WHO}_office_{TAG}_neutral_s{seed}.png"
    if op.exists():
        print("건너뜀:", op.name); continue
    pid = json.loads(E.http("/prompt", json.dumps({"prompt": wf(seed)}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(E.http("/history/" + pid))
        if pid in h:
            break
        time.sleep(1)
    outs = h[pid]["outputs"]
    gen = fetch(outs["26"]["images"][0]).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)
    fg = fetch(outs["33"]["images"][0]).convert("L").resize((x1 - x0, y1 - y0), Image.LANCZOS)
    canvas = flat.copy(); canvas.paste(gen, (x0, y0))
    rgb = Image.composite(canvas, flat, soft)
    alpha_new = Image.new("L", B.size, 0); alpha_new.paste(fg, (x0, y0))
    A = np.where(np.asarray(hard) > 127, np.asarray(alpha_new), np.asarray(B.getchannel("A"))).astype(np.uint8)
    res = rgb.convert("RGBA"); res.putalpha(Image.fromarray(A))
    res.save(op); print("저장:", op.name, "crop", (x0, y0, x1, y1), "gen", (tw, th))
