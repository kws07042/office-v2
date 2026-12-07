"""(v002 사본: 손 문구만 바꿈 — 긴 손가락 대신 몸에 맞는 작은 손) 포즈 입상을 조각 붙이기 없이 한 장으로 새로 그린다.
지금 입상(자세·옷 배치 안내)을 연한 초록 배경에 놓고 1024x1536로 줄여, lineart(약하게) + 마스터 IP-Adapter(얼굴·색 기준)로
높은 denoise로 통째로 다시 그린다 -> RealESRGAN anime x4 -> 2048x3072(틀 그대로) -> ToonOut 누끼.
초록 배경이라 회색 머리가 배경으로 잘리지 않고, 안내 실루엣 안에서 배경색이 아닌 픽셀은 윤곽에 다시 넣는다.
--protect 상자(사원증 글자)만 안내 그림 픽셀을 그대로 둔다.
사용: python regen_pose.py <guide_2048.png> <out.png> "<자세 문구>" [denoise=0.75] [seed=7] [--line=0.5] [--ipa=0.55] [--res=1024] [--protect=...]
"""
import io, json, sys, time, urllib.parse
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "C:/Users/rhgks/Documents/Codex/office-v2/Source/tools/heroine_master_sprites")
import anima_face_inpaint as E
from heroine_cfg import CFG

args = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out, pose_txt = Path(args[0]), Path(args[1]), args[2]
den = float(args[3]) if len(args) > 3 else 0.75
seed = int(args[4]) if len(args) > 4 else 7
opt = lambda k, d: next((a[len(k) + 3:] for a in sys.argv if a.startswith("--" + k + "=")), d)
line, ipa = float(opt("line", 0.5)), float(opt("ipa", 0.55))
RW = int(opt("res", 1024)) // 16 * 16; RH = RW * 3 // 2 // 16 * 16  # 생성 크기(가로). 클수록 단추 같은 작은 디테일이 산다
protect = [tuple(int(v) for v in a[10:].split(",")) for a in sys.argv if a.startswith("--protect=")]
if out.exists():
    sys.exit("이미 있음: %s" % out)
BG = (150, 190, 160)
STYLE = ("matte flat colors, soft even lighting, light simple two-tone cel shading with few shadows, no heavy dark shadows, no glossy highlights, "
         "clean even-weight outlines, opaque fabric, small natural hands in proportion to her body, fingers relaxed and gently curled together, normal finger length, neat simple hands, traditional anime key visual style")
prompt = ("masterpiece, best quality, safe, 1girl, solo, adult woman, full body standing character sprite, plain flat pale green background, "
          + CFG["char"] + ", " + opt("outfit", CFG["outfit"]) + ", " + pose_txt + ", " + STYLE)
im = Image.open(src).convert("RGBA")
flat = Image.new("RGBA", im.size, BG + (255,)); flat.alpha_composite(im); flat = flat.convert("RGB")
name = E.upload("regen_in.png", flat.resize((RW, RH), Image.LANCZOS))
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "4": {"class_type": "AnimaIPAdapterLoader", "inputs": {"ip_adapter_name": "anima-ria-ip-adapter.safetensors", "auto_download": False}},
    "5": {"class_type": "LoadImage", "inputs": {"image": CFG["ref"]}},
    "6": {"class_type": "AnimaIPAdapterApply", "inputs": {"model": ["1", 0], "ip_adapter": ["4", 0], "ref_image": ["5", 0], "strength": ipa,
          "ref_image_size": 512, "siglip_layer": -1, "ip_cfg_scale": 4.0, "ip_cfg_separate": False, "gray_null": False, "use_lora": True}},
    "10": {"class_type": "LoadImage", "inputs": {"image": name}},
    "11": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": RW}},
    "12": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "13": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["6", 0], "model_patch": ["12", 0], "image": ["11", 0], "strength": line, "start_percent": 0.0, "end_percent": 0.8}},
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
    "40": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/regen_rgb", "images": ["32", 0]}},
    "41": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/regen_mask", "images": ["35", 0]}},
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
# 안내 실루엣 안에서 배경색(연초록)이 아닌 픽셀은 몸으로 본다(누끼가 놓친 머리끝 등)
px = np.asarray(rgb).astype(np.int16)
notbg = (np.abs(px - np.array(BG)).max(-1) > 28)
gi = cv2.erode(np.asarray(im.getchannel("A")), np.ones((7, 7), np.uint8))
a = np.maximum(a, np.where(notbg, gi, 0)).astype(np.uint8)
a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
alpha = Image.fromarray(a)
for pb in protect:
    pm = Image.new("L", im.size, 0); ImageDraw.Draw(pm).rectangle(pb, fill=255); pm = pm.filter(ImageFilter.GaussianBlur(1.5))
    rgb = Image.composite(flat, rgb, pm); alpha = Image.composite(im.getchannel("A"), alpha, pm)
# 가장자리의 연초록 기운 빼기: 반투명 가장자리 픽셀에서 배경색을 덜어냄
arr = np.asarray(rgb).astype(np.float32); al = np.asarray(alpha).astype(np.float32)[..., None] / 255
edge = (al > 0.02) & (al < 0.98)
fg = np.clip((arr - np.array(BG) * (1 - al)) / np.maximum(al, 0.02), 0, 255)
arr = np.where(edge, fg, arr)
# 윤곽 근처 띠(안쪽 8px)의 초록 물 빼기: G가 R·B 평균보다 크면 평균으로 낮춤
band = (cv2.dilate((al[..., 0] < 0.5).astype(np.uint8), np.ones((17, 17), np.uint8)) > 0) & (al[..., 0] > 0)
rb = (arr[..., 0] + arr[..., 2]) / 2
g2 = np.where(band & (arr[..., 1] > rb), rb + (arr[..., 1] - rb) * 0.3, arr[..., 1])
arr[..., 1] = g2
res = Image.fromarray(arr.astype(np.uint8)).convert("RGBA"); res.putalpha(alpha)
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out); print("saved", out.name, "denoise", den, "seed", seed, "line", line, "ipa", ipa)
