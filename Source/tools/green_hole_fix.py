"""머리카락 사이에 갇힌 옛 초록 배경 구멍 뚫기(로컬 픽셀 처리만).
원인: 다시 그린 2048 그림(regen)의 초록 배경이 머리 가닥 사이 닫힌 틈에 남았고, 초록 빼기(degreen)에서 회색으로만 바뀌어
      최종 입상에 불투명한 회색 조각으로 남았다.
처리:
 - regen 그림의 배경색(실루엣 바로 바깥 띠의 중앙값)을 재고, 실루엣 안 각 픽셀이 그 색에 얼마나 가까운지로
   배경 정도 t = clip((--far - 거리) / (--far - --near), 0, 1)를 2048에서 구한다(가까울수록 1, 경계는 중간값이라 매끄러움).
 - t를 1024로 줄여(INTER_AREA) 최종본 알파에 (1 - t)를 곱한다. 단 최종본 픽셀이 무채색(채도<--sat)일 때만
   (초록 빼기로 회색이 된 곳만; 나중에 다시 그린 사원증·셔츠 등 다른 색은 건드리지 않음).
   실루엣 바깥 투명 영역에서 3px 안은 제외(바깥 테두리 선 보호, 닫힌 틈만 뚫음).
사용: python green_hole_fix.py <regen_2048.png> <out_dir> <final_1024.png> [...] [--near=14] [--far=30] [--sat=35] [--lumtol=30]
"""
import sys, os
import numpy as np, cv2
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {a.split("=")[0][2:]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--")}
NEAR = float(opt.get("near", 14)); FAR = float(opt.get("far", 30)); SAT = int(opt.get("sat", 35)); LUMTOL = float(opt.get("lumtol", 30))
regen, out_dir = args[0], args[1]; os.makedirs(out_dir, exist_ok=True)
r = np.asarray(Image.open(regen).convert("RGBA")).astype(np.float32)
al = r[..., 3]
ring = (cv2.dilate((al > 0).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0) & (al == 0)
bgc = np.median(r[..., :3][ring], 0)
d = np.sqrt(((r[..., :3] - bgc) ** 2).sum(-1))
t = np.clip((FAR - d) / (FAR - NEAR), 0, 1) * (al > 0)
print("bg", bgc.round(1))

for path in args[2:]:
    a = np.asarray(Image.open(path).convert("RGBA")).copy()
    H, W = a.shape[:2]
    t1 = cv2.resize(t, (W, H), interpolation=cv2.INTER_AREA)
    rgb = a[..., :3].astype(np.int16)
    gray = (rgb.max(-1) - rgb.min(-1)) < SAT
    t1 = t1 * gray
    # 실루엣 바깥(이미지 가장자리와 이어진 투명 영역)에서 3px 안쪽은 건드리지 않는다: 바깥 테두리 선은 그대로 두고 닫힌 틈만.
    out_ = (a[..., 3] < 20).astype(np.uint8)
    n_, cc = cv2.connectedComponents(out_)
    border = set(np.unique(np.concatenate([cc[0], cc[-1], cc[:, 0], cc[:, -1]]))) - {0}
    exterior = np.isin(cc, list(border)).astype(np.uint8)
    near_out = cv2.dilate(exterior, np.ones((7, 7), np.uint8)) > 0
    t1 = t1 * (~near_out)
    # 초록 빼기로 생긴 회색의 밝기만: 확실한 곳(t>0.9, 채도<20)의 밝기 중앙값 ±--lumtol 안쪽만 뚫는다(은발 같은 밝은 회색 머리 보호).
    lum = rgb.mean(-1)
    sure = (t1 > 0.9) & ((rgb.max(-1) - rgb.min(-1)) < 20)
    if sure.sum() >= 10:
        ref = float(np.median(lum[sure]))
        t1 = t1 * (np.abs(lum - ref) < LUMTOL)
    else:
        t1 = t1 * 0
    before = a[..., 3].astype(np.float32)
    a[..., 3] = (before * (1 - t1)).round().astype(np.uint8)
    opened = (before > 200) & (a[..., 3] < 100)
    Image.fromarray(a).save(os.path.join(out_dir, os.path.basename(path)))
    print(os.path.basename(path), "opened", int(opened.sum()), "touched", int(((before - a[..., 3]) > 8).sum()))
