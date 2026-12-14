"""손가락 모양 다시 그리기(실루엣까지 바뀜, 2026-12-14).
붙어 보이는 손가락처럼 윤곽 자체를 고쳐야 할 때 쓴다. local_redraw.py는 실루엣을 유지하므로 이 경우에 못 쓴다.
방법: 손 주변 정사각형을 초록 배경 위에 올려 768로 키움 → 마스크 상자 안(배경 포함)만 같은 모델로 다시 그림
      → 원래 크기로 줄이고 초록과의 거리로 투명도를 새로 계산, 초록 번짐 제거 → 상자 경계는 부드럽게 원본과 섞는다.
사용: python -I -X utf8 hand_redraw.py <in.png> <out.png> --crop=x0,y0,x1,y1 --mask=x0,y0,x1,y1 "<태그>" [--den=0.7] [--seed=1]
"""
import io, json, sys, time, uuid, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image

SERVER = "127.0.0.1:8188"
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
src, dst, tags = pos
den = float(opt.get("den", 0.7)); seed = int(opt.get("seed", 1))
cx0, cy0, cx1, cy1 = (int(v) for v in opt["crop"].split(","))
mx0, my0, mx1, my1 = (int(v) for v in opt["mask"].split(","))
G = np.array([60, 170, 60], np.float32)


def http(path, data=None, headers=None):
    req = urllib.request.Request("http://%s%s" % (SERVER, path), data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return r.read()


def upload(name, img):
    b = io.BytesIO(); img.save(b, "PNG"); bd = uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n" % (bd, name)).encode()
            + b.getvalue() + ("\r\n--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--%s--\r\n" % (bd, bd)).encode())
    return json.loads(http("/upload/image", body, {"Content-Type": "multipart/form-data; boundary=%s" % bd}))["name"]


def run(wf):
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "hand"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(http("/history/%s" % pid))
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error": raise RuntimeError(json.dumps(st)[:1500])
            if st.get("completed") or st.get("status_str") == "success": outs = h[pid]["outputs"]; break
        time.sleep(0.5)
    for nid, o in outs.items():
        for i in o.get("images", []):
            q = urllib.parse.urlencode({"filename": i["filename"], "subfolder": i.get("subfolder", ""), "type": i["type"]})
            return Image.open(io.BytesIO(http("/view?" + q)))


F = np.array(Image.open(src).convert("RGBA")); out = F.copy()
crop = F[cy0:cy1, cx0:cx1].astype(np.float32); al = crop[..., 3:] / 255
base = (crop[..., :3] * al + G * (1 - al)).astype(np.uint8)
w, h = cx1 - cx0, cy1 - cy0; S = 768
mk = np.zeros((h, w), np.uint8); mk[my0 - cy0:my1 - cy0, mx0 - cx0:mx1 - cx0] = 1
big = Image.fromarray(base).resize((S, S), Image.LANCZOS).convert("RGBA")
big.putalpha(Image.fromarray((1 - mk) * 255).resize((S, S), Image.NEAREST))
nm = upload("hand_%s.png" % uuid.uuid4().hex[:6], big)
prompt = ("masterpiece, best quality, newest, safe, " + tags + ", anime coloring, clean lineart, simple background, green background")
neg = "worst quality, low quality, blurry, jpeg artifacts, text, watermark, extra fingers, fused fingers, missing fingers, deformed hand, bad anatomy"
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-aesthetic-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "LoadImage", "inputs": {"image": nm}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["10", 1]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 30, "cfg": 4.0, "sampler_name": "euler", "scheduler": "simple",
                                                "denoise": den, "model": ["1", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
    "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
    "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "hand/img", "images": ["25", 0]}},
}
res = np.asarray(run(wf).convert("RGB").resize((w, h), Image.LANCZOS)).astype(np.float32)
# 초록과의 거리 → 투명도, 초록 번짐 제거
d = np.sqrt(((res - G) ** 2).sum(2))
ka = np.clip((d - 45) / 70, 0, 1)
spill = res[..., 1] > np.maximum(res[..., 0], res[..., 2])
res[..., 1] = np.where(spill, np.maximum(res[..., 0], res[..., 2]), res[..., 1])
# 투명도가 있는 곳의 색은 초록을 뺀 원래 색으로 복원(반투명 외곽)
rgb_un = np.where(ka[..., None] > 0.02, (res - G * (1 - ka[..., None])) / np.maximum(ka[..., None], 0.02), res)
rgb_un = np.where(ka[..., None] < 1, np.clip(rgb_un, 0, 255), res)
soft = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 4) * mk  # 상자 안쪽으로만 부드럽게
soft = cv2.GaussianBlur(soft, (0, 0), 2)
reg = out[cy0:cy1, cx0:cx1].astype(np.float32)
na = ka * 255 * soft + reg[..., 3] * (1 - soft)
nrgb = rgb_un * soft[..., None] + reg[..., :3] * (1 - soft[..., None])
na[na <= 3] = 0; na[na >= 252] = 255
out[cy0:cy1, cx0:cx1, :3] = nrgb.round().clip(0, 255).astype(np.uint8)
out[cy0:cy1, cx0:cx1, 3] = na.round().clip(0, 255).astype(np.uint8)
Image.fromarray(out, "RGBA").save(dst)
print("저장", dst)
