"""확대 뒤 뭉개진 세부를 약하게 다시 그리기(2026-12-14).
- 큰 그림을 1024 조각(겹침 192)으로 나눠 흰 배경 위에서 같은 모델(Anima Aesthetic)로 약하게 다시 그린다.
- 색·명암 고정: 다시 그린 결과에서 '잔결(고주파)'만 가져오고, 큰 색·명암(저주파)은 확대본 그대로 둔다.
  결과 = 확대본 + (다시그림 - 흐린 다시그림) × 결세기  (Lab, 흐림 σ=--sigma)
- 얼굴 보호: --face 상자 안은 결세기를 --facew 배로 낮춘다(눈·입 인상 유지).
- 투명도(실루엣)는 확대본 그대로.
사용: python -I -X utf8 detail_redraw.py <in.png> <out.png> "<태그>" [--den=0.3] [--seed=3] [--sigma=6] [--face=x0,y0,x1,y1] [--facew=0.3]
"""
import io, json, sys, time, uuid, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image

SERVER = "127.0.0.1:8188"
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
src, dst, tags = pos
den = float(opt.get("den", 0.3)); steps = int(opt.get("steps", 12)); seed = int(opt.get("seed", 3)); sigma = float(opt.get("sigma", 6))
facew = float(opt.get("facew", 0.3)); T, OV = 1024, 192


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
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "detail"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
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


prompt = "masterpiece, best quality, newest, safe, " + tags + ", anime coloring, clean lineart, detailed hair strands, sharp focus, simple background, white background"
neg = "worst quality, low quality, blurry, jpeg artifacts, text, watermark, extra fingers, deformed, sketch"


def redraw(tile, k):
    nm = upload("det_%d_%s.png" % (k, uuid.uuid4().hex[:6]), Image.fromarray(tile))
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-aesthetic-v1.1.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "10": {"class_type": "LoadImage", "inputs": {"image": nm}},
        "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "21": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
        "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
        "24": {"class_type": "KSampler", "inputs": {"seed": seed + k, "steps": steps, "cfg": 4.0, "sampler_name": "euler", "scheduler": "simple",
                                                    "denoise": den, "model": ["1", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["22", 0]}},
        "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
        "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "detail/img", "images": ["25", 0]}},
    }
    return np.asarray(run(wf).convert("RGB").resize((tile.shape[1], tile.shape[0]), Image.LANCZOS))


I = np.asarray(Image.open(src).convert("RGBA")); H, W = I.shape[:2]
a = I[..., 3:].astype(np.float32) / 255
base = (I[..., :3] * a + 255 * (1 - a)).astype(np.uint8)  # 흰 배경 위
acc = np.zeros((H, W, 3), np.float32); wsum = np.zeros((H, W), np.float32)
ramp = np.minimum(np.arange(T) + 1, OV) / OV
wt = np.minimum.outer(np.minimum(ramp, ramp[::-1]), np.minimum(ramp, ramp[::-1])).astype(np.float32)
ys = list(range(0, max(H - T, 0) + 1, T - OV)); xs = list(range(0, max(W - T, 0) + 1, T - OV))
if ys[-1] != H - T: ys.append(H - T)
if xs[-1] != W - T: xs.append(W - T)
k = 0
for y in ys:
    for x in xs:
        if (I[y:y + T, x:x + T, 3] > 128).mean() < 0.03: continue  # 거의 빈 조각은 건너뜀
        r = redraw(base[y:y + T, x:x + T], k); k += 1
        acc[y:y + T, x:x + T] += r.astype(np.float32) * wt[..., None]; wsum[y:y + T, x:x + T] += wt
print("다시 그린 조각", k)
done = wsum > 0
red = np.where(done[..., None], acc / np.maximum(wsum, 1e-6)[..., None], base.astype(np.float32)).clip(0, 255).astype(np.uint8)

def lab(x): return cv2.cvtColor(x, cv2.COLOR_RGB2LAB).astype(np.float32)
Lb, Lr = lab(base), lab(red)
hi = Lr - cv2.GaussianBlur(Lr, (0, 0), sigma)  # 다시 그린 잔결
gain = np.ones((H, W), np.float32)
fboxes = [tuple(int(v) for v in a_[7:].split(",")) for a_ in sys.argv[1:] if a_.startswith("--face=")]  # 여러 개 가능(얼굴·명찰)
if fboxes:
    fm = np.zeros((H, W), np.float32)
    for fx0, fy0, fx1, fy1 in fboxes: fm[fy0:fy1, fx0:fx1] = 1
    fm = np.minimum(cv2.GaussianBlur(fm, (0, 0), 30) * 1.5, 1)
    gain = 1 - fm * (1 - facew)
Lout = Lb - (Lb - cv2.GaussianBlur(Lb, (0, 0), sigma)) * gain[..., None] + hi * gain[..., None]
# 위 식: 확대본의 잔결을 다시 그린 잔결로 바꿈(얼굴은 gain만큼만). 큰 색·명암은 확대본 그대로.
out_rgb = cv2.cvtColor(Lout.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
# 투명 배경 섞임 방지: 반투명 외곽(알파<250)은 확대본 색 그대로
keep = (I[..., 3] < 250)
out_rgb[keep] = I[..., :3][keep]
Image.fromarray(np.dstack([out_rgb, I[..., 3]]), "RGBA").save(dst)
print("저장", dst)
