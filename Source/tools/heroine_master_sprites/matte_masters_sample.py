"""저광택(무광) 마스터 시안. 로컬 ComfyUI만 사용, work/matte_masters 에만 쓴다.
M_anima: Anima + lineart 0.65, denoise 0.72, 무광 문구
M_illus: Illustrious XL img2img denoise 0.55, 광택을 네거티브로
"""
import json, sys
from pathlib import Path
from PIL import Image
ROOT = Path(r"C:/Users/rhgks/Documents/Codex/office-v2")
sys.path.insert(0, str(ROOT / "Source/tools/heroine_master_sprites"))
import anima_face_inpaint as E
from heroine_cfg import DEFAULT

OUT = ROOT / "CharacterArt/candidates/heroine-office-master-v001/work/matte_masters"; OUT.mkdir(parents=True, exist_ok=True)
MATTE = ("matte flat colors, two-tone hard-edged cel shading, no glossy highlights, no shine, no specular reflections, "
         "matte skin, matte hair with few simple highlights, clean even-weight outlines, traditional anime key visual style")
EXTRA = {"seoyun": "small mole under her left eye, no earrings", "jihyun": "no earrings", "ria": "", "yujin": ""}
NEG = ("glossy, shiny skin, oily skin, specular highlights, shiny hair, glossy lips, wet look, latex, 3d, realistic, photo, "
       "lowres, bad anatomy, bad hands, extra fingers, missing fingers, text, watermark, worst quality, low quality, child, nsfw")


def wf_anima(img, prompt, seed):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "10": {"class_type": "LoadImage", "inputs": {"image": img}},
        "11": {"class_type": "AIO_Preprocessor", "inputs": {"image": ["10", 0], "preprocessor": "AnimeLineArtPreprocessor", "resolution": 1024}},
        "12": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-lineart-1.safetensors"}},
        "13": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["1", 0], "model_patch": ["12", 0], "image": ["11", 0], "strength": 0.65, "start_percent": 0.0, "end_percent": 0.85}},
        "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
        "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
        "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 0.72,
               "model": ["13", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["22", 0]}},
        "25": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["24", 0], "vae": ["3", 0], "tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 8}},
        "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/matte_anima", "images": ["25", 0]}},
    }


def wf_xl(img, prompt, seed):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "Illustrious-XL-v1.0.safetensors"}},
        "10": {"class_type": "LoadImage", "inputs": {"image": img}},
        "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "21": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["1", 1]}},
        "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["1", 2]}},
        "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 26, "cfg": 6.0, "sampler_name": "euler_ancestral", "scheduler": "normal", "denoise": 0.55,
               "model": ["1", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["22", 0]}},
        "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["1", 2]}},
        "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/matte_xl", "images": ["25", 0]}},
    }


for h in ["seoyun", "jihyun", "ria", "yujin"]:
    c = dict(DEFAULT)
    if h != "seoyun":
        c.update(json.loads((ROOT / "Source/tools/heroine_master_sprites/configs" / f"{h}.json").read_text(encoding="utf-8")))
    m = Image.open(ROOT / c["master"]).convert("RGBA")
    flat = Image.new("RGBA", m.size, (128, 128, 128, 255)); flat.alpha_composite(m)
    na = E.upload(f"matte_{h}_a.png", flat.convert("RGB").resize((1024, 1536), Image.LANCZOS))
    nx = E.upload(f"matte_{h}_x.png", flat.convert("RGB").resize((832, 1248), Image.LANCZOS))
    desc = c["char"] + ", " + c["outfit"] + (", " + EXTRA[h] if EXTRA[h] else "")
    for seed in (7, 8):
        op = OUT / f"{h}_M_anima_s{seed}.png"
        if not op.exists():
            p = "masterpiece, best quality, safe, 1girl, solo, adult woman, full body standing character sprite, plain flat grey background, " + desc + ", " + MATTE
            E.run(wf_anima(na, p, seed)).save(op); print("saved", op.name, flush=True)
        op = OUT / f"{h}_M_illus_s{seed}.png"
        if not op.exists():
            p = "1girl, solo, adult woman, full body, standing, simple grey background, " + desc + ", " + MATTE + ", anime visual novel sprite, masterpiece, best quality, very aesthetic"
            E.run(wf_xl(nx, p, seed)).save(op); print("saved", op.name, flush=True)
