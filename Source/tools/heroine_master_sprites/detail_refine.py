"""2048x3072 입상을 1024 조각(겹침 256)으로 나눠 원래 크기로 약하게 다시 그려 단추·손가락 같은 작은 디테일을 살린다.
조각마다 lineart(0.8) + 낮은 denoise(기본 0.3). 겹치는 곳은 부드럽게 섞음. 알파는 입력 그대로. 거의 빈 조각은 건너뜀.
--skip 상자(사원증 글자 등)는 입력 픽셀 유지.
사용: python detail_refine.py <in.png> <out.png> "<옷·자세 문구>" [denoise=0.3] [seed=3] [--skip=x0,y0,x1,y1 ...]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out, desc = Path(pos[0]), Path(pos[1]), pos[2]
den = float(pos[3]) if len(pos) > 3 else 0.3
seed = int(pos[4]) if len(pos) > 4 else 3
skips = [tuple(int(v) for v in a[7:].split(",")) for a in sys.argv if a.startswith("--skip=")]
if out.exists():
    sys.exit("이미 있음: %s" % out)
im = Image.open(src).convert("RGBA"); W, H = im.size
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(im); flat = flat.convert("RGB")
A = np.asarray(im.getchannel("A"))
prompt = ("masterpiece, best quality, safe, close-up detail of an anime character illustration, " + CFG["char"] + ", " + desc +
          ", crisp clean lineart, sharp small details, clearly drawn shirt buttons and seams, detailed fingers and fingernails, matte flat cel shading, plain grey background")
T, step = 1024, 768
acc = np.zeros((H, W, 3), np.float32); wsum = np.zeros((H, W, 1), np.float32)
ramp = np.minimum(np.minimum(np.arange(T), np.arange(T)[::-1]) / 128.0, 1.0)
wt = np.minimum.outer(ramp, ramp)[..., None].astype(np.float32) + 1e-3
xs = list(range(0, W - T + 1, step)); ys = list(range(0, H - T + 1, step))
xs = sorted(set(xs + [W - T])); ys = sorted(set(ys + [H - T]))
n = 0
for y in ys:
    for x in xs:
        tile = flat.crop((x, y, x + T, y + T))
        if (A[y:y + T, x:x + T] > 128).mean() < 0.04:
            g = np.asarray(tile).astype(np.float32)
        else:
            cn = E.upload("det_tile.png", tile)
            wf = {
                "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
                "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
                "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
                "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
                "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
                "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
                "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": 0.8, "start_percent": 0.0, "end_percent": 1.0}},
                "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
                "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
                "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
                "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
                       "denoise": den, "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["22", 0]}},
                "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
                "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/expr", "images": ["25", 0]}},
            }
            g = np.asarray(E.run(wf).resize((T, T), Image.LANCZOS)).astype(np.float32); n += 1
        acc[y:y + T, x:x + T] += g * wt; wsum[y:y + T, x:x + T] += wt
rgb = Image.fromarray(np.clip(acc / np.maximum(wsum, 1e-6), 0, 255).astype(np.uint8))
for s in skips:
    pm = Image.new("L", im.size, 0); ImageDraw.Draw(pm).rectangle(s, fill=255)
    rgb = Image.composite(flat, rgb, pm.filter(ImageFilter.GaussianBlur(1.5)))
res = rgb.convert("RGBA"); res.putalpha(im.getchannel("A"))
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out); print("saved", out.name, "tiles", n)
