"""화질 개선 시험(2026-12-13): 정리된 1024x1536 입상을 2배로 키워(Real-ESRGAN anime 6B) 1024 조각(겹침 256)으로
Anima Turbo + lineart LLLite(선 유지)로 약하게 다시 그린 뒤 1024x1536으로 줄인다.
- 로컬 ComfyUI(127.0.0.1:8188)만 쓴다. 입력·출력은 로컬 파일, 외부 전송 없음.
- 알파: 원본 알파를 2배로 키워(같은 ESRGAN) 다시 줄인 값과 원본 중 선택(--alpha=orig|esr). 기본 orig(실루엣 불변).
- --skip=x0,y0,x1,y1(1024 좌표): 그 상자는 입력 픽셀 유지(사원증 글자 등).
- 출력 파일이 이미 있으면 덮어쓰지 않는다.
사용: python -I refine_pilot.py <in.png> <out.png> "<외형 문구>" [denoise=0.3] [seed=3] [--skip=...] [--alpha=orig] [--line=0.8]
"""
import io, json, sys, time, uuid, urllib.parse, urllib.request
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from fixlib import load, save, esrgan, smooth_edge_color

SERVER = "127.0.0.1:8188"
GREY = (128, 128, 128)

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a and not a.startswith("--skip="))
skips = [tuple(int(v) for v in a[7:].split(",")) for a in sys.argv[1:] if a.startswith("--skip=")]
src, out, desc = Path(pos[0]), Path(pos[1]), pos[2]
den = float(pos[3]) if len(pos) > 3 else 0.3
seed = int(pos[4]) if len(pos) > 4 else 3
line = float(opt.get("line", 0.8))
if out.exists():
    sys.exit("이미 있음: %s" % out)


def http(path, data=None, headers=None):
    req = urllib.request.Request("http://%s%s" % (SERVER, path), data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=900) as r:
        return r.read()


def upload(name, img):
    b = io.BytesIO(); img.save(b, "PNG")
    bd = uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n" % (bd, name)).encode()
            + b.getvalue() + ("\r\n--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--%s--\r\n" % (bd, bd)).encode())
    return json.loads(http("/upload/image", body, {"Content-Type": "multipart/form-data; boundary=%s" % bd}))["name"]


def run(wf):
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "refine_pilot"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(http("/history/%s" % pid))
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(json.dumps(st)[:800])
            outs = h[pid]["outputs"]
            if outs: break
        time.sleep(0.5)
    img = [i for o in outs.values() for i in o.get("images", [])][0]
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"]})
    return Image.open(io.BytesIO(http("/view?" + q))).convert("RGB")


a = load(str(src)); H0, W0 = a.shape[:2]
A0 = a[..., 3]
flat = (a[..., :3].astype(np.float32) * (A0[..., None] / 255.0) + np.array(GREY, np.float32) * (1 - A0[..., None] / 255.0)).round().astype(np.uint8)

# 1) 2배 확대(ESRGAN 4배 → 2배로 줄임)
net = esrgan()
import torch
def esr2(rgb):
    t = torch.from_numpy(rgb).permute(2, 0, 1)[None].float().cuda() / 255.0
    with torch.no_grad():
        y = net(t)
    y = (y[0].permute(1, 2, 0).clamp(0, 1).cpu().numpy() * 255).astype(np.float32)
    return cv2.resize(y, (y.shape[1] // 2, y.shape[0] // 2), interpolation=cv2.INTER_AREA)
big = np.zeros((H0 * 2, W0 * 2, 3), np.float32)
for y0 in range(0, H0, 512):  # 메모리 절약: 겹침 32로 띠 단위
    ya, yb = max(0, y0 - 32), min(H0, y0 + 512 + 32)
    r = esr2(flat[ya:yb])
    big[y0 * 2:min(H0, y0 + 512) * 2] = r[(y0 - ya) * 2:(y0 - ya) * 2 + (min(H0, y0 + 512) - y0) * 2]
big = big.clip(0, 255).astype(np.uint8)
A2 = cv2.resize(A0, (W0 * 2, H0 * 2), interpolation=cv2.INTER_LINEAR)
H, W = big.shape[:2]

# 2) 조각별 약한 재묘사
prompt = ("masterpiece, best quality, safe, close-up detail of an anime character illustration, " + desc +
          ", crisp clean lineart, smooth clean outlines, sharp small details, detailed fingers, matte flat cel shading, plain grey background")
T, step = 1024, 768
acc = np.zeros((H, W, 3), np.float32); wsum = np.zeros((H, W, 1), np.float32)
ramp = np.minimum(np.minimum(np.arange(T), np.arange(T)[::-1]) / 128.0, 1.0)
wt = np.minimum.outer(ramp, ramp)[..., None].astype(np.float32) + 1e-3
xs = sorted(set(list(range(0, W - T + 1, step)) + [W - T])); ys = sorted(set(list(range(0, H - T + 1, step)) + [H - T]))
n = 0
for y in ys:
    for x in xs:
        tile = big[y:y + T, x:x + T]
        if (A2[y:y + T, x:x + T] > 128).mean() < 0.02:
            g = tile.astype(np.float32)
        else:
            cn = upload("refine_tile.png", Image.fromarray(tile))
            wf = {
                "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
                "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
                "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
                "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
                "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
                "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
                "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": line, "start_percent": 0.0, "end_percent": 1.0}},
                "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
                "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
                "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
                "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
                       "denoise": den, "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["22", 0]}},
                "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
                "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "refine_pilot/tile", "images": ["25", 0]}},
            }
            g = np.asarray(run(wf).resize((T, T), Image.LANCZOS)).astype(np.float32); n += 1
        acc[y:y + T, x:x + T] += g * wt; wsum[y:y + T, x:x + T] += wt
ref = (acc / np.maximum(wsum, 1e-6)).clip(0, 255)

# 3) 1024x1536으로 줄이고 회색 배경을 걷어 원래 색으로(알파로 나눔)
small = cv2.resize(ref, (W0, H0), interpolation=cv2.INTER_AREA)
if opt.get("alpha", "orig") == "esr":
    Ab = cv2.resize(A2.astype(np.float32), (W0, H0), interpolation=cv2.INTER_AREA)
    A = Ab.round().clip(0, 255).astype(np.uint8)
else:
    A = A0.copy()
af = np.maximum(A.astype(np.float32) / 255.0, 1e-3)[..., None]
rgb = (small - np.array(GREY, np.float32) * (1 - af)) / af
rgb = np.where(af > 0.5, small, rgb)  # 거의 불투명한 곳은 그대로
res = np.dstack([rgb.round().clip(0, 255).astype(np.uint8), A])
res[..., :3][A < 128] = a[..., :3][A < 128]  # 반투명 외곽은 원래 색(회색 섞임 방지)
res = smooth_edge_color(res)
for s in skips:
    x0, y0, x1, y1 = s
    res[y0:y1, x0:x1] = a[y0:y1, x0:x1]
res[..., 3] = A
out.parent.mkdir(parents=True, exist_ok=True)
save(res, str(out)); print("saved", out.name, "tiles", n, "denoise", den, "line", line)
