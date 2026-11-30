"""마스터 몸에 다른 포즈의 팔을 옮겨 붙이고, 그 부분만 Anima로 다시 그린다(시험).
1) 정렬된 제미나이 그림(gem_aligned.png)을 마스크 안에만 붙인다(RGB·알파 모두).
2) 마스크 영역을 잘라 lineart 0.85 + 마스터 IP-Adapter + 노이즈 마스크로 denoise 만큼 다시 그린다.
3) 다시 그린 것을 마스크(부드럽게) 안에만 합성. 마스크 밖은 마스터 픽셀 그대로.
사용: python pose_swap.py <master.png> <gem_aligned.png> <out_dir> <tag> <denoise> <rects_1024> [seeds...]
  rects_1024: "x0,y0,x1,y1,kind;..."  (1024x1536 미리보기 좌표, kind=r 사각형 / e 타원)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E
from heroine_cfg import CFG, WHO, EYES, MOUTH, CHEEKS, MOLE, FACE_BOX

master_p, gem_p, out, tag, den, rects = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], float(sys.argv[5]), sys.argv[6]
protect = [tuple(int(v) for v in a[10:].split(",")) for a in sys.argv[7:] if a.startswith("--protect=")]
seeds = [int(x) for x in sys.argv[7:] if x.isdigit()] or [11, 22]
out.mkdir(parents=True, exist_ok=True)
M = Image.open(master_p).convert("RGBA"); G = Image.open(gem_p).convert("RGBA")
k = M.width / 1024.0
mask = Image.new("L", M.size, 0); d = ImageDraw.Draw(mask)
for r in rects.split(";"):
    x0, y0, x1, y1, kind = r.split(",")
    b = [float(x0) * k, float(y0) * k, float(x1) * k, float(y1) * k]
    (d.rectangle if kind == "r" else d.ellipse)(b, fill=255)
soft = mask.filter(ImageFilter.GaussianBlur(10 * k))


def premul(im):
    a = np.asarray(im).astype(np.float32) / 255; a[..., :3] *= a[..., 3:4]; return a


def unpremul(a):
    al = a[..., 3:4]; rgb = np.where(al > 1e-4, a[..., :3] / np.maximum(al, 1e-4), 0)
    return Image.fromarray((np.dstack([rgb, al]).clip(0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


w = (np.asarray(soft).astype(np.float32) / 255)[..., None]
comp = unpremul(premul(G) * w + premul(M) * (1 - w))           # 1) 붙인 그림
# 윤곽(알파)은 섞지 않는다: 두 윤곽이 다르면 경계에 반투명 잔상이 생긴다. 마스크 안은 붙인 그림, 밖은 마스터 윤곽.
hard = np.asarray(mask.filter(ImageFilter.MaxFilter(9))) > 127
comp.putalpha(Image.fromarray(np.where(hard, np.asarray(G.getchannel("A")), np.asarray(M.getchannel("A"))).astype(np.uint8)))
comp.save(out / f"_{tag}_composite.png")
flat = Image.new("RGBA", M.size, E.GRAY); flat.alpha_composite(comp); flat = flat.convert("RGB")
# 2) 다시 그릴 영역 자르기(16 배수)
rd = mask
if "--redraw" in sys.argv:  # 다시 그릴 영역을 붙일 영역보다 좁게(예: 치마 아랫단은 붙인 픽셀 그대로)
    rd = Image.new("L", M.size, 0); dr = ImageDraw.Draw(rd)
    for r in sys.argv[sys.argv.index("--redraw") + 1].split(";"):
        a0, b0, a1, b1, kd = r.split(",")
        (dr.rectangle if kd == "r" else dr.ellipse)([float(a0) * k, float(b0) * k, float(a1) * k, float(b1) * k], fill=255)
bx = rd.getbbox(); pad = int(48 * k)  # 자르기는 다시 그릴 영역 기준
x0, y0 = max(0, bx[0] - pad), max(0, bx[1] - pad)
x1, y1 = min(M.width, bx[2] + pad), min(M.height, bx[3] + pad)
x1 = x0 + (x1 - x0) // 16 * 16; y1 = y0 + (y1 - y0) // 16 * 16
crop = flat.crop((x0, y0, x1, y1))
cw, ch = crop.size; sc = min(1.0, (1.3e6 / (cw * ch)) ** 0.5)            # 약 1.3MP 이내로
tw, th = int(cw * sc) // 16 * 16, int(ch * sc) // 16 * 16
cn = E.upload("swap_crop.png", crop.resize((tw, th), Image.LANCZOS))
nm = rd.filter(ImageFilter.MaxFilter(9)).crop((x0, y0, x1, y1)).resize((tw, th), Image.LANCZOS).point(lambda v: 255 if v > 64 else 0)
mn = E.upload("swap_mask.png", nm.convert("RGB"))
PROMPT = (E.BASE.replace("close-up face portrait, beautiful detailed face, detailed eyes, ", "upper body, ") + E.SEOYUN + ", " + CFG["outfit"] +
          ", " + (sys.argv[sys.argv.index("--pose-text") + 1] if "--pose-text" in sys.argv else "arms crossed under chest") + ", detailed hands with five fingers")


def wf(seed):
    return {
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
        "14": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["6", 0], "model_patch": ["13", 0], "image": ["12", 0], "strength": 0.85, "start_percent": 0.0, "end_percent": 1.0}},
        "20": {"class_type": "CLIPTextEncode", "inputs": {"text": PROMPT, "clip": ["2", 0]}},
        "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
        "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
        "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["11", 0]}},
        "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
               "denoise": den, "model": ["14", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
        "25": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["24", 0], "vae": ["3", 0], "tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 8}},
        "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/swap", "images": ["25", 0]}},
    }


for seed in seeds:
    op = out / f"{WHO}_office_{tag}_neutral_d{den:.2f}_s{seed}.png"
    if op.exists():
        print("건너뜀:", op.name); continue
    gen = E.run(wf(seed)).resize((x1 - x0, y1 - y0), Image.LANCZOS)
    canvas = flat.copy(); canvas.paste(gen, (x0, y0))
    res = Image.composite(canvas, flat, soft if rd is mask else rd.filter(ImageFilter.GaussianBlur(10 * k)))
    for pb in protect:  # 사원증 등: 붙인 그림 픽셀 그대로
        pm = Image.new("L", res.size, 0); ImageDraw.Draw(pm).rectangle(pb, fill=255)
        res = Image.composite(flat, res, pm.filter(ImageFilter.GaussianBlur(2)))
    res = res.convert("RGBA")
    res.putalpha(comp.getchannel("A"))
    res.save(op); print("저장:", op.name, "crop", (x0, y0, x1, y1), "gen", (tw, th))
