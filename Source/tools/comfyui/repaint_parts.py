"""머리카락 구멍(hair)이나 옷 주름(cloth)만 컴피유아이(Anima Turbo)로 다시 그린다. 고른 자리 밖의 픽셀은 그대로 둔다.

부위 분할 결과(--cache)는 graft_rig_face.py --cache 가 만든 것을 읽기만 한다. 서버는 이 PC(127.0.0.1)만 쓰고 한 번에 한 장씩 보낸다.
"""
import argparse, json, sys, time
from pathlib import Path
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import finish_sprites as F
import graft_rig_face as G
from repaint_seams import LOOK, ask, node

GRAY = .5


def graph(tag, ref, text, den, ref_k, seed, patch, patch_k):
    g = {
        "1": node("UNETLoader", unet_name="anima-turbo-v1.1.safetensors", weight_dtype="default"),
        "2": node("CLIPLoader", clip_name="qwen_3_06b_base.safetensors", type="stable_diffusion", device="cpu"),
        "3": node("VAELoader", vae_name="qwen_image_vae.safetensors"),
        "4": node("AnimaIPAdapterLoader", ip_adapter_name="anima-ria-ip-adapter.safetensors", auto_download=False),
        "5": node("LoadImage", image=tag + "_s.png"), "6": node("LoadImage", image=ref),
        "7": node("LoadImageMask", image=tag + "_m.png", channel="red"),
        "10": node("AnimaIPAdapterApply", model=["1", 0], ip_adapter=["4", 0], ref_image=["6", 0], strength=ref_k, ref_image_size=512,
                   siglip_layer=-1, ip_cfg_scale=4.0, ip_cfg_separate=False, gray_null=False, use_lora=True),
        "13": node("ModelPatchLoader", name=patch),
        "20": node("CLIPTextEncode", clip=["2", 0], text=text), "21": node("CLIPTextEncode", clip=["2", 0], text=""),
        "22": node("VAEEncode", pixels=["5", 0], vae=["3", 0]), "23": node("SetLatentNoiseMask", samples=["22", 0], mask=["7", 0]),
        "24": node("KSampler", seed=seed, steps=12, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=den, model=["14", 0],
                   positive=["20", 0], negative=["21", 0], latent_image=["23", 0]),
        "25": node("VAEDecodeTiled", samples=["24", 0], vae=["3", 0], tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8),
        "26": node("SaveImage", images=["25", 0], filename_prefix=tag)}
    k = dict(model=["10", 0], model_patch=["13", 0], strength=patch_k, start_percent=0.0, end_percent=1.0)
    if "inpaint" in patch:
        g["14"] = node("AnimaLLLiteApply", image=["5", 0], mask=["7", 0], **k)
    else:
        g["8"] = node("LoadImage", image=tag + "_l.png")
        g["14"] = node("AnimaLLLiteApply", image=["8", 0], **k)
    return g


def holes(x, part, skip):
    """머리카락에 둘러싸인 작은 투명 구멍"""
    a = x[..., 3]
    n, lb, st, _ = cv2.connectedComponentsWithStats((a < .5).astype(np.uint8), connectivity=4)
    hair, out = part == F.HAIR, np.zeros(a.shape, np.uint8)
    for i in range(1, n):
        if st[i, 4] > 2200:
            continue
        m = (lb == i).astype(np.uint8)
        ring = (cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0) & (m == 0) & (a > .5)
        cx, cy = st[i, 0] + st[i, 2] / 2, st[i, 1] + st[i, 3] / 2
        if ring.any() and hair[ring].mean() > .55 and not any(p[0] <= cx <= p[2] and p[1] <= cy <= p[3] for p in skip):
            out |= m
    return out


