"""합성 이음새 띠만 컴피유아이(Anima Turbo)로 다시 그린다. 띠 밖의 픽셀과 투명도는 그대로 둔다.

graft_rig_face.py --seams 가 만든 마스크를 쓴다. 서버는 이 PC(127.0.0.1)의 것만 쓰고, 한 장씩 차례로 보낸다.
"""
import argparse, io, json, sys, time, urllib.request
from pathlib import Path
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import finish_sprites as F

LOOK = {"ria": "long blonde hair in a high ponytail, blue scrunchie, blue eyes", "jihyun": "long dark wine-red hair, red eyes",
        "yujin": "short silver-gray bob hair, thin round glasses, brown eyes", "seoyun": "long straight black hair, blue eyes"}
N = 1024


def node(c, **k):
    return {"class_type": c, "inputs": k}


def graph(tag, who, den, ref, seed):
    return {
        "1": node("UNETLoader", unet_name="anima-turbo-v1.1.safetensors", weight_dtype="default"),
        "2": node("CLIPLoader", clip_name="qwen_3_06b_base.safetensors", type="stable_diffusion", device="cpu"),
        "3": node("VAELoader", vae_name="qwen_image_vae.safetensors"),
        "4": node("AnimaIPAdapterLoader", ip_adapter_name="anima-ria-ip-adapter.safetensors", auto_download=False),
        "5": node("LoadImage", image=tag + "_s.png"), "6": node("LoadImage", image=who + "_seamref.png"),
        "7": node("LoadImageMask", image=tag + "_m.png", channel="red"),
        "10": node("AnimaIPAdapterApply", model=["1", 0], ip_adapter=["4", 0], ref_image=["6", 0], strength=ref, ref_image_size=512,
                   siglip_layer=-1, ip_cfg_scale=4.0, ip_cfg_separate=False, gray_null=False, use_lora=True),
        "13": node("ModelPatchLoader", name="anima-lllite-inpainting-v2.safetensors"),
        "14": node("AnimaLLLiteApply", model=["10", 0], model_patch=["13", 0], image=["5", 0], mask=["7", 0], strength=1.0, start_percent=0.0, end_percent=1.0),
        "20": node("CLIPTextEncode", clip=["2", 0], text="1girl, solo, adult woman, close-up portrait, " + LOOK[who] +
                   ", Japanese visual novel game sprite, clean continuous hair strands, thin clean dark outlines, soft anime shading, plain flat gray background"),
        "21": node("CLIPTextEncode", clip=["2", 0], text=""),
        "22": node("VAEEncode", pixels=["5", 0], vae=["3", 0]), "23": node("SetLatentNoiseMask", samples=["22", 0], mask=["7", 0]),
        "24": node("KSampler", seed=seed, steps=12, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=den, model=["14", 0],
                   positive=["20", 0], negative=["21", 0], latent_image=["23", 0]),
        "25": node("VAEDecodeTiled", samples=["24", 0], vae=["3", 0], tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8),
        "26": node("SaveImage", images=["25", 0], filename_prefix=tag)}


def ask(url, g, limit=180):
    q = json.load(urllib.request.urlopen(urllib.request.Request(url + "/prompt", json.dumps({"prompt": g}).encode(), {"Content-Type": "application/json"})))["prompt_id"]
    t = time.time()
    while time.time() - t < limit:
        h = json.load(urllib.request.urlopen(url + "/history/" + q))
        if q in h:
            if h[q]["status"]["status_str"] != "success":
                raise SystemExit(str(h[q]["status"])[-1200:])
            return h[q]["outputs"]["26"]["images"][0]["filename"]
        time.sleep(.4)
    raise SystemExit("시간 초과")


def main():
    ap = argparse.ArgumentParser()
    for k in ("src", "seams", "out", "server-in", "server-out"):
        ap.add_argument("--" + k, type=Path, required=True)
    ap.add_argument("--only", nargs="*", default=[""])
    ap.add_argument("--denoise", type=float, default=.45)
    ap.add_argument("--ref", type=float, default=.25)
    ap.add_argument("--seed", type=int, default=20261222)
    ap.add_argument("--port", type=int, default=8199)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    save = lambda n, q: Image.fromarray((q.clip(0, 1) * 255 + .5).astype(np.uint8)).save(a.server_in / n)
    for p in sorted(a.src.glob("*.png")):
        if not p.name.startswith(tuple(a.only)):
            continue
        t0, who, x = time.time(), p.name.split("_")[0], F.load(p)
        m = np.asarray(Image.open(a.seams / p.name).convert("L")) > 127
        ys, xs = np.where(m)
        side = int(max(np.ptp(ys), np.ptp(xs)) + 60)
        y0, x0 = max(0, int(ys.min() + ys.max() - side) // 2), max(0, int(xs.min() + xs.max() - side) // 2)
        q = np.s_[y0:y0 + side, x0:x0 + side]
        c, cm = x[q], m[q].astype(np.float32)
        h, w = cm.shape
        rgb = c[..., :3] * c[..., 3:] + .5 * (1 - c[..., 3:])
        big = lambda z, i=cv2.INTER_LANCZOS4: cv2.resize(z, (N, N), interpolation=i)
        tag = "seam_" + p.stem
        save(tag + "_s.png", big(rgb)); save(tag + "_m.png", np.repeat(big(cm, cv2.INTER_LINEAR)[..., None], 3, 2))
        k = F.rig_still(who, "office_pose01")
        top = np.where(k[..., 3] > .5)[0].min(); cx = int(np.median(np.where(k[top:top + 100, :, 3] > .5)[1]))
        save(who + "_seamref.png", (k[..., :3] * k[..., 3:] + .5 * (1 - k[..., 3:]))[top:top + 420, max(0, cx - 210):cx + 210])
        f = ask("http://127.0.0.1:%d" % a.port, graph(tag, who, a.denoise, a.ref, a.seed))
        y = np.asarray(Image.open(a.server_out / f).convert("RGB")).astype(np.float32) / 255
        y = cv2.resize(y, (w, h), interpolation=cv2.INTER_AREA)
        # 띠 밖에서 잰 색 어긋남을 되돌리고, 띠 가장자리는 부드럽게 섞는다
        near = (cv2.dilate(cm, F.disk(9)) > 0) & (cv2.dilate(cm, F.disk(3)) == 0) & (c[..., 3] > .98)
        y += np.median((rgb - y)[near], 0)
        soft = np.minimum(F.gb(cv2.erode(cm, F.disk(1)), 1.5), cm)[..., None] * (c[..., 3:] > .98)
        x[q][..., :3] = c[..., :3] * (1 - soft) + y.clip(0, 1) * soft
        Image.fromarray((x * 255 + .5).astype(np.uint8)).save(a.out / p.name, optimize=True)
        print("완료", p.name, side, "%.0f초" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
