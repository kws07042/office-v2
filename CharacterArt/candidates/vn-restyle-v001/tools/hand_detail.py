"""손 세부 살리기(윤곽·옷·머리는 그대로, 손 살색 부분만 다시 그림, 2026-12-15).
hand_redraw.py는 네모 상자를 통째로 다시 그려 옷 색·머리카락까지 바뀌었다. 이 도구는
1) --box 안에서 살색(손톱 포함)을 찾아 조금 넓힌 마스크를 만들고,
2) 손 주변을 1024로 키워 그 마스크 안만 약하게(기본 0.4) 다시 그린 뒤,
3) 원래 크기로 줄여 마스크 안에만, 경계를 부드럽게 섞어 넣는다.
   - 투명도는 원본 그대로. 반투명 외곽 픽셀의 색도 원본 그대로.
   - 살색 평균 밝기·색은 원본 살색에 맞춘다(명암 결은 새 그림).
사용: python -I -X utf8 hand_detail.py <in.png> <out.png> --box=x0,y0,x1,y1 "<태그>" [--den=0.4] [--seed=1] [--grow=10] [--pad=60]
     --exclude=x0,y0,x1,y1 (여러 번) : 살색이지만 손이 아닌 곳(얼굴·목 등)을 마스크에서 뺀다.
     --vmin=225 : 그늘진 목처럼 손보다 어두운 살색을 빼고 싶을 때 밝기 하한을 올린다.
     --poly=x,y;x,y;... : 살색으로 가를 수 없는 손은 다각형으로 직접 지정한다(전체 그림 좌표).
     --preblur=11 : 다시 그리기 전에 마스크 안 원본 선을 중간값 흐림으로 지운다(옛 손가락 잔상 방지).
     --maskonly=1 : 다시 그리지 않고 마스크 겹친 미리보기만 <out.png>에 저장한다.
     --model=anima-turbo-v1.1.safetensors --steps=10 --cfg=1 : 터보 모델(빠름, 다른 그림결)
강도: 결만 살릴 때 0.4, 손가락이 붙거나 구조가 틀린 손을 고칠 때 0.6(씨앗 여러 개 중 고름). 0.75는 손가락이 새로 생김.
"""
import io, json, sys, time, uuid, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image

SERVER = "127.0.0.1:8188"
args = sys.argv[1:]
pos = [a for a in args if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
excl = [tuple(int(v) for v in a.split("=", 1)[1].split(",")) for a in args if a.startswith("--exclude=")]
src, dst, tags = pos
den = float(opt.get("den", 0.4)); seed = int(opt.get("seed", 1))
grow = int(opt.get("grow", 10)); pad = int(opt.get("pad", 60)); vmin = int(opt.get("vmin", 150))
model = opt.get("model", "anima-aesthetic-v1.1.safetensors"); steps = int(opt.get("steps", 30)); cfg = float(opt.get("cfg", 4.0))
bx0, by0, bx1, by1 = (int(v) for v in opt["box"].split(","))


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
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "handd"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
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


F = np.array(Image.open(src).convert("RGBA"))
H, W = F.shape[:2]
# 정사각형 자르기(상자 + 여백)
cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
r = max(bx1 - bx0, by1 - by0) // 2 + pad
x0, y0, x1, y1 = max(cx - r, 0), max(cy - r, 0), min(cx + r, W), min(cy + r, H)
crop = F[y0:y1, x0:x1].astype(np.float32)
al = crop[..., 3]
# 살색 마스크(상자 안)
hsv = cv2.cvtColor(crop[..., :3].astype(np.uint8), cv2.COLOR_RGB2HSV)
hh, ss, vv = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
skin = (((hh <= 18) | (hh >= 165)) & (ss > 18) & (ss < 150) & (vv > vmin) & (al > 128)).astype(np.uint8)
box = np.zeros_like(skin); box[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] = 1
for ex in excl:
    box[max(ex[1] - y0, 0):max(ex[3] - y0, 0), max(ex[0] - x0, 0):max(ex[2] - x0, 0)] = 0
skin = cv2.morphologyEx(skin * box, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(skin)
keep = np.zeros_like(skin)
for i in range(1, n):
    if st[i, 4] >= 150: keep[lab == i] = 1
skin = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
if "poly" in opt:  # 살색으로 손을 가를 수 없을 때(목·허벅지와 붙은 손) 직접 그린 다각형을 쓴다
    pts = np.array([[int(v) for v in p.split(",")] for p in opt["poly"].split(";")], np.int32) - [x0, y0]
    pm = np.zeros_like(skin); cv2.fillPoly(pm, [pts], 1)
    hs = (((hh <= 18) | (hh >= 165)) & (ss > 18) & (ss < 150) & (al > 128)).astype(np.uint8) * pm
    skin = hs if hs.sum() > 0.4 * pm.sum() else pm  # 색 맞춤용(손 살색)
    box = np.ones_like(skin)
    mask = cv2.dilate(pm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)))
