"""투명 입상 2배 업스케일(2026-12-14). 로컬 ComfyUI의 RealESRGAN_x4plus_anime_6B로 4배 키운 뒤 Lanczos로 2배 크기에 맞춘다.
- 색: 투명 부분을 바깥쪽 그림 색으로 번지게 채운 뒤 키운다(가장자리 검은·흰 테 방지).
- 투명도: 알파를 회색 그림으로 따로 같은 모델에 넣어 키운다(외곽이 계단 없이 매끈).
- 정리: 알파 3 이하 0, 252 이상 255.
사용: python -I -X utf8 upscale.py <in_dir> <out_dir>   (하위 폴더 구조 유지, png만)
"""
import io, json, os, sys, time, uuid, glob, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image

SERVER = "127.0.0.1:8188"
src_dir, out_dir = sys.argv[1:3]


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
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "upscale"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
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


def up(img, W, H):
    nm = upload("up_%s.png" % uuid.uuid4().hex[:8], img)
    wf = {"1": {"class_type": "LoadImage", "inputs": {"image": nm}},
          "2": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x4plus_anime_6B.pth"}},
          "3": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["2", 0], "image": ["1", 0]}},
          "4": {"class_type": "ImageScale", "inputs": {"image": ["3", 0], "upscale_method": "lanczos", "width": W, "height": H, "crop": "disabled"}},
          "5": {"class_type": "SaveImage", "inputs": {"filename_prefix": "upscale/img", "images": ["4", 0]}}}
    return run(wf)


def bleed(rgb, a):
    """투명 부분을 가장 가까운 불투명 색으로 채움."""
    known = a > 200; out = rgb.astype(np.float32).copy(); k = known.astype(np.float32)
    for _ in range(40):
        if k.min() > 0: break
        s = cv2.blur(out * k[..., None], (5, 5)); c = cv2.blur(k, (5, 5))
        new = (c > 0) & (k == 0)
        out[new] = s[new] / c[new][:, None]; k[new] = 1
    return out.clip(0, 255).astype(np.uint8)


files = sorted(glob.glob(os.path.join(src_dir, "**", "*.png"), recursive=True))
for f in files:
    rel = os.path.relpath(f, src_dir); dst = os.path.join(out_dir, rel)
    if os.path.exists(dst): print("이미 있음", rel); continue
    im = np.asarray(Image.open(f).convert("RGBA")); h, w = im.shape[:2]; W, H = w * 2, h * 2
    rgb = bleed(im[..., :3], im[..., 3])
    R = np.asarray(up(Image.fromarray(rgb), W, H).convert("RGB"))
    A = np.asarray(up(Image.fromarray(im[..., 3]).convert("RGB"), W, H).convert("L")).copy()
    A[A <= 3] = 0; A[A >= 252] = 255
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.fromarray(np.dstack([R, A]), "RGBA").save(dst, optimize=True)
    print("저장", rel, "%dx%d" % (W, H))
print("DONE", len(files))
