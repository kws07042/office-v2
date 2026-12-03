"""입상의 한 부분(타원)만 다시 그린다(hand_fix.py와 같은 방식, 손 전용 문구 없이 묘사를 그대로 씀). 로컬 ComfyUI만 사용.
마스크 밖은 원본 픽셀 그대로. 마스크 안 윤곽은 회색 배경과 다른 픽셀을 몸으로 본다(구멍 메움).
사용: python region_fix.py <in.png> <out.png> <x0,y0,x1,y1 타원> "<묘사>" [denoise=0.6] [seed=5] [--line=0.6]
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, r"C:\Users\rhgks\Documents\Codex\office-v2\Source\tools\heroine_master_sprites")
import anima_face_inpaint as E

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(pos[0]), Path(pos[1])
ell = [int(v) for v in pos[2].split(",")]
desc = pos[3]
den = float(pos[4]) if len(pos) > 4 else 0.6
seed = int(pos[5]) if len(pos) > 5 else 5
line = float(next((a[7:] for a in sys.argv if a.startswith("--line=")), 0.6))
if out.exists():
    sys.exit("이미 있음: %s" % out)
im = Image.open(src).convert("RGBA")
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(im); flat = flat.convert("RGB")
mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).ellipse(ell, fill=255)
cx, cy = (ell[0] + ell[2]) / 2, (ell[1] + ell[3]) / 2
side = int(max(ell[2] - ell[0], ell[3] - ell[1]) * 1.5) // 16 * 16
x0, y0 = int(cx - side / 2), int(cy - side / 2); box = (x0, y0, x0 + side, y0 + side)
cn = E.upload("region_crop.png", flat.crop(box).resize((1024, 1024), Image.LANCZOS))
mn = E.upload("region_mask.png", mask.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0).convert("RGB"))
prompt = ("masterpiece, best quality, safe, close-up, " + desc +
          ", clean lineart, matte flat two-tone cel shading, soft even lighting, plain flat grey background")
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
    "11": {"class_type": "LoadImageMask", "inputs": {"image": mn, "channel": "red"}},
    "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
    "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": line, "start_percent": 0.0, "end_percent": 0.8}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["11", 0]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
           "denoise": den, "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
    "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
    "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/region", "images": ["25", 0]}},
}
gen = E.run(wf).resize((side, side), Image.LANCZOS)
canvas = flat.copy(); canvas.paste(gen, (x0, y0))
res = Image.composite(canvas, flat, mask.filter(ImageFilter.GaussianBlur(6))).convert("RGBA")
g = np.asarray(res.convert("RGB")).astype(np.int16)
fg = (np.abs(g - 128).max(-1) > 14).astype(np.uint8) * 255
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
mk = np.asarray(mask.filter(ImageFilter.MinFilter(9))) > 127
A = np.where(mk, fg, np.asarray(im.getchannel("A"))).astype(np.uint8)
res.putalpha(Image.fromarray(A))
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out); print("saved", out.name, "box", box)
