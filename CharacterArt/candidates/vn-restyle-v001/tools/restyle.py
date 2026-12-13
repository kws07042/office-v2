"""상업 미연시 질감으로 다시 그리기 시험(2026-12-13).
현재 입상(comfy-v004 정리본)의 선(lineart)을 그대로 따라가며 옷·몸의 칠과 질감만 다시 그린다.
- 로컬 ComfyUI(127.0.0.1:8188)와 로컬 GPU만 쓴다. 외부 전송 없음.
- 실루엣(알파)은 원본을 쓴다 → 누끼를 새로 따지 않으므로 외곽이 원본보다 나빠지지 않는다.
  단, 머리카락 안쪽에 갇힌 투명 구멍(누끼 실수)은 먼저 메워서 알파도 채운다.
- 얼굴 상자와 --keep 상자들은 원본 픽셀을 그대로 둔다(눈·입·손가락 보호).
- 출력 파일이 있으면 덮어쓰지 않는다.
사용: python -I restyle.py <in.png> <out.png> <face_box x0,y0,x1,y1> [--den=0.5] [--line=1.0] [--seed=7]
      [--keep=x0,y0,x1,y1 ...] [--desc="..."] [--holes=1]
"""
import io, json, sys, time, uuid, urllib.parse, urllib.request
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "comfy-v004" / "tools"))
from fixlib import load, save, esrgan, smooth_edge_color  # noqa: E402

SERVER = "127.0.0.1:8188"
GREY = np.array((128, 128, 128), np.float32)

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {}
keeps = []
for a in sys.argv[1:]:
    if a.startswith("--keep="):
        keeps.append(tuple(int(v) for v in a[7:].split(",")))
    elif a.startswith("--") and "=" in a:
        k, v = a[2:].split("=", 1); opt[k] = v
src, out = Path(pos[0]), Path(pos[1])
face = tuple(int(v) for v in pos[2].split(","))
den = float(opt.get("den", 0.5)); line = float(opt.get("line", 1.0)); seed = int(opt.get("seed", 7))
desc = opt.get("desc", "")
if out.exists():
    sys.exit("이미 있음: %s" % out)


def http(path, data=None, headers=None):
    req = urllib.request.Request("http://%s%s" % (SERVER, path), data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=900) as r:
        return r.read()


def upload(name, img):
    b = io.BytesIO(); img.save(b, "PNG"); bd = uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n" % (bd, name)).encode()
            + b.getvalue() + ("\r\n--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--%s--\r\n" % (bd, bd)).encode())
    return json.loads(http("/upload/image", body, {"Content-Type": "multipart/form-data; boundary=%s" % bd}))["name"]


def run(wf):
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "restyle"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(http("/history/%s" % pid))
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(json.dumps(st)[:800])
            if h[pid]["outputs"]:
                outs = h[pid]["outputs"]; break
        time.sleep(0.5)
    img = [i for o in outs.values() for i in o.get("images", [])][0]
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"]})
    return Image.open(io.BytesIO(http("/view?" + q))).convert("RGB")


a = load(str(src)); H0, W0 = a.shape[:2]
A0 = a[..., 3].copy()

# 0) 머리카락 안에 갇힌 투명 구멍 메우기(테두리가 어두운 머리색인 구멍만, 다리 사이 같은 큰 틈은 제외)
filled = 0
if opt.get("holes", "1") == "1":
    low = (A0 < 200).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(low, connectivity=4)
    border = set(np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]])))
    lum = a[..., :3].astype(np.float32).mean(2)
    hole = np.zeros_like(low)
    for i in range(1, n):
        if i in border or st[i, 4] > 6000:
            continue
        m = (lb == i).astype(np.uint8)
        ring = (cv2.dilate(m, np.ones((7, 7), np.uint8)) > 0) & (m == 0) & (A0 > 200)
        if ring.sum() and np.median(lum[ring]) < float(opt.get("hairlum", 95)):
            hole |= m; filled += int(st[i, 4])
    if hole.any():
        hz = cv2.dilate(hole, np.ones((3, 3), np.uint8))
        rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), hz, 6, cv2.INPAINT_TELEA)
        a[..., :3] = np.where(hz[..., None] > 0, rgb, a[..., :3])
        A0 = np.where(hz > 0, 255, A0).astype(np.uint8)
        a[..., 3] = A0

