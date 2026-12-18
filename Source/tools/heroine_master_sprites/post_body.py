"""몸 그림 마무리: (1) 부분 다시 그리기(--fix) (2) 옷 결 펴기(선은 유지하는 bilateral, 얼굴·사원증 제외) (3) 사원증 둘레 띠 다시 그리기(붙인 네모 자국 없애기).
사용: python post_body.py <in.png> <out.png> [--card=x0,y0,x1,y1] [--fix="x0,y0,x1,y1|문구"] [--seed=5] [--nosmooth: 부분 다시 그리기만]
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG, FACE_BOX

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(pos[0]), Path(pos[1])
cards = [tuple(int(v) for v in a[7:].split(",")) for a in sys.argv if a.startswith("--card=")]
fixes = [a[6:].split("|", 1) for a in sys.argv if a.startswith("--fix=")]
SEED = int(next((a[7:] for a in sys.argv if a.startswith("--seed=")), 5))
NOSMOOTH = "--nosmooth" in sys.argv
FDEN = float(next((a[9:] for a in sys.argv if a.startswith("--fixden=")), 0.75)); FLINE = float(next((a[10:] for a in sys.argv if a.startswith("--fixline=")), 0.3))
if out.exists():
    sys.exit("이미 있음: %s" % out)


def inpaint(img_rgb, mask_l, text, den, line, seed=5):
    bb = mask_l.getbbox(); cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    side = max(256, int(max(bb[2] - bb[0], bb[3] - bb[1]) * 1.6)) // 16 * 16
    bx, by = int(cx - side / 2), int(cy - side / 2); box = (bx, by, bx + side, by + side)
    cn = E.upload("post_crop.png", img_rgb.crop(box).resize((1024, 1024), Image.LANCZOS))
    mn = E.upload("post_mask.png", mask_l.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 100 else 0).convert("RGB"))
    prompt = "masterpiece, best quality, safe, close-up of an anime illustration, " + CFG["char"] + ", " + text + ", clean lineart, matte flat cel shading"
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
        "11": {"class_type": "LoadImageMask", "inputs": {"image": mn, "channel": "red"}},
        "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
        "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
        "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": line, "start_percent": 0.0, "end_percent": 0.9}},
        "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
        "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
        "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["11", 0]}},
        "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
               "denoise": den, "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
        "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
        "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/expr", "images": ["25", 0]}},
    }
    gen = E.run(wf).resize((side, side), Image.LANCZOS)
    canvas = img_rgb.copy(); canvas.paste(gen, (bx, by))
    return Image.composite(canvas, img_rgb, mask_l.filter(ImageFilter.GaussianBlur(4)))


im = Image.open(src).convert("RGBA"); A = im.getchannel("A")
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(im); flat = flat.convert("RGB")
# (1) 부분 다시 그리기
for box, text in fixes:
    b = [int(v) for v in box.split(",")]
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse(b, fill=255)
    flat = inpaint(flat, m, text, FDEN, FLINE, SEED)
# (2) 옷 결 펴기
rgb = np.asarray(flat).copy()
if NOSMOOTH:
    cards = []
f = rgb.copy()
for _ in range(2):
    f = cv2.bilateralFilter(f, 9, 30, 9)
v = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[..., 2]
keep = (v < 70).astype(np.float32)
ex = Image.new("L", im.size, 0); d = ImageDraw.Draw(ex)
x0, y0, x1, y1 = FACE_BOX; w, h = x1 - x0, y1 - y0
d.ellipse((x0 - w * 0.4, y0 - h * 0.7, x1 + w * 0.4, y1 + h * 0.6), fill=255)
for c in cards:
    d.rectangle(c, fill=255)
keep = np.maximum(keep, np.asarray(ex.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255)
keep = cv2.GaussianBlur(keep, (0, 0), 0.7)[..., None]
if not NOSMOOTH:
    flat = Image.fromarray((f * (1 - keep) + rgb * keep).astype(np.uint8))
# (3) 사원증 둘레 띠
for c in cards:
    m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m)
    dm.rectangle((c[0] - 14, c[1] - 30, c[2] + 14, c[3] + 14), fill=255)
    dm.rectangle((c[0] + 8, c[1] + 22, c[2] - 8, c[3] - 10), fill=0)  # 카드 글자 부분은 그대로
    flat = inpaint(flat, m, "id badge in a clear plastic holder hanging from a lanyard clip on an office blouse", 0.45, 0.85)
res = flat.convert("RGBA"); res.putalpha(A)
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out); print("saved", out.name)
