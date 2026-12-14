"""처음부터 새로 그리기(2026-12-14): 기존 입상을 쓰지 않고 글(태그)만으로 전신 입상을 그린다.
네 명 모두 같은 그림체 접두어·같은 부정 태그·같은 설정(모델·단계·CFG·해상도)을 써서 그림체를 맞춘다.
인물별로 다른 것은 외모·의상·표정·자세 태그뿐이다.
사용: python -I -X utf8 fresh.py <이름> <out_prefix> [--seed=1] [--steps=30] [--cfg=4] [--w=832] [--h=1248]
결과: <out_prefix>.png (흰 배경, 누끼 전 초안)
"""
import io, json, sys, time, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image

SERVER = "127.0.0.1:8188"
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
who, pre = pos[0], pos[1]
if Path(pre + ".png").exists():
    sys.exit("이미 있음: " + pre + ".png")

STYLE = ("masterpiece, best quality, newest, safe, 1girl, solo, full body, standing, contrapposto, feet together, looking at viewer, "
         "mature female, adult woman, office lady, beautiful detailed eyes, "
         "{who}, "
         "white background, simple background, "
         "official art, visual novel character sprite, galgame, detailed coloring, soft gradient shading, soft lighting, "
         "smooth fabric, clean crisp lineart, consistent line weight, glossy hair highlights, "
         "highly detailed eyes, detailed hands, five fingers, well-drawn hands")
NEG = ("worst quality, low quality, lowres, blurry, jpeg artifacts, bad anatomy, bad proportions, "
       "bad hands, extra fingers, missing fingers, fused fingers, extra digits, extra arms, extra legs, extra limbs, "
       "deformed, mutated, child, loli, chibi, petite, flat chest, "
       "text, watermark, signature, logo, multiple views, cropped, out of frame, feet out of frame, head out of frame, "
       "background objects, floor, scenery, earrings, necklace, ring, {neg}")
CH = {
    "ria": ("28 years old, slender, long hair, blonde hair, light honey blonde hair, high ponytail, voluminous wavy ponytail, blue scrunchie, "
            "blunt bangs, hair strands framing face, blue eyes, bright friendly smile, closed mouth smile, cheerful, "
            "waving, one hand raised, other arm relaxed at side, "
            "white collared shirt, sleeves rolled up to elbow, navy blue lanyard, white id card holder, "
            "black high-waist pencil skirt, black pantyhose, black high heels",
            "grey hair, silver hair, white hair, open mouth, teeth"),
    "jihyun": ("30 years old, tall, very long hair, crimson hair, dark red hair, straight hair falling down back, slightly wavy hair ends, "
               "side-swept bangs, side part, reddish brown eyes, sharp eyes, eyeliner, confident smile, smug, "
               "hand on own hip, other hand touching own chin, "
               "black blazer, open blazer, burgundy collared shirt, navy blue lanyard, white id card holder, "
               "black belt, black pencil skirt, dark brown pantyhose, black high heels",
               "red eyes, blunt bangs, puffy hair, shy"),
    "seoyun": ("32 years old, curvy, long hair, black hair with dark purple tint, dark plum hair, wavy hair, side part, "
               "half-closed eyes, bedroom eyes, blue-grey eyes, mole under eye, teasing smile, relaxed, "
               "one hand touching own hair, other hand at side, "
               "pale lavender collared shirt, top button undone, sleeves rolled up, navy blue lanyard, white id card holder, "
               "black belt, black high-waist pencil skirt, side slit, garter straps, black lace-trimmed thighhighs, black high heels",
               "purple shirt, violet eyes, purple eyes, lace bra, cleavage cutout"),
    "yujin": ("27 years old, short hair, bob cut, silver grey hair, ash grey hair, straight hair, side-swept bangs, gold hairclip, "
              "round glasses, thin metal frame glasses, amber eyes, gentle shy smile, light blush, "
              "hand on own chest, other arm relaxed at side, "
              "cream cable knit cardigan, open cardigan, long sleeves, white collared shirt, navy blue lanyard, white id card holder, "
              "dark brown pencil skirt, black pantyhose, black high heels",
              "white hair, thick glasses frame, pink glasses, hair ribbon"),
}
tags, neg = CH[who]
prompt = STYLE.replace("{who}", tags); negp = NEG.replace("{neg}", neg)
seed = int(opt.get("seed", 1)); steps = int(opt.get("steps", 30)); cfg = float(opt.get("cfg", 4))
W, H = int(opt.get("w", 832)), int(opt.get("h", 1248))


def http(path, data=None, headers=None):
    req = urllib.request.Request("http://%s%s" % (SERVER, path), data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return r.read()


def run(wf):
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf, "client_id": "fresh"}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(http("/history/%s" % pid))
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(json.dumps(st)[:1500])
            if st.get("completed") or st.get("status_str") == "success":
                outs = h[pid]["outputs"]; break
        time.sleep(0.5)
    for nid, o in outs.items():
        for i in o.get("images", []):
            q = urllib.parse.urlencode({"filename": i["filename"], "subfolder": i.get("subfolder", ""), "type": i["type"]})
            return Image.open(io.BytesIO(http("/view?" + q)))


wf = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": opt.get("unet", "anima-aesthetic-v1.1.safetensors"), "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    "10": {"class_type": "EmptyImage", "inputs": {"width": W, "height": H, "batch_size": 1, "color": 0xFFFFFF}},
    "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
    "21": {"class_type": "CLIPTextEncode", "inputs": {"text": negp, "clip": ["2", 0]}},
    "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
    "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": steps, "cfg": cfg, "sampler_name": opt.get("sampler", "euler"),
                                                "scheduler": "simple", "denoise": 1.0, "model": ["1", 0], "positive": ["20", 0],
                                                "negative": ["21", 0], "latent_image": ["22", 0]}},
    "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
    "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "fresh/" + who, "images": ["25", 0]}},
}
img = run(wf)
Path(pre).parent.mkdir(parents=True, exist_ok=True)
img.convert("RGB").save(pre + ".png")
print("saved", pre + ".png", who, "seed", seed)
