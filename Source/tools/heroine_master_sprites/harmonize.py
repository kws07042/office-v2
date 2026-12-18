"""완성된 입상 한 장을 통째로 약하게 다시 그려 붙인 경계·잔상을 하나의 그림으로 녹인다(마지막 단계).
1024x1536 회색 배경, lineart(기본 0.9, 끝까지), 낮은 denoise, 무광·부드러운 빛 문구 -> RealESRGAN anime x4 -> 2048x3072.
알파는 입력 그대로 쓴다(누끼를 다시 하지 않음 -> 회색 머리 잘림·회색 얼룩 없음). --protect 상자는 입력 픽셀 유지(사원증 글자).
사용: python harmonize.py <in_2048.png> <out.png> [denoise=0.35] [seed=7] [--line=0.9] [--extra=...] [--protect=x0,y0,x1,y1 ...]
"""
import io, json, sys, time, urllib.parse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG

args = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(args[0]), Path(args[1])
den = float(args[2]) if len(args) > 2 else 0.35
seed = int(args[3]) if len(args) > 3 else 7
line = next((float(a[7:]) for a in sys.argv if a.startswith("--line=")), 0.9)
extra = next((a[8:] for a in sys.argv if a.startswith("--extra=")), "")
protect = [tuple(int(v) for v in a[10:].split(",")) for a in sys.argv if a.startswith("--protect=")]
if out.exists():
    sys.exit("이미 있음: %s" % out)
STYLE = ("matte flat colors, soft even lighting, light simple cel shading with few shadows, no heavy dark shadows, no glossy highlights, "
         "clean even-weight outlines, opaque fabric, detailed hands with five fingers, traditional anime key visual style")
prompt = ("masterpiece, best quality, safe, 1girl, solo, adult woman, full body standing character sprite, plain flat grey background, "
          + CFG["char"] + (", " + extra if extra else "") + ", " + STYLE)
im = Image.open(src).convert("RGBA")
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(im); flat = flat.convert("RGB")
name = E.upload("harm_in.png", flat.resize((1024, 1536), Image.LANCZOS))
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "LoadImage", "inputs": {"image": name}},
    "11": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
    "12": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "13": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["12", 0], "image": ["11", 0], "strength": line, "start_percent": 0.0, "end_percent": 1.0}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": den,
           "model": ["13", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["22", 0]}},
    "25": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["24", 0], "vae": ["3", 0], "tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 8}},
    "30": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x4plus_anime_6B.pth"}},
    "31": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["30", 0], "image": ["25", 0]}},
    "32": {"class_type": "ImageScale", "inputs": {"image": ["31", 0], "upscale_method": "lanczos", "width": 2048, "height": 3072, "crop": "disabled"}},
    "40": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/harm", "images": ["32", 0]}},
}
pid = json.loads(E.http("/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
while True:
    h = json.loads(E.http("/history/" + pid))
    if pid in h:
        break
    time.sleep(1)
if h[pid].get("status", {}).get("status_str") == "error":
    sys.exit("ComfyUI 오류: %s" % json.dumps(h[pid]["status"])[:1500])
img = h[pid]["outputs"]["40"]["images"][0]
q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"]})
rgb = Image.open(io.BytesIO(E.http("/view?" + q))).convert("RGB")
for pb in protect:
    pm = Image.new("L", im.size, 0); ImageDraw.Draw(pm).rectangle(pb, fill=255)
    rgb = Image.composite(flat, rgb, pm.filter(ImageFilter.GaussianBlur(1.5)))
res = rgb.convert("RGBA"); res.putalpha(im.getchannel("A"))
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out); print("saved", out.name, "denoise", den, "seed", seed)
