"""색 고정(2026-12-14): 새로 그린 입상의 명암·선(밝기 L)은 그대로 두고, 색(Lab의 a·b)의 넓은 흐름만 원본에 맞춘다.
new_ab = new_ab - 흐림(new_ab) + 흐림(원본_ab). 흐림은 알파 가중 정규화(배경이 섞이지 않게), 기본 σ=10px.
선 고정으로 모양이 거의 같으므로 머리·눈·옷 색이 원본 색으로 돌아온다. 작은 색 무늬(새 명암의 색 변화)는 남는다.
--lum=0.0~1.0: 밝기의 넓은 흐름도 그만큼 원본 쪽으로(기본 0, 명암은 새 그림 유지).
사용: python -I colorlock.py <new.png> <orig.png> <out.png> [--sigma=10] [--lum=0]
"""
import sys
import numpy as np, cv2
from PIL import Image
pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
sig = float(opt.get("sigma", 10)); lum = float(opt.get("lum", 0))
n = np.asarray(Image.open(pos[0]).convert("RGBA")); o = np.asarray(Image.open(pos[1]).convert("RGBA"))
an = n[..., 3].astype(np.float32) / 255; ao = o[..., 3].astype(np.float32) / 255
ln = cv2.cvtColor(n[..., :3], cv2.COLOR_RGB2LAB).astype(np.float32); lo = cv2.cvtColor(o[..., :3], cv2.COLOR_RGB2LAB).astype(np.float32)
def nb(x, a):
    num = cv2.GaussianBlur(x * a[..., None], (0, 0), sig); den = cv2.GaussianBlur(a, (0, 0), sig)[..., None]
    return num / np.maximum(den, 1e-3), den[..., 0]
bn, _ = nb(ln, an); bo, dO = nb(lo, ao)
w = np.clip(dO / 0.5, 0, 1)[..., None]  # 원본 쪽 정보가 없는(실루엣 밖) 곳은 손대지 않음
out = ln.copy()
out[..., 1:] = ln[..., 1:] + (bo[..., 1:] - bn[..., 1:]) * w
out[..., 0] = ln[..., 0] + (bo[..., 0] - bn[..., 0]) * w[..., 0] * lum
rgb = cv2.cvtColor(out.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
Image.fromarray(np.dstack([rgb, n[..., 3]]), "RGBA").save(pos[2])
print("saved", pos[2])
