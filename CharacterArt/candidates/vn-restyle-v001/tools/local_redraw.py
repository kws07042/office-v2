"""메운 자리만 국소로 다시 그리기(2026-12-14). 그림 전체는 그대로 두고, 마스크 영역만 주변 그림을 보고 결(머리 가닥 등)을 새로 그린다.
입력: 이미 색으로 메운 그림(fix_holes/fix_streak 결과)과 원본. 원본과 달라진 픽셀(=메운 곳)을 마스크로 쓴다.
방법: 마스크 덩어리마다 주변 포함 정사각형(최소 192px)을 잘라 3배 확대 → 같은 모델로 마스크 안만 다시 그림(잡음 마스크)
      → 원래 크기로 줄여 마스크 안(가장자리 2px 부드럽게)만 붙인다. 마스크 밖 픽셀은 한 점도 바꾸지 않는다.
사용: python -I -X utf8 local_redraw.py <orig.png> <filled.png> <out.png> "<태그>" [--den=0.6] [--seed=5] [--steps=30] [--grow=2]
      [--box=x0,y0,x1,y1 ...] [--skinonly=1]  상자 모드: 상자 안 불투명 부분(피부만 선택 가능)을 다시 그림
"""
import io, json, sys, time, uuid, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image

SERVER = "127.0.0.1:8188"
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
orig, filled, dst, tags = pos
den = float(opt.get("den", 0.6)); seed = int(opt.get("seed", 5)); steps = int(opt.get("steps", 30)); grow = int(opt.get("grow", 2))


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
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "local"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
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


O = np.asarray(Image.open(orig).convert("RGBA")).astype(np.int16)
F = np.array(Image.open(filled).convert("RGBA"))
H, W = F.shape[:2]
diff = (np.abs(O - F.astype(np.int16)).max(2) > 0).astype(np.uint8)
mask = cv2.dilate(diff, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)))
mask &= (F[..., 3] == 255).astype(np.uint8)  # 반투명 외곽은 건드리지 않음(흰 테 방지)
bx = [tuple(int(v) for v in a_[6:].split(",")) for a_ in sys.argv[1:] if a_.startswith("--box=")]
if bx:  # 상자 모드: 상자 안의 완전 불투명 부분(실루엣 모양은 유지)만 다시 그림. 손 다듬기용
    mask = np.zeros((H, W), np.uint8)
    for x0_, y0_, x1_, y1_ in bx:
        mask[y0_:y1_, x0_:x1_] = (F[y0_:y1_, x0_:x1_, 3] == 255)
    mask = cv2.erode(mask, np.ones((3, 3), np.uint8))  # 바깥 테두리 선은 그대로
    if opt.get("skinonly") == "1":
        hsv = cv2.cvtColor(F[..., :3], cv2.COLOR_RGB2HSV)
        sk = (((hsv[..., 0] <= 25) | (hsv[..., 0] >= 165)) & (hsv[..., 1] > 20) & (hsv[..., 2] > 90)).astype(np.uint8)
        mask &= cv2.dilate(sk, np.ones((5, 5), np.uint8))
n, lb, st, _ = cv2.connectedComponentsWithStats(mask)
# 가까운 덩어리는 한 상자로 묶기
boxes = []
for i in range(1, n):
    x, y, w, h = (int(v) for v in st[i, :4]); cx, cy = x + w // 2, y + h // 2; s = max(192, w + 64, h + 64)
    boxes.append([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2])
merged = True
while merged:
    merged = False
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a_, b_ = boxes[i], boxes[j]
            if a_[0] < b_[2] and b_[0] < a_[2] and a_[1] < b_[3] and b_[1] < a_[3]:
                u = [min(a_[0], b_[0]), min(a_[1], b_[1]), max(a_[2], b_[2]), max(a_[3], b_[3])]
                s = max(u[2] - u[0], u[3] - u[1]); cx, cy = (u[0] + u[2]) // 2, (u[1] + u[3]) // 2
                boxes[i] = [cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2]; boxes.pop(j); merged = True; break
        if merged: break
prompt = ("masterpiece, best quality, newest, safe, " + tags + ", anime coloring, clean lineart, detailed hair strands, simple background")
neg = "worst quality, low quality, blurry, jpeg artifacts, text, watermark, extra fingers, deformed"
out = F.copy()
for k, (x0, y0, x1, y1) in enumerate(boxes):
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    crop = F[y0:y1, x0:x1]; al = crop[..., 3:].astype(np.float32) / 255
    base = (crop[..., :3] * al + 255 * (1 - al)).astype(np.uint8)  # 흰 배경 위
    S = 768 if max(x1 - x0, y1 - y0) <= 256 else 1024
    big = Image.fromarray(base).resize((S, S), Image.LANCZOS)
    mk = mask[y0:y1, x0:x1]
    mbig = Image.fromarray((cv2.dilate(mk, np.ones((3, 3), np.uint8)) * 255)).resize((S, S), Image.NEAREST)
    rgba = big.convert("RGBA"); rgba.putalpha(Image.eval(mbig, lambda v: 255 - v))  # LoadImage 마스크 = 1-알파
    nm = upload("local_%d.png" % k, rgba)
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": opt.get("unet", "anima-aesthetic-v1.1.safetensors"), "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "10": {"class_type": "LoadImage", "inputs": {"image": nm}},
        "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "21": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
        "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
        "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["10", 1]}},
        "24": {"class_type": "KSampler", "inputs": {"seed": seed + k, "steps": steps, "cfg": 4.0, "sampler_name": "euler", "scheduler": "simple",
                                                    "denoise": den, "model": ["1", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
        "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
        "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "local/img", "images": ["25", 0]}},
    }
    res = np.asarray(run(wf).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32)
    # 모델이 배경(흰색)을 그대로 그려 넣은 곳은 메운 색으로 되돌린다(불투명한 흰 구멍 방지)
    cr = crop[..., :3].astype(np.float32)
    sat = (res.max(2) - res.min(2)) / np.maximum(res.max(2), 1); satc = (cr.max(2) - cr.min(2)) / np.maximum(cr.max(2), 1)
    lm, ls = float(opt.get("lightmin", 150)), float(opt.get("lightsat", 0.3))  # 밝은 머리(리아)는 215/0.12로 좁힌다
    light = (res.min(2) > lm) & (sat < ls); lightc = (cr.min(2) > lm) & (satc < ls)
    wh = cv2.dilate((light & ~lightc).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    res[wh] = cr[wh]
    soft = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 0.8)
    soft = np.maximum(soft, mk.astype(np.float32) * (cv2.erode(mk, np.ones((3, 3), np.uint8)) > 0))[..., None]
    region = out[y0:y1, x0:x1, :3].astype(np.float32)
    out[y0:y1, x0:x1, :3] = (res * soft + region * (1 - soft)).round().clip(0, 255).astype(np.uint8)
    out[y0:y1, x0:x1, 3][mk > 0] = 255
Image.fromarray(out, "RGBA").save(dst)
print(dst.split("/")[-1], "다시 그린 상자", len(boxes), "마스크 픽셀", int(mask.sum()))
