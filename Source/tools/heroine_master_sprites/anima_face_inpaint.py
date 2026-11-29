"""마스터에서 표정만 바꾸기(시험).
마스터 얼굴을 1024로 잘라 눈·눈썹·입만 마스크 -> Anima 인페인트(LLLite inpainting + 노이즈 마스크) -> 마스크 부분만 원본에 합성.
마스크 밖(매력점·귀·머리·몸)은 마스터 픽셀 그대로. 로컬 ComfyUI만 사용, out 폴더에만 쓰고 덮어쓰지 않는다.
사용: python expr_test.py <master.png> <out_dir> [denoise]
"""
import io, json, sys, time, urllib.parse, urllib.request, uuid
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from protect_face_lib import keypoints  # DWPose (로컬 onnx)

SERVER = "127.0.0.1:8188"
GRAY = (128, 128, 128, 255)
SEOYUN = "Han Seoyun, adult woman, long wavy dark plum hair with pink inner hair, half-lidded gentle blue eyes, mature calm face"
BASE = "masterpiece, best quality, score_7, safe, 1girl, solo, close-up face portrait, beautiful detailed face, detailed eyes, clean sharp lineart, soft cel shading, plain grey background, "
EXPR = {
    "smile": "gentle warm smile, closed mouth smile, soft happy eyes",
    "laugh": "laughing happily, open mouth smile showing teeth slightly, eyes closed in happy arcs, raised cheeks",
    "surprise": "surprised expression, wide open eyes, raised eyebrows, small open round mouth",
    "serious": "serious focused expression, slight frown, eyebrows lowered, mouth closed in a straight line",
}
SEEDS = [101, 202]


def http(path, data=None, headers=None):
    req = urllib.request.Request("http://%s%s" % (SERVER, path), data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=900) as r:
        return r.read()


def upload(name, img):
    buf = io.BytesIO(); img.save(buf, "PNG"); b = uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n" % (b, name)).encode()
            + buf.getvalue() + ("\r\n--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--%s--\r\n" % (b, b)).encode())
    return json.loads(http("/upload/image", body, {"Content-Type": "multipart/form-data; boundary=" + b}))["name"]


def workflow(crop_name, mask_name, prompt, seed, denoise):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-turbo-v1.1.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "4": {"class_type": "AnimaIPAdapterLoader", "inputs": {"ip_adapter_name": "anima-ria-ip-adapter.safetensors", "auto_download": False}},
        "5": {"class_type": "LoadImage", "inputs": {"image": "seoyun_master_ref_gray.png"}},
        "6": {"class_type": "AnimaIPAdapterApply", "inputs": {"model": ["1", 0], "ip_adapter": ["4", 0], "ref_image": ["5", 0], "strength": 0.4,
              "ref_image_size": 512, "siglip_layer": -1, "ip_cfg_scale": 4.0, "ip_cfg_separate": False, "gray_null": False, "use_lora": True}},
        "10": {"class_type": "LoadImage", "inputs": {"image": crop_name}},
        "11": {"class_type": "LoadImageMask", "inputs": {"image": mask_name, "channel": "red"}},
        "12": {"class_type": "ModelPatchLoader", "inputs": {"name": "anima-lllite-inpainting-v2.safetensors"}},
        "13": {"class_type": "AnimaLLLiteApply", "inputs": {"model": ["6", 0], "model_patch": ["12", 0], "image": ["10", 0], "mask": ["11", 0],
               "strength": 1.0, "start_percent": 0.0, "end_percent": 1.0}},
        "20": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "21": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
        "22": {"class_type": "VAEEncode", "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}},
        "23": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["22", 0], "mask": ["11", 0]}},
        "24": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 10, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
               "denoise": denoise, "model": ["13", 0], "positive": ["20", 0], "negative": ["21", 0], "latent_image": ["23", 0]}},
        "25": {"class_type": "VAEDecode", "inputs": {"samples": ["24", 0], "vae": ["3", 0]}},
        "26": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/expr", "images": ["25", 0]}},
    }


