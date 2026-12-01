"""포즈 입상 전체를 마스터와 같은 방법(무광 Anima 다시 그리기)으로 한 번 더 그려 그림체를 맞춘다.
마스터 만든 방법과 같음: 1024x1536 회색 배경, lineart 0.65(끝 0.85), denoise, 무광 문구.
그 뒤 RealESRGAN anime x4 -> 2048x3072(틀 그대로, 위치 안 바뀜) -> ToonOut 누끼 -> 가장 큰 덩어리.
사원증 등 --protect=x0,y0,x1,y1(2048 좌표)은 원본 픽셀 유지. 로컬 ComfyUI만 사용.
사용: python restyle_body.py <in_2048.png> <out.png> [denoise] [seed] [--extra=...] [--outfit=...] [--protect=...] [--keep-head=Y]
머리(기본: face_box 아래 70px까지)는 원본(마스터) 픽셀 유지.
"""
import io, json, sys, time, urllib.parse
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG

args = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(args[0]), Path(args[1])
den = float(args[2]) if len(args) > 2 else 0.72
seed = int(args[3]) if len(args) > 3 else 7
extra = next((a[8:] for a in sys.argv if a.startswith("--extra=")), "")
outfit = next((a[9:] for a in sys.argv if a.startswith("--outfit=")), CFG["outfit"])
head_y = next((int(a[12:]) for a in sys.argv if a.startswith("--keep-head=")), CFG["face_box"][3] + 70)
line = next((float(a[7:]) for a in sys.argv if a.startswith("--line=")), 0.65)
protect = [tuple(int(v) for v in a[10:].split(",")) for a in sys.argv if a.startswith("--protect=")]
if out.exists():
    sys.exit("이미 있음: %s" % out)
MATTE = ("matte flat colors, two-tone hard-edged cel shading, no glossy highlights, no shine, no specular reflections, "
         "matte skin, matte hair with few simple highlights, clean even-weight outlines, opaque fabric, traditional anime key visual style")
prompt = ("masterpiece, best quality, safe, 1girl, solo, adult woman, full body standing character sprite, plain flat grey background, "
          + CFG["char"] + ", " + outfit + (", " + extra if extra else "") + ", " + MATTE)
im = Image.open(src).convert("RGBA")
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(im); flat = flat.convert("RGB")
name = E.upload("restyle_in.png", flat.resize((1024, 1536), Image.LANCZOS))
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "LoadImage", "inputs": {"image": name}},
    "11": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
    "12": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "13": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["12", 0], "image": ["11", 0], "strength": line, "start_percent": 0.0, "end_percent": 0.85}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": den,
           "model": ["13", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["22", 0]}},
    "25": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["24", 0], "vae": ["3", 0], "tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 8}},
    "30": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x4plus_anime_6B.pth"}},
    "31": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["30", 0], "image": ["25", 0]}},
    "32": {"class_type": "ImageScale", "inputs": {"image": ["31", 0], "upscale_method": "lanczos", "width": 2048, "height": 3072, "crop": "disabled"}},
    "33": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": "toonout_anime.safetensors"}},
    "34": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["33", 0], "image": ["32", 0]}},
    "35": {"class_type": "MaskToImage", "inputs": {"mask": ["34", 0]}},
    "40": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/restyle_rgb", "images": ["32", 0]}},
    "41": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/restyle_mask", "images": ["35", 0]}},
}
pid = json.loads(E.http("/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
while True:
    h = json.loads(E.http("/history/" + pid))
    if pid in h:
        break
    time.sleep(1)
if h[pid].get("status", {}).get("status_str") == "error":
    sys.exit("ComfyUI 오류: %s" % json.dumps(h[pid]["status"])[:1500])


def fetch(img):
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"]})
    return Image.open(io.BytesIO(E.http("/view?" + q)))


rgb = fetch(h[pid]["outputs"]["40"]["images"][0]).convert("RGB")
a = np.asarray(fetch(h[pid]["outputs"]["41"]["images"][0]).convert("L")).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 40).astype(np.uint8), connectivity=8)
keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
a = np.where(cv2.dilate((lab == keep).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, a, 0).astype(np.uint8)
alpha = Image.fromarray(a)
for pb in protect:  # 사원증 등: 원본 픽셀·윤곽 유지
    pm = Image.new("L", im.size, 0); ImageDraw.Draw(pm).rectangle(pb, fill=255); pm = pm.filter(ImageFilter.GaussianBlur(2))
    rgb = Image.composite(flat, rgb, pm)
    alpha = Image.composite(im.getchannel("A"), alpha, pm)
# 머리(턱 아래 head_y까지)는 이미 마스터 픽셀이므로 원본 그대로, 경계는 부드럽게
hm = Image.new("L", im.size, 0); ImageDraw.Draw(hm).rectangle((0, 0, im.width, head_y), fill=255)
for a in sys.argv:  # 목선 등 타원(2048 좌표)도 원본 유지
    if a.startswith("--keep-ellipse="):
        ImageDraw.Draw(hm).ellipse(tuple(int(v) for v in a[15:].split(",")), fill=255)
hm = hm.filter(ImageFilter.GaussianBlur(24))
rgb = Image.composite(flat, rgb, hm)
# 윤곽(알파)은 섞지 않는다: 섞으면 머리카락 경계에 반투명 잔상이 생긴다
alpha = Image.composite(im.getchannel("A"), alpha, hm.point(lambda v: 255 if v > 127 else 0))
res = rgb.convert("RGBA"); res.putalpha(alpha)
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out)
print("saved", out.name, "denoise", den, "seed", seed, "removed parts", n - 2)
