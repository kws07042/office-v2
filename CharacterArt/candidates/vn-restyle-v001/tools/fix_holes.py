"""머리 사이 빈 구멍·작은 투명 틈 메우기(2026-12-14). 원본은 건드리지 않고 새 파일로 저장한다.
메우는 구멍(모두 만족): 실루엣 안에 갇힌 알파<200 덩어리, 30~1500px, 중심 y<700(다리·손가락 사이 제외).
  목과 머리 사이 같은 정상 틈은 --skip 좌표로 뺀다.
메우는 법: 구멍을 1px 넓힌 영역의 알파를 255로, 색은 주변에서 이어 칠한다(OpenCV Telea).
  큰 구멍(>300px)은 주변 결을 살리도록 반지름을 키운다.
떠다니는 작은 조각(<20px)은 지운다.
사용: python -I fix_holes.py <in.png> <out.png> [--skip=x,y ...] [--force=x,y ...]
  --skip: 해당 좌표를 포함한 구멍은 메우지 않음, --force: 조건과 상관없이 메움
결과 한 줄 요약과 <out>.json(메운 구멍 목록)
"""
import sys, json
import numpy as np, cv2
from PIL import Image

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
skip = [tuple(int(v) for v in a[7:].split(",")) for a in sys.argv[1:] if a.startswith("--skip=")]
force = [tuple(int(v) for v in a[8:].split(",")) for a in sys.argv[1:] if a.startswith("--force=")]
src, dst = pos
im = np.array(Image.open(src).convert("RGBA")); rgb = im[..., :3].copy(); a = im[..., 3].copy()
H, W = a.shape
K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
skin = ((hsv[..., 0] <= 22) | (hsv[..., 0] >= 170)) & (hsv[..., 1] > 25) & (hsv[..., 1] < 150) & (hsv[..., 2] > 150)

low = (a < 200).astype(np.uint8)
n, lb, st, _ = cv2.connectedComponentsWithStats(low, connectivity=4)
brd = set(np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]]))) | {0}
small_mask = np.zeros((H, W), np.uint8); big_mask = np.zeros((H, W), np.uint8); done = []
for i in range(1, n):
    if i in brd: continue
    x, y, w, h, ar = (int(v) for v in st[i]); comp = lb == i
    hit = lambda pts: any(comp[py, px] if 0 <= py < H and 0 <= px < W else False for px, py in pts) or \
        any(x - 4 <= px <= x + w + 4 and y - 4 <= py <= y + h + 4 for px, py in pts)
    ring = (cv2.dilate(comp.astype(np.uint8), K(3)) > 0) & ~comp & (a >= 200)
    sk = float(skin[ring].mean()) if ring.any() else 1.0
    ok = 30 <= ar <= 1500 and y + h / 2 < 700  # 피부 판정은 붉은·금발 머리를 피부로 오인해서 쓰지 않음. 목 옆 정상 틈은 --skip으로 뺀다
    if hit(force): ok = True
    if hit(skip): ok = False
    if not ok: continue
    m = cv2.dilate(comp.astype(np.uint8), K(1))
    (big_mask if ar > 300 else small_mask)[m > 0] = 1
    done.append({"x": x, "y": y, "w": w, "h": h, "area": ar, "skin_ring": round(sk, 3)})

out = rgb.copy()
for m, rad in [(small_mask, 3), (big_mask, 7)]:
    if m.any():
        out = cv2.inpaint(out, m, rad, cv2.INPAINT_TELEA)
fill = (small_mask | big_mask) > 0
a2 = a.copy(); a2[fill] = 255
# 떠다니는 작은 조각 제거
solid = (a2 >= 30).astype(np.uint8)
n2, lb2, st2, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
main = 1 + int(np.argmax(st2[1:, 4])); frag = 0
for i in range(1, n2):
    if i != main and st2[i, 4] < 20:
        a2[lb2 == i] = 0; frag += 1
res = np.dstack([np.where(fill[..., None], out, rgb), a2])
Image.fromarray(res, "RGBA").save(dst)
json.dump({"filled": done, "fragments_removed": frag}, open(dst[:-4] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(dst.split("/")[-1], "메운 구멍", len(done), "픽셀", int(fill.sum()), "지운 조각", frag)
