"""외부에서 받은 입상 그림(투명 또는 단색 검은 배경)을 마스터 규격 2048x3072(머리끝 96·발끝 2975, 가운데)으로 맞춘다.
- 알파가 이미 있으면 그대로 쓰고, 불투명이면 테두리에 이어진 순수 검정(최대값 <= --bg-tol) 영역을 배경으로 본다(가장자리 1px 부드럽게).
- RGB는 회색 배경에 얹어 RealESRGAN anime x4(로컬 ComfyUI)로 키우고, 알파는 Lanczos로 키운다.
- 가장 큰 덩어리만 남긴다(떨어진 김·반짝이 조각 제거는 --keep-all로 끔).
사용: python chatgpt_prep.py <in> <out.png> [--bg-tol=10] [--keep-all]
"""
import io, json, sys, time, urllib.parse
from pathlib import Path
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import anima_face_inpaint as E

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(pos[0]), Path(pos[1])
tol = int(next((a[9:] for a in sys.argv if a.startswith("--bg-tol=")), 10))
keep_all = "--keep-all" in sys.argv
if out.exists():
    sys.exit("이미 있음: %s" % out)
im = Image.open(src).convert("RGBA")
rgb = np.asarray(im.convert("RGB")).copy()
a = np.asarray(im.getchannel("A")).copy()
if a.min() == 255:  # 불투명: 테두리에 이어진 검정을 배경으로
    dark = (rgb.max(2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(dark, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    # 막힌 배경 구멍: --hole-rect=x0,y0,x1,y1 안에 중심이 있는 검정 덩어리, --hole-pt=x,y 를 포함한 검정 덩어리
    st = cv2.connectedComponentsWithStats(dark, connectivity=4)
    for a_ in sys.argv:
        if a_.startswith("--hole-rect="):
            r = [int(v) for v in a_[12:].split(",")]
            for i in range(1, st[0]):
                cx_, cy_ = st[3][i]
                if r[0] <= cx_ <= r[2] and r[1] <= cy_ <= r[3] and st[2][i, 4] >= 8:
                    bg |= st[1] == i
        if a_.startswith("--hole-pt="):
            x_, y_ = [int(v) for v in a_[10:].split(",")]
            if st[1][y_, x_]:
                bg |= st[1] == st[1][y_, x_]
    # 흰 테두리 깎기: 배경과 맞닿은 밝은 무채색 픽셀을 배경으로(최대 --derim 회)
    for _ in range(int(next((a_[8:] for a_ in sys.argv if a_.startswith("--derim=")), 0))):
        near = cv2.dilate(bg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        mn = rgb.min(2).astype(int); mx = rgb.max(2).astype(int)
        bg |= near & (((mn > 70) & (mx - mn < 30)) | (mx <= tol))
    fg = (~bg).astype(np.uint8)
    # 들쭉날쭉한 윤곽을 매끈하게: 작은 돌기 열기/닫기 후 흐린 마스크를 가파른 곡선으로 알파
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    v = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.3)
    a = (np.clip((v - 0.5) * 2.5 + 0.5, 0, 1) * 255).astype(np.uint8)
    print("배경 영역 %.3f, 테두리 덩어리 %d" % (bg.mean(), len(border)))
H, W = a.shape
toon = "--toonout" in sys.argv
flat = Image.new("RGBA", im.size, E.GRAY); flat.alpha_composite(Image.fromarray(np.dstack([rgb, a])))
if toon:  # 배경·테두리는 완전히 회색으로 채워 ToonOut이 윤곽을 새로 잡게
    f_ = np.asarray(flat.convert("RGB")).copy(); f_[a < 128] = E.GRAY[:3]; flat = Image.fromarray(f_).convert("RGBA")
name = E.upload("chatgpt_prep_in.png", flat.convert("RGB"))
wf = {
    "1": {"class_type": "LoadImage", "inputs": {"image": name}},
    "2": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x4plus_anime_6B.pth"}},
    "3": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["2", 0], "image": ["1", 0]}},
    "8": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/chatgpt_prep_rgb", "images": ["3", 0]}},
}
if toon:
    wf.update({
        "5": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": "toonout_anime.safetensors"}},
        "6": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["5", 0], "image": ["3", 0]}},
        "7": {"class_type": "MaskToImage", "inputs": {"mask": ["6", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "sprite_style/chatgpt_prep_mask", "images": ["7", 0]}},
    })
pid = json.loads(E.http("/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
while True:
    h = json.loads(E.http("/history/" + pid))
    if pid in h:
        break
    time.sleep(1)
img = h[pid]["outputs"]["8"]["images"][0]
q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img["type"]})
big = Image.open(io.BytesIO(E.http("/view?" + q))).convert("RGB")
big_a = Image.fromarray(a).resize(big.size, Image.LANCZOS)
A = np.asarray(big_a).copy()
if toon:
    m_ = h[pid]["outputs"]["9"]["images"][0]
    q = urllib.parse.urlencode({"filename": m_["filename"], "subfolder": m_.get("subfolder", ""), "type": m_["type"]})
    T_ = np.asarray(Image.open(io.BytesIO(E.http("/view?" + q))).convert("L").resize(big.size, Image.LANCZOS))
    # 픽셀 규칙 마스크를 넓힌 범위 안에서만 ToonOut 알파를 씀(배경 구멍은 계속 투명)
    lim = cv2.dilate((A > 128).astype(np.uint8), np.ones((9, 9), np.uint8))
    A = np.where(lim > 0, T_, 0).astype(np.uint8)
if not keep_all:
    n, lab, st, _ = cv2.connectedComponentsWithStats((A > 40).astype(np.uint8), connectivity=8)
    keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    A = np.where(cv2.dilate((lab == keep).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0, A, 0).astype(np.uint8)
    print("떨어진 조각 %d개 제거" % (n - 2))
ys, xs = np.nonzero(A > 16)
x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
s = 2880.0 / (y1 - y0)
pad = 16
piece = big.convert("RGBA"); piece.putalpha(Image.fromarray(A))
piece = piece.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
# premultiplied 축소
arr = np.asarray(piece).astype(np.float32) / 255.0
pm = np.dstack([arr[:, :, :3] * arr[:, :, 3:], arr[:, :, 3:]])
nw, nh = round(piece.width * s), round(piece.height * s)
ch = [np.asarray(Image.fromarray((pm[:, :, i] * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)).astype(np.float32) for i in range(4)]
al = ch[3]
rgbo = np.dstack([np.where(al > 0, np.clip(c * 255.0 / np.maximum(al, 1), 0, 255), 0) for c in ch[:3]])
piece = Image.fromarray(np.dstack([rgbo, al]).astype(np.uint8), "RGBA")
canvas = Image.new("RGBA", (2048, 3072), (0, 0, 0, 0))
cx = (x0 + x1) / 2 - (x0 - pad)
canvas.alpha_composite(piece, (round(1024 - cx * s), round(96 - pad * s)))
out.parent.mkdir(parents=True, exist_ok=True)
canvas.save(out)
A2 = np.asarray(canvas.getchannel("A")); ys, xs = np.nonzero(A2 > 16)
print("saved", out.name, "bbox", xs.min(), ys.min(), xs.max(), ys.max())