def fill_holes(x, part, hole):
    """구멍을 안쪽 머리색(둘레 머리카락의 어두운 쪽)으로 메운다. 팔과 옷은 건드리지 않는다."""
    x = x.copy()
    L = F.lab(x[..., :3]).astype(np.float32)
    hair = (part == F.HAIR) & (x[..., 3] > .97)
    n, lb = cv2.connectedComponents(hole)
    todo = np.zeros(hole.shape, bool)
    for i in range(1, n):
        m = lb == i
        ys, xs = np.where(m)
        q = np.s_[max(0, ys.min() - 26):ys.max() + 27, max(0, xs.min() - 26):xs.max() + 27]
        near = cv2.dilate(m[q].astype(np.uint8), F.disk(20)) > 0
        src = near & hair[q] & (cv2.dilate(m[q].astype(np.uint8), F.disk(3)) == 0)
        if src.sum() < 60:
            continue
        l = L[q][..., 0]
        lo, hi = np.percentile(l[src], (20, 60))
        use = src & (l >= lo) & (l <= hi)                                     # 선도 광택도 아닌 바탕 머리색
        w = cv2.GaussianBlur(use.astype(np.float32), (0, 0), sigmaX=6, sigmaY=14)
        col = np.stack([cv2.GaussianBlur((L[q][..., c] * use).astype(np.float32), (0, 0), sigmaX=6, sigmaY=14) for c in range(3)], -1) / np.maximum(w, 1e-4)[..., None]
        base = np.median(L[q][use], 0)
        col = np.where(w[..., None] > .02, col, base)
        g = cv2.dilate(m[q].astype(np.uint8), F.disk(2)) > 0
        edge = g & ((x[q][..., 3] < .97) | m[q])                              # 반투명 가장자리까지
        rgb = cv2.cvtColor(col.astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1)
        al = x[q][..., 3:]
        x[q][..., :3] = np.where(edge[..., None], x[q][..., :3] * al + rgb * (1 - al), x[q][..., :3])
        x[q][..., 3] = np.where(edge, 1, x[q][..., 3])
        todo |= m
    # 메운 자리 바깥 윤곽의 계단을 편다 (머리카락 둘레만)
    band = cv2.GaussianBlur((cv2.dilate(todo.astype(np.uint8), F.disk(7)) > 0).astype(np.float32), (0, 0), 1.5)
    band *= cv2.dilate((hair | todo).astype(np.uint8), F.disk(3)) > 0
    soft = np.clip((cv2.GaussianBlur(x[..., 3], (0, 0), 1.8) - .5) * 2.2 + .5, 0, 1)
    x[..., 3] = x[..., 3] * (1 - band) + np.minimum(soft, x[..., 3]) * band
    mask = (cv2.dilate(todo.astype(np.uint8), F.disk(8)) > 0) & (hair | todo)
    return x, mask


def tiles(m, size=300):
    """마스크 조각들을 size 안에 들어오는 묶음으로 나눈다"""
    n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    left, out = sorted(range(1, n), key=lambda i: st[i, 1]), []
    while left:
        x0, y0, w, h = st[left[0], :4]
        x1, y1, got = x0 + w, y0 + h, []
        for i in left:
            a, b, c, d = st[i, 0], st[i, 1], st[i, 0] + st[i, 2], st[i, 1] + st[i, 3]
            if max(x1, c) - min(x0, a) <= size and max(y1, d) - min(y0, b) <= size:
                x0, y0, x1, y1 = min(x0, a), min(y0, b), max(x1, c), max(y1, d)
                got.append(i)
        got = got or [left[0]]
        left = [i for i in left if i not in got]
        out.append((np.isin(lb, got), (x0, y0, x1, y1)))
    return out


