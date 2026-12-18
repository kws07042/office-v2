"""얼굴을 넣은 자리(얼굴·턱·옆머리)를 통째로 약하게 다시 그려 이음새를 녹인다. 표정은 lineart로 유지.
얼굴 상자(face_box)를 넉넉히 넓힌 타원을 마스크로, 1024로 키워 Anima 인페인트(lineart 0.85, 마스터 IP-Adapter 0.5, denoise 0.4).
--extra 문구(예: one gold hairpin)를 프롬프트에 더할 수 있다. 알파는 입력 그대로.
사용: python face_heal.py <in.png> <out.png> [--den=0.4] [--seed=5] [--extra=...] [--expr=...]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG, FACE_BOX, MOLE, keep_mask

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(pos[0]), Path(pos[1])
opt = lambda k, d: next((a[len(k) + 3:] for a in sys.argv if a.startswith("--" + k + "=")), d)
den, seed, extra, expr = float(opt("den", 0.4)), int(opt("seed", 5)), opt("extra", ""), opt("expr", "")
if out.exists():
    sys.exit("이미 있음: %s" % out)
im = Image.open(src).convert("RGBA")
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(im); flat = flat.convert("RGB")
x0, y0, x1, y1 = FACE_BOX; w, h = x1 - x0, y1 - y0
ell = (x0 - w * 0.38, y0 - h * 0.6, x1 + w * 0.38, y1 + h * 0.55)
mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).ellipse(ell, fill=255)
cx, cy = (ell[0] + ell[2]) / 2, (ell[1] + ell[3]) / 2
side = int(max(ell[2] - ell[0], ell[3] - ell[1]) * 1.25) // 16 * 16
bx, by = int(cx - side / 2), int(cy - side / 2); box = (bx, by, bx + side, by + side)
cn = E.upload("heal_crop.png", flat.crop(box).resize((1024, 1024), Image.LANCZOS))
mn = E.upload("heal_mask.png", mask.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0).convert("RGB"))
prompt = ("masterpiece, best quality, safe, 1girl, solo, close-up face portrait, " + CFG["char"] + (", " + expr if expr else "") + (", " + extra if extra else "") +
          ", clean consistent anime lineart, matte flat two-tone cel shading, soft even lighting, plain grey background")
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "4": {"class_type": "AnimaIPAdapterLoader", "inputs": {"ip_adapter_name": "anima-ria-ip-adapter.safetensors", "auto_download": False}},
    "5": {"class_type": "LoadImage", "inputs": {"image": CFG["ref"]}},
    "6": {"class_type": "AnimaIPAdapterApply", "inputs": {"model": ["1", 0], "ip_adapter": ["4", 0], "ref_image": ["5", 0], "strength": 0.5,
          "ref_image_size": 512, "siglip_layer": -1, "ip_cfg_scale": 4.0, "ip_cfg_separate": False, "gray_null": False, "use_lora": True}},
    "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
    "11": {"class_type": "LoadImageMask", "inputs": {"image": mn, "channel": "red"}},
    "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
    "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["6", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": 0.85, "start_percent": 0.0, "end_percent": 1.0}},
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
canvas = flat.copy(); canvas.paste(gen, (bx, by))
res = Image.composite(canvas, flat, mask.filter(ImageFilter.GaussianBlur(10)))
km = keep_mask(flat)  # 안경테 등 가는 선 보존
if km is not None:
    res = Image.composite(flat, res, km)
if MOLE:  # 매력점은 입력 픽셀 그대로
    mm = Image.new("L", im.size, 0); ImageDraw.Draw(mm).ellipse((MOLE[0] - 8, MOLE[1] - 8, MOLE[0] + 8, MOLE[1] + 8), fill=255)
    res = Image.composite(flat, res, mm.filter(ImageFilter.GaussianBlur(2)))
res = res.convert("RGBA"); res.putalpha(im.getchannel("A"))
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out); print("saved", out.name)
