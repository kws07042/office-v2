"""처음부터 다시 그리기 시험(2026-12-13): 디자인은 현재 입상 그대로, 그림은 새로.
1) 현재 입상을 녹색(기본) 배경에 얹고 옷 결(골지·니트 줄)을 강한 L0 평탄화로 지운다 → '결 없는 틀'.
   얼굴 상자는 평탄화하지 않는다(눈·입 선 유지).
2) 틀에서 애니 선화를 뽑아 Anima LLLite(선 고정)로 묶고, 틀의 색 배치를 출발점으로 강도 --den(기본 0.85)로 새로 그린다.
   --den=1.0이면 빈 잠재에서 그린다(색은 프롬프트만 따름).
3) 녹색 단색 배경에서 그려 색 키잉으로 누끼를 딴다(가장자리 색은 녹색을 걷어내 복원).
4) 얼굴 상자는 현재 얼굴을 부드럽게 다시 얹는다(--keepface=0이면 끔).
- 로컬 ComfyUI(127.0.0.1:8188)와 로컬 파일만 쓴다. 출력이 있으면 덮어쓰지 않는다.
사용: python -I -X utf8 redraw.py <in.png> <out_prefix> <face x0,y0,x1,y1> "<태그>" [--den=0.85] [--line=0.9] [--seed=11] [--l0=0.02]
출력: <out_prefix>_raw.png(배경 포함), _clean.png(틀), _line.png(선화), _alpha.png, .png(최종 RGBA)
"""
import io, json, sys, time, uuid, urllib.parse, urllib.request
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

SERVER = "127.0.0.1:8188"
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
src, pre, face, tags = Path(pos[0]), pos[1], tuple(int(v) for v in pos[2].split(",")), pos[3]
den = float(opt.get("den", 0.85)); line = float(opt.get("line", 0.9)); seed = int(opt.get("seed", 11))
lam = float(opt.get("l0", 0.02)); keepface = opt.get("keepface", "1") == "1"
steps = int(opt.get("steps", 12))
if Path(pre + ".png").exists():
    sys.exit("이미 있음: " + pre + ".png")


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
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "redraw"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(http("/history/%s" % pid))
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(json.dumps(st)[:1500])
            if st.get("completed") or st.get("status_str") == "success":
                outs = h[pid]["outputs"]; break
        time.sleep(0.5)
    res = {}
    for nid, o in outs.items():
        for i in o.get("images", []):
            q = urllib.parse.urlencode({"filename": i["filename"], "subfolder": i.get("subfolder", ""), "type": i["type"]})
            res[nid] = Image.open(io.BytesIO(http("/view?" + q)))
    return res


GREEN = opt.get("bg", "green") == "green"
BG = np.array((0, 255, 0) if GREEN else (255, 255, 255), np.float32)
a = np.asarray(Image.open(src).convert("RGBA")).copy(); H, W = a.shape[:2]
al = a[..., 3:].astype(np.float32) / 255
base = (a[..., :3].astype(np.float32) * al + BG * (1 - al)).round().astype(np.uint8)

# 1) 결 없는 틀(얼굴 상자는 원본 유지)
clean = cv2.ximgproc.l0Smooth(base, None, lam, 2.0)
fm = np.zeros((H, W), np.float32); x0, y0, x1, y1 = face
fm[y0:y1, x0:x1] = 1
for kb in [a_[7:] for a_ in sys.argv[1:] if a_.startswith("--keep=")]:  # 얼굴처럼 원본 유지할 상자(예: 가슴)
    k0, k1, k2, k3 = (int(v) for v in kb.split(",")); fm[k1:k3, k0:k2] = 1
fm = cv2.GaussianBlur(fm, (0, 0), 6)[..., None]
gm = fm.copy()
if opt.get("guard", "1") == "1":  # 얼굴 아래 가슴·목선은 결 평탄화에서 빼서 원래 선(가슴골 등)을 유지
    fw, fh = x1 - x0, y1 - y0; g = np.zeros((H, W), np.float32)
    g[y1:min(H, y1 + int(fh * 1.1)), max(0, x0 - fw // 4):min(W, x1 + fw // 4)] = 1
    gm = np.maximum(gm, cv2.GaussianBlur(g, (0, 0), 6)[..., None])
clean = (clean.astype(np.float32) * (1 - gm) + base.astype(np.float32) * gm).round().astype(np.uint8)
Image.fromarray(clean).save(pre + "_clean.png")

# 2) 새로 그리기
cn = upload("redraw_clean.png", Image.fromarray(clean))
prompt = ("masterpiece, best quality, newest, safe, 1girl, solo, full body, standing, " + tags +
          ", official art, commercial visual novel character sprite, clean anime coloring, cel shading with soft gradient, "
          "smooth fabric, clean crisp lineart, consistent line weight, detailed hands, five fingers, simple background, "
          + ("green background, chroma key green" if GREEN else "white background"))
neg = ("worst quality, low quality, blurry, jpeg artifacts, noise, grain, rough texture, sketch, extra fingers, missing fingers, "
       "fused fingers, bad hands, extra limbs, text, watermark, signature, multiple views, cropped, green clothes, green skin" + (", " + opt["neg"] if opt.get("neg") else ""))
turbo = "turbo" in opt.get("unet", "")
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": opt.get("unet", "anima-turbo-v1.1.safetensors"), "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
    "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": int(opt.get("lres", 1024))}},
    "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": line, "start_percent": 0.0, "end_percent": 1.0}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": steps if turbo else int(opt.get("steps", 30)),
           "cfg": float(opt.get("cfg", 1.0 if turbo else 4.0)), "sampler_name": opt.get("sampler", "euler" if turbo else "er_sde"), "scheduler": "simple",
           "denoise": min(den, 1.0), "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["22", 0]}},
    "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
    "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "redraw/img", "images": ["25", 0]}},
    "27": {"class_type": "SaveImage", "inputs": {"filename_prefix": "redraw/line", "images": ["12", 0]}},
}
r = run(wf)
raw = np.asarray(r["26"].convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32)
r["27"].convert("RGB").save(pre + "_line.png")

