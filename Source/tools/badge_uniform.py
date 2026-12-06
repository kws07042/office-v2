"""사원증 규격 통일: 지금 그려진 카드(와 그림자)를 지우고, 모든 포즈에 같은 크기·같은 비율의 세로형 카드를 같은 글씨 크기로 그린다.
생성 모델 없음. 글씨는 저장소 글꼴(Pretendard, OFL)을 4배 크기로 그려 줄임.
사용: python badge_uniform.py <in_2048.png> <out.png> <cx,top> <지금 카드 상자 x0,y0,x1,y1> "<줄1|줄2>" --font=<otf> [--size=118x150] [--pt=26]
  cx,top: 새 카드 위쪽 가운데(목줄 고리가 닿는 곳). 지금 카드 상자: 지난번에 그린 카드의 바깥 사각형(카드·테두리·그림자를 지움).
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
src, out = Path(pos[0]), Path(pos[1])
CX, TOP = [int(v) for v in pos[2].split(",")]
bx0, by0, bx1, by1 = [int(v) for v in pos[3].split(",")]
lines = pos[4].split("|")
CW, CH = [int(v) for v in opt.get("size", "118x150").split("x")]
PT = int(opt.get("pt", 26)); FONT = opt["font"]
RAD, LW = 12, 4
im = Image.open(src).convert("RGBA"); a = np.asarray(im).copy(); H, W = a.shape[:2]
rgb = a[..., :3].astype(np.int16)

# 1) 지금 카드 자리: 찾을 상자 = 지금 카드의 바깥 사각형(기울어진 카드는 --poly=x,y;x,y;... 네 꼭짓점)
old = np.zeros((H, W), np.uint8)
if "poly" in opt:
    pts = np.array([[float(v) for v in q.split(",")] for q in opt["poly"].split(";")], np.int32)
    cv2.fillConvexPoly(old, pts, 1)
else:
    old[by0:by1, bx0:bx1] = 1
old = cv2.dilate(old, np.ones((7, 7), np.uint8))                      # 테두리선·안티에일리어싱
shadow = cv2.warpAffine(old, np.float32([[1, 0, 6], [0, 1, 10]]), (W, H))
erase = ((old | cv2.dilate(shadow, np.ones((9, 9), np.uint8))) > 0) & (a[..., 3] > 250)
print("erase px", int(erase.sum()))

# 2) 새 카드 자리
X0, Y0 = CX - CW // 2, TOP; X1, Y1 = X0 + CW, Y0 + CH
def rrect(x0, y0, x1, y1, r):
    s = 4; m = np.zeros(((y1 - y0) * s, (x1 - x0) * s), np.uint8)
    cv2.rectangle(m, (r * s, 0), ((x1 - x0 - r) * s, (y1 - y0) * s), 255, -1)
    cv2.rectangle(m, (0, r * s), ((x1 - x0) * s, (y1 - y0 - r) * s), 255, -1)
    for px, py in [(r, r), (x1 - x0 - r, r), (r, y1 - y0 - r), (x1 - x0 - r, y1 - y0 - r)]:
        cv2.circle(m, (px * s, py * s), r * s, 255, -1)
    m = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    full = np.zeros((H, W), np.float32); full[y0:y1, x0:x1] = m; return full
outer = rrect(X0, Y0, X1, Y1, RAD)

# 3) 지울 곳 메우기
#    - 옛 카드 바깥(옛 그림자 자리): --orig 원본(옛 카드를 그리기 전) 픽셀로 되돌림, 없으면 Telea
#    - 옛 카드 안쪽 중 새 카드 밖: 카드를 모두 지운(Telea) 그림을 바탕으로, --heal="옷 묘사"가 있으면
#      로컬 ComfyUI로 그 띠만 옷감으로 다시 그림(모델은 카드를 보지 않으므로 홀더를 그려 넣지 않음)
core = np.zeros((H, W), np.uint8)
if "poly" in opt:
    cv2.fillConvexPoly(core, pts, 1)
else:
    core[by0:by1, bx0:bx1] = 1
core = cv2.dilate(core, np.ones((5, 5), np.uint8)) > 0
newc = cv2.dilate((outer > 0.01).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
rz = erase & ~core
if "orig" in opt:
    org = np.asarray(Image.open(opt["orig"]).convert("RGBA"))
    a[..., :3][rz] = org[..., :3][rz]
else:
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), rz.astype(np.uint8), 9, cv2.INPAINT_TELEA)
nocard = cv2.inpaint(np.ascontiguousarray(a[..., :3]), core.astype(np.uint8), 9, cv2.INPAINT_TELEA)
fillz = (core & ~newc & (a[..., 3] > 250)).astype(np.uint8)
a[..., :3][fillz > 0] = nocard[fillz > 0]
if "heal" in opt and fillz.sum() > 0:
    sys.path.insert(0, r"C:\Users\rhgks\Documents\Codex\office-v2\Source\tools\heroine_master_sprites")
    import anima_face_inpaint as E
    al = a[..., 3:4].astype(np.float32) / 255
    flat = (nocard.astype(np.float32) * al + np.float32(E.GRAY[:3]) * (1 - al)).astype(np.uint8)
    ys, xs = np.nonzero(fillz)
    side = int(max(xs.max() - xs.min(), ys.max() - ys.min(), 200) * 1.8) // 16 * 16
    q0, r0 = (xs.min() + xs.max()) // 2 - side // 2, (ys.min() + ys.max()) // 2 - side // 2
    box = (q0, r0, q0 + side, r0 + side)
    samp = (cv2.dilate(fillz, np.ones((7, 7), np.uint8)) | core.astype(np.uint8)) * 255
    cn = E.upload("bu_crop.png", Image.fromarray(flat).crop(box).resize((1024, 1024), Image.LANCZOS))
    mn = E.upload("bu_mask.png", Image.fromarray(samp.astype(np.uint8)).crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 100 else 0).convert("RGB"))
    prompt = "masterpiece, best quality, safe, close-up, " + opt["heal"] + ", plain smooth opaque fabric, clean lineart, matte flat two-tone cel shading"
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
        "11": {"class_type": "LoadImageMask", "inputs": {"image": mn, "channel": "red"}},
        "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
        "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
        "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": float(opt.get("line", 0.4)), "start_percent": 0.0, "end_percent": 0.7}},
        "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
        "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
        "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["11", 0]}},
        "24": {"class_type": "KSampler", "inputs": {"seed": int(opt.get("seed", 5)), "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
               "denoise": float(opt.get("den", 0.6)), "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
        "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
        "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/badge_uni", "images": ["25", 0]}},
    }
    gen = np.asarray(E.run(wf).resize((side, side), Image.LANCZOS)).astype(np.float32)
    canvas = np.zeros((H, W, 3), np.float32); canvas[r0:r0 + side, q0:q0 + side] = gen
    wz = cv2.GaussianBlur(fillz.astype(np.float32), (0, 0), 1.2)[..., None] * (a[..., 3:4] > 250)
    a[..., :3] = np.clip(a[..., :3] * (1 - wz) + canvas * wz, 0, 255).astype(np.uint8)
    print("healed px", int(fillz.sum()))
o = a[..., :3].astype(np.float32)
body = a[..., 3] > 250

# 4) 그림자 → 테두리 → 흰 판(옅은 세로 명암) → 파란 띠 → 슬롯 → 이름
sh = cv2.warpAffine(outer, np.float32([[1, 0, 4], [0, 1, 7]]), (W, H))
sh = cv2.GaussianBlur(sh, (0, 0), 4.5) * (1 - outer) * body
o *= (1 - 0.25 * sh)[..., None]
o = o * (1 - outer[..., None]) + np.float32([50, 48, 58]) * outer[..., None]
inner = rrect(X0 + LW, Y0 + LW, X1 - LW, Y1 - LW, RAD - LW)
yy = np.clip((np.arange(H)[:, None] - Y0) / CH, 0, 1)
card_col = np.stack([248 - 14 * yy, 249 - 13 * yy, 252 - 10 * yy], -1) * np.ones((1, W, 1), np.float32)
o = o * (1 - inner[..., None]) + card_col * inner[..., None]
slot_y = Y0 + LW + 8; sw = int(CW * 0.22)
bar_h = int(CH * 0.12); bar_y = slot_y + 11
bar = rrect(X0 + LW + 7, bar_y, X1 - LW - 7, bar_y + bar_h, 2)
o = o * (1 - bar[..., None]) + np.float32([150, 196, 238]) * bar[..., None]
slot = rrect(CX - sw // 2, slot_y, CX + sw // 2, slot_y + 6, 3)
o = o * (1 - slot[..., None]) + np.float32([45, 45, 55]) * slot[..., None]
# 이름(4배로 그려 줄임), 두 줄 가운데 정렬, 아래 옅은 밑줄
S = 4; font = ImageFont.truetype(FONT, PT * S)
tw, th = CW * S, (Y1 - LW - 8 - (bar_y + bar_h + 6)) * S
timg = Image.new("L", (tw, th), 0); d = ImageDraw.Draw(timg)
lh = int(PT * S * 1.18); total = lh * len(lines) + int(PT * S * 0.9)
y = (th - total) // 2
for ln in lines:
    w_ = d.textlength(ln, font=font)
    d.text(((tw - w_) / 2, y), ln, font=font, fill=255, stroke_width=S, stroke_fill=255); y += lh
ul_y = y + int(PT * S * 0.55)
d.line([(tw * 0.22, ul_y), (tw * 0.78, ul_y)], fill=90, width=S * 2)
t = np.asarray(timg.resize((CW, th // S), Image.LANCZOS)).astype(np.float32) / 255
tm = np.zeros((H, W), np.float32); ty = bar_y + bar_h + 6
tm[ty:ty + t.shape[0], X0:X1] = t
tm *= inner
o = o * (1 - tm[..., None]) + np.float32([28, 46, 128]) * tm[..., None]

res = a.copy(); res[..., :3] = np.clip(o, 0, 255).astype(np.uint8)
res[..., 3] = np.maximum(res[..., 3], (outer * 255).astype(np.uint8))
out.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray(res).save(out); print("saved", out, "card", (X0, Y0, X1, Y1))
