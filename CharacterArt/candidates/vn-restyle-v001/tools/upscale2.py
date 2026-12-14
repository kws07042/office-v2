"""투명 입상 2배 업스케일 2판(2026-12-14, 사용자 조건 반영).
- 모델: Real-CUGAN 2배(공식 bilibili 배포 updated_weights.zip의 up2x-latest-conservative = 잡음 -1). safetensors로 바꿔 로컬 ComfyUI에서 실행.
- RGB: 알파를 먼저 떼고, 투명·반투명(알파<200) 부분의 RGB는 가장 가까운 불투명 픽셀 색으로 채운 뒤(거리 변환) RGB만 AI 2배.
- 알파: AI에 넣지 않고 Lanczos 2배.
- 과보정 방지: AI 결과 × ratio + 원본 RGB의 Lanczos 2배 × (1-ratio). 기본 ratio 0.75.
- 크기 통일: 이미 목표 크기(1662×2496)인 파일은 그대로 복사. 829 폭은 2배 뒤 좌우 투명 2px씩 붙여 1662로 맞춤.
사용: python -I -X utf8 upscale2.py <in_dir> <out_dir> [--ratio=0.75] [--model=RealCUGAN_up2x-latest-conservative.safetensors] [--only=부분이름]
"""
import io, json, os, sys, time, uuid, glob, shutil, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image

SERVER = "127.0.0.1:8188"
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
src_dir, out_dir = pos
ratio = float(opt.get("ratio", 0.75)); model = opt.get("model", "RealCUGAN_up2x-latest-conservative.safetensors")
TW, TH = int(opt.get("tw", 1662)), int(opt.get("th", 2496))  # 3324×4992로 키울 땐 --tw=3324 --th=4992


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
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "upscale2"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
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


def ai2x(rgb):
    nm = upload("up2_%s.png" % uuid.uuid4().hex[:8], Image.fromarray(rgb))
    wf = {"1": {"class_type": "LoadImage", "inputs": {"image": nm}},
          "2": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": model}},
          "3": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["2", 0], "image": ["1", 0]}},
          "5": {"class_type": "SaveImage", "inputs": {"filename_prefix": "upscale2/img", "images": ["3", 0]}}}
    return np.asarray(run(wf).convert("RGB")).astype(np.float32)


def extend(rgb, a):
    """알파<200 부분의 RGB를 가장 가까운 불투명 픽셀 색으로(거리 변환 라벨)."""
    known = (a >= 200).astype(np.uint8)
    _, lab = cv2.distanceTransformWithLabels(1 - known, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(known)
    idx = np.zeros(lab.max() + 1, np.int64)
    # 라벨 번호 → 해당 알려진 픽셀 좌표. 라벨은 known 픽셀(0 거리)마다 하나씩 붙는다
    lk = lab[ys, xs]; idx[lk] = ys * rgb.shape[1] + xs
    flat = rgb.reshape(-1, 3)
    near = flat[idx[lab]].reshape(rgb.shape).astype(np.float32)
    # 가장 가까운 색 채우기는 계단 무늬가 남아 확대 모델이 톱니로 키운다 → 채운 곳만 부드럽게(알려진 픽셀은 그대로)
    k = known.astype(np.float32)
    for s in (1.5, 3, 6):
        num = cv2.GaussianBlur(near * k[..., None], (0, 0), s); den = cv2.GaussianBlur(k, (0, 0), s)
        sm = num / np.maximum(den, 1e-4)[..., None]
        near = np.where(k[..., None] > 0, near, np.where(den[..., None] > 1e-3, sm, near))
    return near.round().clip(0, 255).astype(np.uint8)


files = sorted(glob.glob(os.path.join(src_dir, "**", "*.png"), recursive=True))
if "only" in opt: files = [f for f in files if opt["only"] in f]
for f in files:
    rel = os.path.relpath(f, src_dir); dst = os.path.join(out_dir, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(f).convert("RGBA"); w, h = im.size
    if (w, h) == (TW, TH):
        shutil.copyfile(f, dst); print("그대로 복사", rel); continue
    arr = np.asarray(im); a = arr[..., 3]
    rgb = extend(arr[..., :3].copy(), a)
    W2, H2 = w * 2, h * 2
    lan = np.asarray(Image.fromarray(rgb).resize((W2, H2), Image.LANCZOS)).astype(np.float32)
    ai = ai2x(rgb)
    assert ai.shape[:2] == (H2, W2), ai.shape
    A = np.asarray(Image.fromarray(a).resize((W2, H2), Image.LANCZOS)).copy()
    # 외곽 띠(투명 경계에서 안쪽 5px)는 AI 비율을 0으로 낮춘다: AI가 외곽선 계단을 날카롭게 키워 부드러운 알파와 어긋나면 톱니가 생김
    dist = cv2.distanceTransform((A >= 250).astype(np.uint8), cv2.DIST_L2, 5)
    w = (ratio * np.clip((dist - 1) / 4, 0, 1))[..., None]
    # 외곽 띠의 단순 확대 색은 투명도 가중(곱한 알파) 확대로 구한다: 반투명 픽셀의 찌꺼기 색이 점선으로 드러나지 않게
    pm = arr[..., :3].astype(np.float32) * (a[..., None] / 255.0)
    pm2 = np.dstack([cv2.resize(pm[..., c], (W2, H2), interpolation=cv2.INTER_LANCZOS4) for c in range(3)])
    a2 = cv2.resize(a.astype(np.float32) / 255.0, (W2, H2), interpolation=cv2.INTER_LANCZOS4)
    lan_pm = np.where(a2[..., None] > 0.04, pm2 / np.maximum(a2, 0.04)[..., None], lan)
    lan_pm = np.where(A[..., None] >= 250, lan, np.clip(lan_pm, 0, 255))
    R = (ai * w + lan_pm * (1 - w)).round().clip(0, 255).astype(np.uint8)
    A[A <= 3] = 0; A[A >= 252] = 255
    out = np.dstack([R, A])
    if (W2, H2) != (TW, TH):  # 829 폭 → 좌우 투명 여백으로 1662
        px, py = TW - W2, TH - H2; assert px >= 0 and py >= 0
        canvas = np.zeros((TH, TW, 4), np.uint8); canvas[..., :3] = R[0, 0]
        canvas[py // 2:py // 2 + H2, px // 2:px // 2 + W2] = out; out = canvas
    Image.fromarray(out, "RGBA").save(dst, optimize=True)
    print("저장", rel, "%dx%d" % (out.shape[1], out.shape[0]), "AI비율", ratio)
print("DONE", len(files))
