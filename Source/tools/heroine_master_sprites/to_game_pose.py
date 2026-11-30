"""고른 표정을 게임 규격(1024x1536, 머리끝 y=44, 발끝 y=1509, 가운데)으로 변환. 후보 폴더에만 쓴다(덮어쓰지 않음).
모든 표정은 마스터와 같은 누끼라 neutral의 상자로 똑같이 자르고 줄인다(표정 간 픽셀 정렬 유지).
사용: python to_game.py <expr_dir> <master.png> <out_dir>
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from heroine_cfg import WHO

D, MASTER, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
POSE = sys.argv[4]
PICKS = {k: (D / v if v != "MASTER" else MASTER) for k, v in json.loads(Path(sys.argv[5]).read_text(encoding="utf-8")).items()}
W, H, TOP, FEET, T = 1024, 1536, 44, 1509, 16


def bbox(a):
    ys, xs = np.nonzero(a > T)
    return xs.min(), ys.min(), xs.max(), ys.max()


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


ref = np.asarray(Image.open(MASTER).getchannel("A"))
x0, y0, x1, y1 = bbox(ref)
s = (FEET - TOP) / float(y1 - y0)                     # 위·아래 끝 행 사이 거리 맞춤
OUT.mkdir(parents=True, exist_ok=True)
rec = {}
for name, src in PICKS.items():
    op = OUT / f"{WHO}_office_{POSE}_{name}.png"
    if op.exists():
        print("건너뜀:", op.name); continue
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im).astype(np.float32) / 255
    pre = a.copy(); pre[..., :3] *= pre[..., 3:4]          # premultiply
    pad = 4
    cx0, cy0, cx1, cy1 = x0 - pad, y0 - pad, x1 + 1 + pad, y1 + 1 + pad
    crop = pre[cy0:cy1, cx0:cx1]
    nw, nh = round((cx1 - cx0) * s), round((cy1 - cy0) * s)
    chans = [np.asarray(Image.fromarray(crop[..., c]).resize((nw, nh), Image.LANCZOS)) for c in range(4)]
    r = np.clip(np.stack(chans, -1), 0, 1)
    al = r[..., 3:4]
    rgb = np.where(al > 1e-4, r[..., :3] / np.maximum(al, 1e-4), 0)
    out = np.zeros((H, W, 4), np.float32)
    ox = round(W / 2 - ((x0 + x1 + 1) / 2 - cx0) * s)
    oy = round(TOP - (y0 - cy0) * s)
    out[oy:oy + nh, ox:ox + nw, :3] = np.clip(rgb, 0, 1)
    out[oy:oy + nh, ox:ox + nw, 3] = al[..., 0]
    Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA").save(op, optimize=True)
    m = bbox(np.asarray(Image.open(op).getchannel("A")))
    rec[f"images/characters/{WHO}/{op.name}"] = {"metric": [int(m[1]), int(m[3])], "x": [int(m[0]), int(m[2])],
        "sha256": sha(op), "source": str(src).replace("\\", "/"), "source_sha256": sha(src)}
    print(name, "top/bottom", m[1], m[3], "x", m[0], m[2])
json.dump(rec, open(OUT / "_metrics_manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