else:
    mask = cv2.dilate(skin, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1))) * box
print("손 마스크 픽셀", int(mask.sum()), "자르기", (x0, y0, x1, y1))
if "maskonly" in opt:  # 마스크만 원본 위에 빨갛게 겹쳐 저장하고 끝
    c = crop[..., :3] * (1 - 0.45 * mask[..., None]) + np.array([255, 0, 0]) * 0.45 * mask[..., None]
    Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(dst)
    sys.exit(0)
# 투명한 곳은 가까운 색으로 채워 모델에 보여준다
known = (al >= 200).astype(np.uint8)
_, labels = cv2.distanceTransformWithLabels(1 - known, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ky, kx = np.nonzero(known)
lut = np.zeros((labels.max() + 1, 3), np.float32)
lut[labels[ky, kx]] = crop[ky, kx, :3]
fill = np.where(known[..., None] > 0, crop[..., :3], lut[labels])
if "preblur" in opt:  # 원본 손의 선(잘못된 손가락 윤곽)을 미리 지워, 다시 그린 뒤 잔상으로 남지 않게 한다
    k = int(opt["preblur"]) | 1
    med = cv2.medianBlur(fill.clip(0, 255).astype(np.uint8), k).astype(np.float32)
    mb = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2)[..., None]
    fill = med * mb + fill * (1 - mb)
S = 1024
big = Image.fromarray(fill.clip(0, 255).astype(np.uint8)).resize((S, S), Image.LANCZOS).convert("RGBA")
mbig = cv2.resize(cv2.dilate(mask, np.ones((5, 5), np.uint8)) * 255, (S, S), interpolation=cv2.INTER_NEAREST)
big.putalpha(Image.fromarray(255 - mbig))
nm = upload("handd_%s.png" % uuid.uuid4().hex[:6], big)
prompt = ("masterpiece, best quality, newest, safe, " + tags + ", detailed hand, well-defined fingers, fingernails, knuckles, anime coloring, clean lineart")
neg = "worst quality, low quality, blurry, jpeg artifacts, text, watermark, extra fingers, fused fingers, missing fingers, deformed hand, bad anatomy, ring, jewelry, lace, bra, underwear, blurry lines"
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": model, "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "LoadImage", "inputs": {"image": nm}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["10", 1]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": steps, "cfg": cfg, "sampler_name": "euler", "scheduler": "simple",
                                                "denoise": den, "model": ["1", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
    "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
    "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "handd/img", "images": ["25", 0]}},
}
res = np.asarray(run(wf).convert("RGB").resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32)
# 살색 평균·표준편차를 원본 살색에 맞춤(Lab)
def lab(rgb): return cv2.cvtColor((rgb / 255).astype(np.float32), cv2.COLOR_RGB2LAB)
sk = (skin > 0) & (al >= 250)
Lo, Ln = lab(crop[..., :3]), lab(res)
for c in range(3):
    mo, so = Lo[..., c][sk].mean(), Lo[..., c][sk].std()
    mn, sn = Ln[..., c][sk].mean(), max(Ln[..., c][sk].std(), 1e-3)
    k = float(np.clip(so / sn, 0.8, 1.25))
    Ln[..., c] = (Ln[..., c] - mn) * k + mo
res = np.clip(cv2.cvtColor(Ln, cv2.COLOR_LAB2RGB) * 255, 0, 255)
# 마스크 안쪽으로만 부드럽게 섞기, 반투명 외곽은 원본 색 유지
m = mask.astype(np.float32)
soft = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (0, 0), 3) * m
soft *= np.clip((al - 200) / 50, 0, 1)
out = F.copy()
out[y0:y1, x0:x1, :3] = (res * soft[..., None] + crop[..., :3] * (1 - soft[..., None])).round().clip(0, 255).astype(np.uint8)
Image.fromarray(out, "RGBA").save(dst)
cv2.imwrite(dst[:-4] + "_mask.png", (mask * 255).astype(np.uint8))
print("저장", dst)
