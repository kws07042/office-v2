"""1280x720 배경·CG·이벤트 컷을 1920x1080으로 키운다(로컬 ComfyUI RealESRGAN anime x4 -> Lanczos 축소).
입력 폴더 구조와 파일명을 그대로 출력 폴더에 만든다. 이미 있는 출력은 건너뛴다(덮어쓰지 않음). 외부 서비스 없음.
사용: python upscale_bg_1080p.py <in_dir> <out_dir> [--limit=N] [--quality=93]
"""
import io, json, os, sys, time, urllib.parse, urllib.request, uuid
from PIL import Image

HOST = "http://127.0.0.1:8188"
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, dst = pos[0], pos[1]
limit = int(next((a[8:] for a in sys.argv if a.startswith("--limit=")), 0))
quality = int(next((a[10:] for a in sys.argv if a.startswith("--quality=")), 93))
W, H = 1920, 1080


def http(path, data=None, headers=None):
    req = urllib.request.Request(HOST + path, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read()


def upload(name, img):
    buf = io.BytesIO(); img.save(buf, "PNG")
    b = uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n" % (b, name)).encode()
            + buf.getvalue() + ("\r\n--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--%s--\r\n" % (b, b)).encode())
    return json.loads(http("/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b}))["name"]


def upscale(img):
    name = upload("upscale_in.png", img)
    wf = {
        "1": {"class_type": "LoadImage", "inputs": {"image": name}},
        "2": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x4plus_anime_6B.pth"}},
        "3": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["2", 0], "image": ["1", 0]}},
        "4": {"class_type": "SaveImage", "inputs": {"filename_prefix": "upscale_1080p/out", "images": ["3", 0]}},
    }
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(http("/history/" + pid))
        if pid in h:
            break
        time.sleep(0.5)
    if h[pid].get("status", {}).get("status_str") == "error":
        raise RuntimeError(json.dumps(h[pid]["status"])[:800])
    o = h[pid]["outputs"]["4"]["images"][0]
    q = urllib.parse.urlencode({"filename": o["filename"], "subfolder": o.get("subfolder", ""), "type": o["type"]})
    return Image.open(io.BytesIO(http("/view?" + q))).convert("RGB")


files = []
for root, _, names in os.walk(src):
    for n in sorted(names):
        if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            files.append(os.path.relpath(os.path.join(root, n), src))
files.sort()
done = 0
for rel in files:
    out = os.path.join(dst, rel)
    if os.path.exists(out):
        continue
    im = Image.open(os.path.join(src, rel)).convert("RGB")
    if im.size != (1280, 720):
        print("건너뜀(크기 %s): %s" % (im.size, rel)); continue
    big = upscale(im).resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    ext = rel.lower().rsplit(".", 1)[1]
    if ext in ("jpg", "jpeg"):
        big.save(out, "JPEG", quality=quality, subsampling=0, optimize=True)
    elif ext == "webp":
        big.save(out, "WEBP", quality=quality, method=6)
    else:
        big.save(out, "PNG", optimize=True)
    done += 1
    print("%d/%d %s" % (done, len(files), rel), flush=True)
    if limit and done >= limit:
        break
print("끝: %d장" % done)