def crop_of(box, pad, shape, least):
    x0, y0, x1, y1 = box
    w, h = max(x1 - x0 + 2 * pad, least), max(y1 - y0 + 2 * pad, least)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    X0, Y0 = max(0, min(cx - w // 2, shape[1] - w)), max(0, min(cy - h // 2, shape[0] - h))
    return np.s_[Y0:min(Y0 + h, shape[0]), X0:min(X0 + w, shape[1])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("hair", "cloth"))
    for k in ("src", "parse-src", "cache", "out", "config", "server-in", "server-out"):
        ap.add_argument("--" + k, type=Path, required=True)
    ap.add_argument("--only", nargs="*", default=[""])
    ap.add_argument("--denoise", type=float)
    ap.add_argument("--ref", type=float, default=.3)
    ap.add_argument("--line", type=float, default=.7)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--fill-only", action="store_true", help="hair: 색만 메우고 다시 그리지 않는다")
    ap.add_argument("--port", type=int, default=8199)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    parse, cfg = G.cached_parser(None, a.cache), json.loads(a.config.read_text(encoding="utf-8"))
    save = lambda n, q: Image.fromarray((q.clip(0, 1) * 255 + .5).astype(np.uint8)).save(a.server_in / n)
    for p in sorted(a.src.glob("*.png")):
        c = cfg.get(p.name, {}).get(a.mode)
        if not p.name.startswith(tuple(a.only)) or (a.mode == "cloth" and c is None):
            continue
        c, who, t0 = c or {}, p.name.split("_")[0], time.time()
        x, part = F.load(p), parse(F.load(a.parse_src / p.name))
        k = F.rig_still(who, c.get("ref", "office_pose01"))
        kk = k[..., :3] * k[..., 3:] + GRAY * (1 - k[..., 3:])
        top = np.where(k[..., 3] > .5)[0].min(); mid = int(np.median(np.where(k[top:top + 100, :, 3] > .5)[1]))
        den, seed = a.denoise or c.get("denoise", .45 if a.mode == "hair" else .5), a.seed or c.get("seed", 21)
        if a.mode == "hair":
            hole = holes(x, part, c.get("skip", ()))
            if not hole.any():
                Image.fromarray((x * 255 + .5).astype(np.uint8)).save(a.out / p.name, optimize=True); continue
            x, mask = fill_holes(x, part, hole)
            if a.fill_only:
                Image.fromarray((x * 255 + .5).astype(np.uint8)).save(a.out / p.name, optimize=True); continue
            ref = kk[top:top + 620, max(0, mid - 310):mid + 310]
            text = "1girl, solo, adult woman, " + LOOK[who] + ", close-up of long flowing hair, thick mass of hair, Japanese visual novel game sprite, smooth continuous hair strands, thin clean dark outlines, soft anime shading"
            jobs = [(m & True, crop_of(b, 50, mask.shape, 300)) for m, b in tiles(mask.astype(np.uint8), 330)]
            patch, patch_k = "anima-lllite-inpainting-v2.safetensors", 1.0
        else:
            L = F.lab(x[..., :3]).astype(np.float32)
            off = np.zeros(part.shape, np.uint8)            # 살·손·끈·가방(skip 다각형)과 단추(keep 원)는 원래 픽셀로 둔다
            for q in c.get("skip", ()):
                cv2.fillPoly(off, [np.int32(q)], 1)
            for q in c.get("keep", ()):
                cv2.circle(off, tuple(q[:2]), q[2], 1, -1)
            mask = np.isin(part, c["ids"]) & (x[..., 3] > .98) & (off == 0)
            mask[:c["y"][0]] = mask[c["y"][1]:] = False
            if "light" in c:                                # 밝기 범위로 옷감을 고른다 (뜨개 무늬 빼기)
                l0 = cv2.medianBlur(L[..., 0].astype(np.float32), 5)
                mask &= (l0 >= c["light"][0]) & (l0 <= c["light"][1])
                mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, F.disk(3)) & (off == 0) & np.isin(part, c["ids"])
            mask = cv2.erode(cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, F.disk(3)), F.disk(3)) > 0
            # 큰 음영만 남기고 편다. 또렷한 선은 선 그림으로 따로 넘긴다
            l = L[..., 0]
            dep = cv2.morphologyEx(l, cv2.MORPH_CLOSE, F.disk(4)) - l
            line = np.clip((dep - c.get("line_min", 16)) / 20, 0, 1) * (x[..., 3] > .5)
            r = c.get("flat", 9)
            u8 = (x[..., :3] * 255).astype(np.uint8)
            wide = cv2.morphologyEx(cv2.morphologyEx(u8, cv2.MORPH_CLOSE, F.disk(r)), cv2.MORPH_OPEN, F.disk(r))
            wide = cv2.GaussianBlur(wide, (0, 0), 2.5) / 255.
            w = F.gb(mask, 1.5)[..., None] * (1 - np.clip(line * 1.5, 0, 1))[..., None]
            flat = x.copy(); flat[..., :3] = x[..., :3] * (1 - w) + wide * w
            ref = kk[top + 200:top + 820, max(0, mid - 310):mid + 310]
            text = "1girl, solo, adult woman, wearing " + c["what"] + ", Japanese visual novel game sprite, clean cel shading, few large simple fabric folds, broad smooth shadow shapes, matte fabric, thin clean dark outlines, plain flat gray background"
            y0, y1 = c["y"]
            k = c.get("split", 1)              # 긴 옷은 위에서부터 나눠 그린다
            jobs = []
            for i in range(k):
                m = mask.copy(); m[:y0 + (y1 - y0) * i // k] = m[y0 + (y1 - y0) * (i + 1) // k:] = False
                if m.sum() > 500:
                    ys, xs = np.where(m)
                    jobs.append((m, crop_of((xs.min(), ys.min(), xs.max(), ys.max()), 40, mask.shape, 300)))
            patch, patch_k = "anima-lllite-lineart-1.safetensors", a.line
        save(who + "_" + a.mode + "_partref.png", ref)
        for i, (sel, q) in enumerate(jobs):
            m = (mask & sel)[q].astype(np.float32)
            s = x[q] if a.mode == "hair" else np.where(m[..., None] > 0, flat[q], x[q])
            h, w0 = m.shape
            z = (1024 if a.mode == "hair" else 1472) / max(h, w0)
            W, H = round(w0 * z / 16) * 16, round(h * z / 16) * 16
            tag = "part_%s_%s%d" % (p.stem, a.mode, i)
            save(tag + "_s.png", cv2.resize(s[..., :3] * s[..., 3:] + GRAY * (1 - s[..., 3:]), (W, H), interpolation=cv2.INTER_LANCZOS4))
            save(tag + "_m.png", np.repeat(cv2.resize(m, (W, H))[..., None], 3, 2))
            if a.mode == "cloth":
                save(tag + "_l.png", np.repeat(cv2.resize(line[q].astype(np.float32), (W, H))[..., None], 3, 2))
            f = ask("http://127.0.0.1:%d" % a.port, graph(tag, who + "_" + a.mode + "_partref.png", text, den, a.ref, seed, patch, patch_k), 240)
            y = cv2.resize(np.asarray(Image.open(a.server_out / f).convert("RGB")).astype(np.float32) / 255, (w0, h), interpolation=cv2.INTER_AREA)
            if a.mode == "cloth":      # 넓은 색은 원래 옷 색으로
                on = m > 0
                A, B = F.lab(x[q][..., :3]).astype(np.float32), F.lab(y).astype(np.float32)
                B += (np.median(A[on], 0) - np.median(B[on], 0)) * m[..., None]
                y = cv2.cvtColor(B, cv2.COLOR_LAB2RGB)
            else:
                near = (cv2.dilate(m, F.disk(9)) > 0) & (cv2.dilate(m, F.disk(3)) == 0) & (s[..., 3] > .98)
                y = y + np.median((s[..., :3] - y)[near], 0) if near.any() else y
            soft = np.minimum(F.gb(cv2.erode(m, F.disk(1)), 1.2), m)[..., None]
            x[q][..., :3] = x[q][..., :3] * (1 - soft) + y.clip(0, 1) * soft
        Image.fromarray((x * 255 + .5).astype(np.uint8)).save(a.out / p.name, optimize=True)
        print("완료", p.name, len(jobs), "%.0f초" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
