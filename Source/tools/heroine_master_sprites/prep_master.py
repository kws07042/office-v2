"""회색 배경 마스터 시안(1024x1536 등)을 정식 마스터(2048x3072 투명, 머리끝 96·발끝 2976, 가운데)로 만든다.
RealESRGAN anime x4 -> 2048 축소 -> ToonOut 누끼(로컬 ComfyUI) -> 가장 큰 덩어리만 남김(반짝이·바닥 그림자 조각 제거) -> 규격 맞춤.
사용: python prep_master.py <in.png> <out.png>
"""
import io, json, sys, time, urllib.parse
from pathlib import Path
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E

src, out = Path(sys.argv[1]), Path(sys.argv[2])
if out.exists():
    sys.exit("이미 있음: %s" % out)
im = Image.open(src).convert("RGB")
name = E.upload("prep_in.png", im)
wf = {
    "1": {"class_type": "LoadImage", "inputs": {"image": name}},
    "2": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x4plus_anime_6B.pth"}},
    "3": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["2", 0], "image": ["1", 0]}},
    "4": {"class_type": "ImageScale", "inputs": {"image": ["3", 0], "upscale_method": "lanczos", "width": 2048, "height": 3072, "crop": "disabled"}},
    "5": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": "toonout_anime.safetensors"}},
    "6": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["5", 0], "image": ["4", 0]}},
    "7": {"class_type": "MaskToImage", "inputs": {"mask": ["6", 0]}},
    "8": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/prep_rgb", "images": ["4", 0]}},
    "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/prep_mask", "images": ["7", 0]}},
}
pid = json.loads(E.http("/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
while True:
    h = json.loads(E.http("/history/" + pid))
    if pid in h:
        break
    time.sleep(1)


def fetch(img):
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"]})
    return Image.open(io.BytesIO(E.http("/view?" + q)))


rgb = np.asarray(fetch(h[pid]["outputs"]["8"]["images"][0]).convert("RGB"))
a = np.asarray(fetch(h[pid]["outputs"]["9"]["images"][0]).convert("L")).astype(np.uint8)
# 가장 큰 덩어리만(반짝이·그림자 조각 제거)
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 40).astype(np.uint8), connectivity=8)
keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
a = np.where(cv2.dilate((lab == keep).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, a, 0).astype(np.uint8)
ys, xs = np.nonzero(a > 16)
x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
s = 2880.0 / (y1 - y0)
pad = 8
crop_rgb = Image.fromarray(rgb).crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
crop_a = Image.fromarray(a).crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
nw, nh = round(crop_rgb.width * s), round(crop_rgb.height * s)
crop_rgb = crop_rgb.resize((nw, nh), Image.LANCZOS); crop_a = crop_a.resize((nw, nh), Image.LANCZOS)
canvas = Image.new("RGBA", (2048, 3072), (0, 0, 0, 0))
piece = crop_rgb.convert("RGBA"); piece.putalpha(crop_a)
cx = (x0 + x1) / 2 - (x0 - pad)
canvas.alpha_composite(piece, (round(1024 - cx * s), round(96 - pad * s)))
out.parent.mkdir(parents=True, exist_ok=True)
canvas.save(out)
A = np.asarray(canvas.getchannel("A")); ys, xs = np.nonzero(A > 16)
print("saved", out.name, "bbox", xs.min(), ys.min(), xs.max(), ys.max(), "removed parts", n - 2)