# 원래 실루엣에서 --bgclip px보다 먼 곳(배경에 그려진 잡것)은 배경색으로
clip = int(opt.get("bgclip", 14))
near = cv2.dilate((a[..., 3] > 8).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * clip + 1, 2 * clip + 1)))
soft = cv2.GaussianBlur(near.astype(np.float32), (0, 0), float(opt.get("bgsoft", 3)))[..., None]
raw = raw * soft + BG * (1 - soft)
# 얼굴 상자: 현재 얼굴(같은 배경색 위)을 누끼 전에 얹는다 → 얼굴 둘레 머리 외곽도 한 번에 키잉
if keepface:
    raw = raw * (1 - fm) + base.astype(np.float32) * fm
else:
    km = np.zeros((H, W), np.float32)
    for kb in [a_[7:] for a_ in sys.argv[1:] if a_.startswith("--keep=")]:
        k0, k1, k2, k3 = (int(v) for v in kb.split(",")); km[k1:k3, k0:k2] = 1
    km = cv2.GaussianBlur(km, (0, 0), 2)[..., None]
    raw = raw * (1 - km) + base.astype(np.float32) * km
Image.fromarray(raw.round().clip(0, 255).astype(np.uint8)).save(pre + "_raw.png")

# 3) 누끼
if GREEN:
    R, G, B = raw[..., 0], raw[..., 1], raw[..., 2]
    ge = G - np.maximum(R, B)
    t0, t1 = float(opt.get("k0", 40)), float(opt.get("k1", 170))
    A = 1 - np.clip((ge - t0) / (t1 - t0), 0, 1)
    A[A > 0.97] = 1; A[A < 0.03] = 0
    af = np.maximum(A, 1e-3)[..., None]
    rgb = np.where(af < 1, (raw - BG * (1 - af)) / af, raw).clip(0, 255)
    # 남은 녹색 번짐 억제(가장자리만)
    edge = (A < 1) | (cv2.dilate((A < 1).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
    gmax = np.maximum(rgb[..., 0], rgb[..., 2]) + 6
    rgb[..., 1] = np.where(edge & (rgb[..., 1] > gmax), gmax, rgb[..., 1])
    A = (A * 255).round().astype(np.uint8)
else:
    rn = upload("redraw_raw.png", Image.fromarray(raw.round().clip(0, 255).astype(np.uint8)))
    wf2 = {
        "1": {"class_type": "LoadImage", "inputs": {"image": rn}},
        "2": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": opt.get("bgm", "toonout_anime.safetensors")}},
        "3": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["2", 0], "image": ["1", 0]}},
        "4": {"class_type": "MaskToImage", "inputs": {"mask": ["3", 0]}},
        "5": {"class_type": "SaveImage", "inputs": {"filename_prefix": "redraw/alpha", "images": ["4", 0]}},
    }
    At = np.asarray(run(wf2)["5"].convert("L").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    # 안쪽은 완전 불투명: (원래 실루엣 안쪽 7px) 또는 (ToonOut 0.8 이상 영역 안쪽 3px)
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    inner = (cv2.erode((a[..., 3] > 250).astype(np.uint8), k(7)) > 0) | (cv2.erode((At > 0.8).astype(np.uint8), k(3)) > 0)
    A = At.copy(); A[inner] = 1
    # 실루엣 안에 갇힌 작은 투명 틈(머리 구멍)은 채움
    lowm = (A < 0.5).astype(np.uint8); n_, lb_, st_, _ = cv2.connectedComponentsWithStats(lowm, connectivity=4)
    brd = set(np.unique(np.concatenate([lb_[0], lb_[-1], lb_[:, 0], lb_[:, -1]])))
    for i in range(1, n_):
        if i not in brd and st_[i, 4] <= int(opt.get("holemax", 3000)):
            ys_, xs_ = np.where(lb_ == i)
            if np.median(raw[ys_, xs_].mean(1)) < 200:  # 흰 배경이 아닌(그림이 칠해진) 틈만
                A[lb_ == i] = 1
    A[A > 0.97] = 1; A[A < 0.04] = 0
    af = np.maximum(A, 1e-3)[..., None]
    rgb = np.where(af < 1, (raw - BG * (1 - af)) / af, raw).clip(0, 255)
    A = (A * 255).round().astype(np.uint8)
# 본체와 떨어진 작은 조각 제거
n, lb, st, _ = cv2.connectedComponentsWithStats((A > 128).astype(np.uint8))
if n > 1:
    big = 1 + int(np.argmax(st[1:, 4]))
    for i in range(1, n):
        if i != big and st[i, 4] < 400:
            A[lb == i] = 0
Image.fromarray(A).save(pre + "_alpha.png")
outp = np.dstack([rgb.round().astype(np.uint8), A]); outp[A == 0, :3] = 0
Image.fromarray(outp, "RGBA").save(pre + ".png")
print("saved", pre + ".png", "den", den, "line", line, "seed", seed, "semi", int(((A > 0) & (A < 255)).sum()))