flat = (a[..., :3].astype(np.float32) * (A0[..., None] / 255.0) + GREY * (1 - A0[..., None] / 255.0)).round().astype(np.uint8)

# 1) 2배 확대(ESRGAN 4배 → 2배)
net = esrgan()
import torch  # noqa: E402


def esr2(rgb):
    t = torch.from_numpy(rgb).permute(2, 0, 1)[None].float().cuda() / 255.0
    with torch.no_grad():
        y = net(t)
    y = (y[0].permute(1, 2, 0).clamp(0, 1).cpu().numpy() * 255).astype(np.float32)
    return cv2.resize(y, (y.shape[1] // 2, y.shape[0] // 2), interpolation=cv2.INTER_AREA)


big = np.zeros((H0 * 2, W0 * 2, 3), np.float32)
for y0 in range(0, H0, 512):
    ya, yb = max(0, y0 - 32), min(H0, y0 + 512 + 32)
    r = esr2(flat[ya:yb])
    big[y0 * 2:min(H0, y0 + 512) * 2] = r[(y0 - ya) * 2:(y0 - ya) * 2 + (min(H0, y0 + 512) - y0) * 2]
big = big.clip(0, 255).astype(np.uint8)
A2 = cv2.resize(A0, (W0 * 2, H0 * 2), interpolation=cv2.INTER_LINEAR)
H, W = big.shape[:2]

# 2) 조각별 다시 그리기(선 고정)
prompt = ("masterpiece, best quality, safe, official art of a commercial Japanese visual novel, character standing sprite, " + desc +
          ", clean anime coloring, smooth cel shading with soft gradients, simple clean fabric folds, smooth fabric surface, "
          "crisp clean lineart, consistent line weight, polished professional finish, no noise, no grain, plain grey background")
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
            cn = upload("restyle_tile.png", Image.fromarray(tile))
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
                "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "restyle/tile", "images": ["25", 0]}},
            }
            g = np.asarray(run(wf).resize((T, T), Image.LANCZOS)).astype(np.float32); n += 1
        acc[y:y + T, x:x + T] += g * wt; wsum[y:y + T, x:x + T] += wt
ref = (acc / np.maximum(wsum, 1e-6)).clip(0, 255)

# 3) 1배로 줄이고 회색 배경을 걷어냄
small = cv2.resize(ref, (W0, H0), interpolation=cv2.INTER_AREA)
af = np.maximum(A0.astype(np.float32) / 255.0, 1e-3)[..., None]
rgb = np.where(af > 0.5, small, (small - GREY * (1 - af)) / af)
res = np.dstack([rgb.round().clip(0, 255).astype(np.uint8), A0])
res[..., :3][A0 < 128] = a[..., :3][A0 < 128]
res = smooth_edge_color(res)

# 4) 보호 구역(얼굴·지정 상자)은 원본으로, 경계는 부드럽게
prot = np.zeros((H0, W0), np.float32)
for (x0, y0, x1, y1) in [face] + keeps:
    prot[max(0, y0):y1, max(0, x0):x1] = 1
prot = cv2.GaussianBlur(prot, (0, 0), 4)[..., None]
res[..., :3] = (res[..., :3].astype(np.float32) * (1 - prot) + a[..., :3].astype(np.float32) * prot).round().astype(np.uint8)
res[..., 3] = A0
out.parent.mkdir(parents=True, exist_ok=True)
save(res, str(out))
print("saved", out.name, "tiles", n, "den", den, "line", line, "holes_filled_px", filled)
