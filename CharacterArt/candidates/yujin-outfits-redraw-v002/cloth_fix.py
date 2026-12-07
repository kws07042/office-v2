"""(v002 사본) 옷만 다시 그린다: 타원 대신 마스크 PNG. 원본 hand_fix.py: 손만 다시 그린다(손가락 모양 고치기). 손 주변을 잘라 키운 뒤 lineart + 노이즈 마스크(타원)로 Anima 인페인트.
마스크 밖은 원본 픽셀·윤곽 그대로, 마스크 안 윤곽은 원본 알파 유지(손 위치가 바뀌지 않게). 로컬 ComfyUI만 사용.
사용: python hand_fix.py <in.png> <out.png> <x0,y0,x1,y1 손 타원(2048)> "<손 묘사>" [denoise=0.55] [seed=5] [--line=0.55] [--newalpha]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "C:/Users/rhgks/Documents/Codex/office-v2/Source/tools/heroine_master_sprites")
import anima_face_inpaint as E
from heroine_cfg import CFG

src, out = Path(sys.argv[1]), Path(sys.argv[2])
mpath = sys.argv[3]
desc = sys.argv[4]
den = float(sys.argv[5]) if len(sys.argv) > 5 else 0.55
seed = int(sys.argv[6]) if len(sys.argv) > 6 and not sys.argv[6].startswith("--") else 5
line = float(next((a[7:] for a in sys.argv if a.startswith("--line=")), 0.55))  # 낮추면 손 모양을 더 새로 그림
if out.exists():
    sys.exit("이미 있음: %s" % out)
im = Image.open(src).convert("RGBA")
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(im); flat = flat.convert("RGB")
mask = Image.open(mpath).convert("L"); bb = mask.getbbox()
cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
side = int(max(bb[2] - bb[0], bb[3] - bb[1]) * 1.5) // 16 * 16
x0, y0 = int(cx - side / 2), int(cy - side / 2); box = (x0, y0, x0 + side, y0 + side)
cn = E.upload("hand_crop.png", flat.crop(box).resize((1024, 1024), Image.LANCZOS))
mn = E.upload("hand_mask.png", mask.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0).convert("RGB"))
prompt = ("masterpiece, best quality, safe, close-up of a woman's clothes, " + desc +
          ", clean lineart, matte two-tone cel shading, plain grey background")
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
    "11": {"class_type": "LoadImageMask", "inputs": {"image": mn, "channel": "red"}},
    "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
    "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": line, "start_percent": 0.0, "end_percent": 0.7}},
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
canvas = flat.copy(); canvas.paste(gen, (x0, y0))
res = Image.composite(canvas, flat, mask.filter(ImageFilter.GaussianBlur(3))).convert("RGBA")
A0 = im.getchannel("A")
if "--newalpha" in sys.argv:  # 손 모양(윤곽)도 새로: 마스크 안에서 회색 배경과 다른 픽셀을 몸으로 봄
    import numpy as np, cv2
    g = np.asarray(res.convert("RGB")).astype(np.int16)
    fg = (np.abs(g - 128).max(-1) > 14).astype(np.uint8) * 255
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    mk = np.asarray(mask.filter(ImageFilter.MaxFilter(5))) > 127
    A0 = Image.fromarray(np.where(mk, fg, np.asarray(A0)).astype(np.uint8))
res.putalpha(A0)
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out); print("saved", out.name, "box", box)
