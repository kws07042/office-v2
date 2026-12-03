"""새로 그린 입상에 마스터 얼굴(눈·코·입·안경)을 넣고, 경계만 가는 띠로 다시 그려 이음새를 없앤다.
1) 새 그림의 얼굴 위치를 마스터와 맞춤(눈 주변 템플릿 매칭, ±24px) — 그림 전체를 평행이동.
2) 얼굴 타원(설정 face_box를 넓힌 것) 안은 마스터 픽셀. --cut=x0,y0,x1,y1 사각형은 타원에서 뺀다(얼굴 앞 손 등).
3) 타원 경계 띠(안팎 각 14px)만 Anima 인페인트(lineart 0.7, 마스터 IP-Adapter, denoise 0.5)로 다시 그림.
사용: python face_graft_fixed.py <new_body.png> <master.png> <out.png> [--cut=...] [--seed=5] [--shift=dx,dy]
--shift: 위치 맞추기 결과 대신 이 이동값을 쓴다(같은 포즈의 표정들이 같은 위치에 얼굴을 받게). heroine_master_sprites/face_graft.py 복사본.
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, 'C:/Users/rhgks/Documents/Codex/office-v2/Source/tools/heroine_master_sprites')
import anima_face_inpaint as E
from heroine_cfg import CFG, FACE_BOX

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
body_p, master_p, out = Path(pos[0]), Path(pos[1]), Path(pos[2])
cuts = [tuple(int(v) for v in a[6:].split(",")) for a in sys.argv if a.startswith("--cut=")]
seed = int(next((a[7:] for a in sys.argv if a.startswith("--seed=")), 5))
if out.exists():
    sys.exit("이미 있음: %s" % out)
body = Image.open(body_p).convert("RGBA"); master = Image.open(master_p).convert("RGBA")
x0, y0, x1, y1 = FACE_BOX
# 1) 위치 맞추기
g = lambda im: cv2.cvtColor(np.asarray(Image.alpha_composite(Image.new("RGBA", im.size, E.GRAY), im).convert("RGB")), cv2.COLOR_RGB2GRAY)
tpl = g(master)[y0:y1, x0:x1]; R = 24
win = g(body)[y0 - R:y1 + R, x0 - R:x1 + R]
res = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED); _, score, _, loc = cv2.minMaxLoc(res)
dx, dy = loc[0] - R, loc[1] - R
_fs = next((a[8:] for a in sys.argv if a.startswith('--shift=')), None)
if _fs:
    dx, dy = [int(v) for v in _fs.split(',')]
if dx or dy:
    body = body.transform(body.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BICUBIC)
print("shift", dx, dy, "match", round(score, 3))
# 2) 얼굴 넣기
F = Image.new("L", body.size, 0); d = ImageDraw.Draw(F)
w, h = x1 - x0, y1 - y0
d.ellipse((x0 - w * 0.14, y0 - h * 0.06, x1 + w * 0.14, y1 + h * 0.18), fill=255)  # 위쪽은 앞머리에 걸리지 않게
if "--shape" in sys.argv:
    # 얼굴형까지 같게: 마스터와 몸 양쪽의 얼굴 피부(턱선·볼 윤곽 포함)를 합친 영역을 마스터 픽셀로.
    # 몸 얼굴이 더 넓어도 몸의 턱선이 남지 않게 합집합을 쓴다. 목은 턱 아래 cut 줄에서 자른다.
    cut_y = int(y1 + h * float(next((a[8:] for a in sys.argv if a.startswith("--chin=")), 0.38)))
    def skin(im):
        a = np.asarray(Image.alpha_composite(Image.new("RGBA", im.size, E.GRAY), im).convert("RGB")).astype(int)
        r, gg, b = a[..., 0], a[..., 1], a[..., 2]
        # 피부는 G-B 차이가 작다(금발 머리는 G-B가 커서 빠짐, 리아).
        s = ((r > 185) & (gg > 135) & (b > 115) & (r - b > 12) & (r - b < 95) & (r >= gg) & (gg - b < 30)).astype(np.uint8)
        s[cut_y:] = 0
        s = cv2.morphologyEx(s, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        n_, lab_ = cv2.connectedComponents(s)
        c_ = lab_[(y0 + y1) // 2, (x0 + x1) // 2]
        if c_ == 0:
            return np.zeros_like(s)
        comp_ = (lab_ == c_).astype(np.uint8)
        cnts, _ = cv2.findContours(comp_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        filled = np.zeros_like(comp_); cv2.drawContours(filled, cnts, -1, 1, -1)  # 눈·입 구멍 메움
        return filled
    sk = cv2.dilate(skin(master) | skin(body), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
    sk[cut_y + 8:] = 0
    F = Image.fromarray(np.maximum(np.asarray(F), sk * 255).astype(np.uint8)); d = ImageDraw.Draw(F)
    print("shape mask px", int(sk.sum()), "cut_y", cut_y)
for a_ in sys.argv:  # --add=x0,y0,x1,y1: 이 타원 영역도 마스터 픽셀로(예: 유진 머리핀 하나를 마스터 것으로)
    if a_.startswith("--add="):
        d.ellipse(tuple(int(v) for v in a_[6:].split(",")), fill=255)
for c in cuts:
    d.rectangle(c, fill=0)
Fs = F.filter(ImageFilter.GaussianBlur(3))
comp = Image.composite(master, body, Fs)
comp.putalpha(Image.composite(master.getchannel("A"), body.getchannel("A"), F))
# 3) 경계 띠 다시 그리기
fa = np.asarray(F)
ring = (cv2.dilate(fa, np.ones((29, 29), np.uint8)) > 127) & ~(cv2.erode(fa, np.ones((29, 29), np.uint8)) > 127)
for c in cuts:  # 잘라낸 사각형 경계도 띠에 포함
    rc = np.zeros_like(fa); cv2.rectangle(rc, (c[0], c[1]), (c[2], c[3]), 255, 28); ring |= (rc > 0) & (cv2.dilate(fa, np.ones((29, 29), np.uint8)) > 127)
ring_img = Image.fromarray((ring * 255).astype(np.uint8))
flat = Image.new("RGBA", body.size, E.GRAY); flat.alpha_composite(comp); flat = flat.convert("RGB")
bb = ring_img.getbbox(); cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
side = int(max(bb[2] - bb[0], bb[3] - bb[1]) * 1.25) // 16 * 16
bx, by = int(cx - side / 2), int(cy - side / 2); box = (bx, by, bx + side, by + side)
cn = E.upload("graft_crop.png", flat.crop(box).resize((1024, 1024), Image.LANCZOS))
mn = E.upload("graft_mask.png", ring_img.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 100 else 0).convert("RGB"))
prompt = ("masterpiece, best quality, safe, 1girl, solo, close-up face portrait, " + CFG["char"] +
          ", smooth matte skin, soft cheek and jawline, clean anime lineart, matte flat cel shading, plain grey background")
wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "4": {"class_type": "AnimaIPAdapterLoader", "inputs": {"ip_adapter_name": "anima-ria-ip-adapter.safetensors", "auto_download": False}},
    "5": {"class_type": "LoadImage", "inputs": {"image": CFG["ref"]}},
    "6": {"class_type": "AnimaIPAdapterApply", "inputs": {"model": ["1", 0], "ip_adapter": ["4", 0], "ref_image": ["5", 0], "strength": 0.5,
          "ref_image_size": 512, "siglip_layer": -1, "ip_cfg_scale": 4.0, "ip_cfg_separate": False, "gray_null": False, "use_lora": True}},
    "10": {"class_type": "LoadImage", "inputs": {"image": cn}},
    "11": {"class_type": "LoadImageMask", "inputs": {"image": mn, "channel": "red"}},
    "12": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
    "13": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
    "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["6", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": 0.7, "start_percent": 0.0, "end_percent": 0.9}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["11", 0]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
           "denoise": 0.5, "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
    "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
    "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/expr", "images": ["25", 0]}},
}
gen = E.run(wf).resize((side, side), Image.LANCZOS)
canvas = flat.copy(); canvas.paste(gen, (bx, by))
res = Image.composite(canvas, flat, ring_img.filter(ImageFilter.GaussianBlur(5))).convert("RGBA")
res.putalpha(comp.getchannel("A"))
out.parent.mkdir(parents=True, exist_ok=True)
res.save(out); print("saved", out.name)
