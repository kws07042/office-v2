"""머리 사이 구멍 경계 다듬기(로컬 픽셀 처리만). green_hole_fix.py가 뚫은 구멍은 회색 판정이 칸 단위라 경계가 계단처럼 거칠고
가장자리에 얼룩진 회색이 조금 남는다. 정리 전 원본과 현재 그림의 알파 차이로 '뚫은 정도' r을 구해 다듬은 뒤 원본에 다시 적용한다.
 1) r = (원본 알파 - 현재 알파) / 원본 알파. 실루엣 바깥(이미지 가장자리와 이어진 투명 영역)에서 3px 안은 제외(조각 지우기 몫).
 2) 구멍(r>0.5) 2px 둘레의 남은 회색(채도<30, 확실한 구멍 자리 원본 밝기 중앙값 ±--lumtol)도 구멍으로.
 3) r을 흐린 뒤(σ=--sigma) 부드러운 문턱((r-0.2)/0.6)으로 다시 세워 계단 없이 매끄러운 경계로.
 4) 알파 = 원본 알파 × (1 - r). 색은 원본 그대로(뒤에 hair_edge_clean.py로 가장자리 색 정리).
사용: python hole_smooth.py <원본_dir> <현재_dir> <out_dir> <이름.png> [...] [--sigma=1.0] [--lumtol=40]
"""
import sys, os
import numpy as np, cv2
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {a.split("=")[0][2:]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--")}
SIG = float(opt.get("sigma", 1.0)); LUMTOL = float(opt.get("lumtol", 40))
odir, cdir, out = args[0], args[1], args[2]; os.makedirs(out, exist_ok=True)
for name in args[3:]:
    A = np.asarray(Image.open(os.path.join(odir, name)).convert("RGBA")).copy()
    B = np.asarray(Image.open(os.path.join(cdir, name)).convert("RGBA"))
    aa = A[..., 3].astype(np.float32); ba = B[..., 3].astype(np.float32)
    r = np.clip((aa - ba) / np.maximum(aa, 1), 0, 1)
    ext = (aa < 20).astype(np.uint8)
    n, cc = cv2.connectedComponents(ext)
    border = set(np.unique(np.concatenate([cc[0], cc[-1], cc[:, 0], cc[:, -1]]))) - {0}
    exterior = np.isin(cc, list(border)).astype(np.uint8)
    keep = ~(cv2.dilate(exterior, np.ones((7, 7), np.uint8)) > 0)
    r *= keep
    rgb = A[..., :3].astype(np.int16); lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    sure = r > 0.9
    if sure.sum() >= 10:
        ref = float(np.median(lum[sure]))
        ring = (cv2.dilate((r > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & keep
        resid = ring & (sat < 30) & (np.abs(lum - ref) < LUMTOL)
        r = np.maximum(r, resid.astype(np.float32))
    rs = cv2.GaussianBlur(r, (0, 0), SIG)
    rs = np.clip((rs - 0.2) / 0.6, 0, 1) * keep
    A[..., 3] = np.round(aa * (1 - rs)).astype(np.uint8)
    Image.fromarray(A).save(os.path.join(out, name))
    print(name, "hole_px", int((rs > 0.5).sum()))