def run(wf):
    pid = json.loads(http("/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
    while True:
        h = json.loads(http("/history/" + pid))
        if pid in h:
            break
        time.sleep(1)
    st = h[pid].get("status", {})
    if st.get("status_str") == "error":
        raise SystemExit("ComfyUI 오류: %s" % json.dumps(st)[:1500])
    img = h[pid]["outputs"]["26"]["images"][0]
    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"]})
    return Image.open(io.BytesIO(http("/view?" + q))).convert("RGB")


def region_mask(size, pts, box):
    """68점 얼굴 기준점으로 양쪽 눈+눈썹, 입 영역 타원 마스크(전체 이미지 좌표)."""
    f = pts[23:91]
    m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    eye_w = np.linalg.norm(f[36] - f[45])
    groups = [(list(range(17, 22)) + list(range(36, 42)), 0.22, 0.30, 0.10),   # 한쪽 눈썹+눈 (위 여유 크게, 아래 작게)
              (list(range(22, 27)) + list(range(42, 48)), 0.22, 0.30, 0.10),
              (list(range(48, 68)), 0.30, 0.25, 0.45)]                           # 입 (아래 여유 크게: 벌린 입)
    boxes = []
    for idx, px, pt, pb in groups:
        g = f[idx]; x0, y0 = g.min(0); x1, y1 = g.max(0)
        w = max(x1 - x0, eye_w * 0.25); h = max(y1 - y0, eye_w * 0.12)
        bb = (x0 - w * px, y0 - h * pt - eye_w * 0.05, x1 + w * px, y1 + h * pb + eye_w * 0.04)
        d.ellipse(bb, fill=255); boxes.append([round(float(v)) for v in bb])
    return m, boxes


def main():
    master_p, out = Path(sys.argv[1]), Path(sys.argv[2])
    denoise = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else 0.75
    out.mkdir(parents=True, exist_ok=True)
    master = Image.open(master_p).convert("RGBA")
    flat = Image.new("RGBA", master.size, GRAY); flat.alpha_composite(master); flat = flat.convert("RGB")
    pts, conf = keypoints(np.asarray(flat).astype(np.float32) / 255)
    print("face landmark conf min:", round(float(conf[23:91].min()), 3), "mean:", round(float(conf[23:91].mean()), 3))
    mask_full, boxes = region_mask(master.size, pts, None)
    manual = [a for a in sys.argv if a.startswith("--boxes=")]
    if manual:  # 수동 타원(전체 좌표) x0,y0,x1,y1;...
        boxes = [[int(v) for v in b.split(",")] for b in manual[0][8:].split(";")]
        mask_full = Image.new("L", master.size, 0); dd = ImageDraw.Draw(mask_full)
        for b in boxes:
            dd.ellipse(b, fill=255)
    # 얼굴 크롭(정사각) — 마스크 영역 + 여유
    mb = np.array(mask_full.getbbox()); cx, cy = (mb[0] + mb[2]) / 2, (mb[1] + mb[3]) / 2
    side = int(max(mb[2] - mb[0], mb[3] - mb[1]) * 1.9)
    x0, y0 = int(cx - side / 2), int(cy - side / 2)
    box = (x0, y0, x0 + side, y0 + side)
    crop = flat.crop(box).resize((1024, 1024), Image.LANCZOS)
    cmask = mask_full.crop(box).resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0)
    # 미리보기: 마스크 위치
    prev = flat.crop(box).convert("RGB"); red = Image.new("RGB", prev.size, (255, 0, 0))
    Image.composite(red, prev, mask_full.crop(box).point(lambda v: v // 2)).save(out / "_mask_preview.png")
    print("crop box", box, "mask boxes", boxes)
    if "--mask-only" in sys.argv:
        return
    cn = upload("expr_crop.png", crop); mn = upload("expr_mask.png", cmask.convert("RGB"))
    feather = mask_full.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(side / 1024 * 6))
    for name, text in EXPR.items():
        for seed in SEEDS:
            op = out / f"seoyun_office_pose01_{name}_s{seed}.png"
            if op.exists():
                print("건너뜀:", op.name); continue
            gen = run(workflow(cn, mn, BASE + SEOYUN + ", " + text, seed, denoise)).resize((side, side), Image.LANCZOS)
            canvas = flat.copy(); canvas.paste(gen, (x0, y0))
            res = Image.composite(canvas, flat, feather).convert("RGBA")
            res.putalpha(master.getchannel("A"))
            res.save(op); print("저장:", op.name)
    json.dump({"master": str(master_p), "denoise": denoise, "seeds": SEEDS, "crop_box": box, "mask_boxes": boxes, "prompts": EXPR,
               "ipa": 0.4, "inpaint_lllite": 1.0, "model": "anima-turbo-v1.1"}, open(out / "_settings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
