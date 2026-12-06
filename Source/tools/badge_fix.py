"""사원증 합성 티 줄이기: 카드(흰 판)는 그대로 두고, 카드 둘레의 네모난 자국(옛 그림을 사각형째 붙인 흔적·플라스틱 홀더 테두리)만
다시 그리고, 카드에 옅은 명암과 아래쪽 그림자를 넣어 옷 위에 매달린 것처럼 보이게 한다. 로컬 ComfyUI만 사용.
사용: python badge_fix.py <in_2048.png> <out.png> x0,y0,x1,y1(사원증 상자) "<둘레 옷 묘사>" [denoise=0.65] [seed=5] [--ring=34] [--line=0.5]
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, r"C:\Users\rhgks\Documents\Codex\office-v2\Source\tools\heroine_master_sprites")
import anima_face_inpaint as E

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(pos[0]), Path(pos[1])
bx = [int(v) for v in pos[2].split(",")]; desc = pos[3]
den = float(pos[4]) if len(pos) > 4 else 0.65
seed = int(pos[5]) if len(pos) > 5 else 5
ringw = int(next((a[7:] for a in sys.argv if a.startswith("--ring=")), 34))
line = float(next((a[7:] for a in sys.argv if a.startswith("--line=")), 0.5))
im = Image.open(src).convert("RGBA"); a = np.asarray(im).copy(); H, W = a.shape[:2]
rgb = a[..., :3].astype(np.int16)
# 1) 카드: 상자 안의 밝은 무채색 덩어리(구멍 메움)
x0, y0, x1, y1 = bx
sub = np.zeros((H, W), np.uint8)
bright = (rgb.min(-1) > 175) & ((rgb.max(-1) - rgb.min(-1)) < 70)
sub[y0 - 10:y1 + 10, x0 - 10:x1 + 10] = bright[y0 - 10:y1 + 10, x0 - 10:x1 + 10]
sub = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(sub)
k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
card = (lab == k).astype(np.uint8)
cnts, _ = cv2.findContours(card, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
card = np.zeros_like(card); cv2.drawContours(card, cnts, -1, 1, -1)
cx0, cy0, cw, ch = cv2.boundingRect(cnts[0] if len(cnts) == 1 else np.vstack(cnts))
card = cv2.dilate(card, np.ones((3, 3), np.uint8))  # 흰 판만(옛 홀더 테두리는 둘레 띠에서 지우고 아래에서 얇은 선을 새로 그림)
# 2) 둘레 띠(카드 위 클립·줄은 남김)
ring = (cv2.dilate(card, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ringw + 1, 2 * ringw + 1))) > 0) & (card == 0)
mid = cx0 + cw // 2
ring[: cy0 + 4, mid - 30: mid + 30] = False
ring &= a[..., 3] > 250
# 피부(팔·손)는 다시 그리지 않는다
R_, G_, B_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
skin = (R_ > 170) & (R_ - B_ > 35) & (R_ - G_ > 12) & (R_ - G_ < 90)
skin = cv2.dilate(skin.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
ring &= ~skin
print("card", (cx0, cy0, cw, ch), "ring px", int(ring.sum()))
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(im); flat = flat.convert("RGB")
# 카드를 먼저 주변 옷감으로 지워서(Telea) 모델이 카드를 보고 홀더·테두리를 이어 그리지 않게 한다
holew = int(next((a_[7:] for a_ in sys.argv if a_.startswith("--hole=")), 23))
hole = cv2.dilate(card, np.ones((holew, holew), np.uint8))  # 옛 홀더 테두리까지 덮어야 Telea가 테두리 색을 끌어오지 않음
flat = Image.fromarray(cv2.inpaint(np.asarray(flat), hole, 9, cv2.INPAINT_TELEA))
samp = ((ring > 0) | (hole > 0)).astype(np.uint8)
ys, xs = np.nonzero(ring); cxm, cym = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
side = int(max(xs.max() - xs.min(), ys.max() - ys.min()) * 1.6) // 16 * 16
bx0, by0 = int(cxm - side / 2), int(cym - side / 2); box = (bx0, by0, bx0 + side, by0 + side)
mimg = Image.fromarray((samp * 255).astype(np.uint8))
cn = E.upload("badge_crop.png", flat.crop(box).resize((1024, 1024), Image.LANCZOS))
mn = E.upload("badge_mask.png", mimg.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 100 else 0).convert("RGB"))
prompt = ("masterpiece, best quality, safe, close-up, " + desc +
          ", plain smooth opaque fabric, clean lineart, matte flat two-tone cel shading, soft even lighting")
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
    "11": {"class_type": "LoadImageMask", "inputs": {"image": mn, "channel": "red"}},
    "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
    "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": line, "start_percent": 0.0, "end_percent": 0.7}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["11", 0]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
           "denoise": den, "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
    "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
    "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/badge", "images": ["25", 0]}},
}
gen = E.run(wf).resize((side, side), Image.LANCZOS)
canvas = np.zeros((H, W, 3), np.float32)
canvas[by0:by0 + side, bx0:bx0 + side] = np.asarray(gen).astype(np.float32)
o = a[..., :3].astype(np.float32)
wr = cv2.GaussianBlur(ring.astype(np.float32), (0, 0), 1.5)[..., None] * (a[..., 3:4] > 250)
o = o * (1 - wr) + canvas * wr
# 3) 카드 아래·오른쪽 옅은 그림자(옷 위에 매달린 느낌)
sh = cv2.warpAffine(card.astype(np.float32), np.float32([[1, 0, 4], [0, 1, 7]]), (W, H))
sh = cv2.GaussianBlur(sh, (0, 0), 4) * (1 - card) * (a[..., 3] > 250)
o *= (1 - 0.22 * sh)[..., None]
# 4) 카드 명암: 위는 그대로, 아래로 갈수록 7% 어둡게(옷 그늘과 같은 방향)
yy = (np.arange(H)[:, None] - cy0) / max(ch, 1)
grad = 1 - 0.07 * np.clip(yy, 0, 1)
cm = cv2.GaussianBlur(card.astype(np.float32), (0, 0), 0.8)
o = o * (1 - cm[..., None]) + (o * grad[..., None]) * cm[..., None]
# 5) 카드 둘레에 다른 선과 같은 굵기의 얇은 짙은 선
edge = cv2.dilate(card, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) - card
ew = cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 0.7) * (a[..., 3] > 250)
ew[: cy0 + 2, mid - 14: mid + 14] = 0
o = o * (1 - 0.85 * ew[..., None]) + np.float32([52, 50, 60]) * 0.85 * ew[..., None]
res = a.copy(); res[..., :3] = np.clip(o, 0, 255).astype(np.uint8)
out.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray(res).save(out); print("saved", out.name)
