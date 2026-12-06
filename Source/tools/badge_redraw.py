"""사원증 다시 그리기(생성 모델 없음): 옛 그림을 사각형째 붙인 자국·반투명 홀더 테두리를 통째로 덮는
깨끗한 불투명 카드를 새로 그리고, 원래 카드의 안쪽(파란 띠·이름)만 그대로 옮겨 붙인다.
사용: python badge_redraw.py <in_2048.png> <out.png> x0,y0,x1,y1(덮을 사각형=옛 붙임 자국) [--radius=12] [--line=4] [--erase=x0,y0,x1,y1;...]
"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
src, out = Path(pos[0]), Path(pos[1])
X0, Y0, X1, Y1 = [int(v) for v in pos[2].split(",")]
rad = int(next((a[9:] for a in sys.argv if a.startswith("--radius=")), 12))
lw = int(next((a[7:] for a in sys.argv if a.startswith("--line=")), 4))
im = Image.open(src).convert("RGBA"); a = np.asarray(im).copy(); H, W = a.shape[:2]
# --erase=x0,y0,x1,y1[;...]: 새 카드 밖으로 비어져 나온 옛 판 조각을 먼저 주변으로 메움(Telea)
er = next((a_[8:] for a_ in sys.argv if a_.startswith("--erase=")), "")
if er:
    em = np.zeros((H, W), np.uint8)
    for r_ in er.split(";"):
        e0, e1, e2, e3 = [int(v) for v in r_.split(",")]; em[e1:e3, e0:e2] = 1
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), em, 6, cv2.INPAINT_TELEA)
rgb = a[..., :3].astype(np.int16)

# 1) 원래 카드 안쪽: 아주 밝은 무채색 덩어리(홀더의 반투명 회색은 제외), 구멍 메운 뒤 안쪽만
bright = (rgb.min(-1) > 222) & ((rgb.max(-1) - rgb.min(-1)) < 40)
sub = np.zeros((H, W), np.uint8); sub[Y0:Y1, X0:X1] = bright[Y0:Y1, X0:X1]
sub = cv2.morphologyEx(sub, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
sub = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(sub)
# 파란 띠가 흰 판을 위아래로 나누므로, 큰 덩어리들을 모두 합친 경계 상자를 카드 안쪽으로 본다
big = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 150]
pts = np.vstack([np.argwhere(lab == i)[:, ::-1] for i in big])
cx, cy, cw, ch = cv2.boundingRect(pts.astype(np.int32))
print("card face", (cx, cy, cw, ch))
interior = np.zeros((H, W), np.float32); interior[cy + 5: cy + ch - 5, cx + 5: cx + cw - 5] = 1

# 2) 새 카드 모양(둥근 사각형) — 안티에일리어싱용 4배 해상도에서 그림
def rrect(x0, y0, x1, y1, r):
    s = 4; m = np.zeros(((y1 - y0) * s, (x1 - x0) * s), np.uint8)
    cv2.rectangle(m, (r * s, 0), ((x1 - x0 - r) * s, (y1 - y0) * s), 255, -1)
    cv2.rectangle(m, (0, r * s), ((x1 - x0) * s, (y1 - y0 - r) * s), 255, -1)
    for px, py in [(r, r), (x1 - x0 - r, r), (r, y1 - y0 - r), (x1 - x0 - r, y1 - y0 - r)]:
        cv2.circle(m, (px * s, py * s), r * s, 255, -1)
    m = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    full = np.zeros((H, W), np.float32); full[y0:y1, x0:x1] = m; return full

outer = rrect(X0, Y0, X1, Y1, rad)
inner = rrect(X0 + lw, Y0 + lw, X1 - lw, Y1 - lw, max(rad - lw, 2))
o = a[..., :3].astype(np.float32)
body = a[..., 3] > 250

# 3) 그림자(아래·오른쪽으로 옅게, 몸 위에만)
sh = cv2.warpAffine(outer, np.float32([[1, 0, 4], [0, 1, 7]]), (W, H))
sh = cv2.GaussianBlur(sh, (0, 0), 4.5) * (1 - outer) * body
o *= (1 - 0.25 * sh)[..., None]

# 4) 테두리 선 + 흰 판(위→아래 아주 옅은 명암)
o = o * (1 - outer[..., None]) + np.float32([50, 48, 58]) * outer[..., None]
yy = np.clip((np.arange(H)[:, None] - Y0) / max(Y1 - Y0, 1), 0, 1)
card_col = np.stack([248 - 14 * yy, 249 - 13 * yy, 252 - 10 * yy], -1) * np.ones((1, W, 1), np.float32)
o = o * (1 - inner[..., None]) + card_col * inner[..., None]

# 5) 원래 카드의 글씨·파란 띠(흰색이 아닌 부분)만 떼어 새 카드 가운데에 옮김
#    옛 판의 테두리선(가늘고 긴 세로선)·슬롯은 버리고, 슬롯은 새로 그린다
mn = rgb.min(-1).astype(np.float32)
ink = np.clip((228 - mn) / 30, 0, 1) * interior
ink[: cy + 15] = 0
R0, G0, B0 = rgb[..., 0], rgb[..., 1], rgb[..., 2]
# 옛 파란 띠(넓은 하늘색 덩어리)만 버리고 새로 그림 — 글씨 가장자리는 건드리지 않음
lb_ = ((R0 > 110) & (G0 > 150) & (B0 - R0 > 20)).astype(np.uint8) * (interior > 0)
nb_, ll_, sb_, _ = cv2.connectedComponentsWithStats(lb_.astype(np.uint8))
for i in range(1, nb_):
    if sb_[i, cv2.CC_STAT_WIDTH] > 35 and sb_[i, cv2.CC_STAT_AREA] > 300:
        ink[cv2.dilate((ll_ == i).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0] = 0
nb, lb, sb, _ = cv2.connectedComponentsWithStats((ink > 0.3).astype(np.uint8))
for i in range(1, nb):
    w_, h_ = sb[i, cv2.CC_STAT_WIDTH], sb[i, cv2.CC_STAT_HEIGHT]
    if (h_ > 35 and w_ < 7) or sb[i, cv2.CC_STAT_AREA] < 4:
        ink[cv2.dilate((lb == i).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
ink = cv2.GaussianBlur(ink, (0, 0), 0.6)
ys, xs = np.nonzero(ink > 0.3)
ix0, ix1, iy0, iy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
slot_y = Y0 + lw + 8
bar_h = max(int((Y1 - Y0) * 0.12), 10); bar_y = slot_y + 11
top_avail, bot_avail = bar_y + bar_h + 6, Y1 - lw - 8
dx = int(round((X0 + X1) / 2 - (ix0 + ix1) / 2))
dy = int(round((top_avail + bot_avail) / 2 - (iy0 + iy1) / 2))
M = np.float32([[1, 0, dx], [0, 1, dy]])
ink_s = cv2.warpAffine(ink, M, (W, H)) * inner
col_s = cv2.warpAffine(a[..., :3].astype(np.float32), M, (W, H))
o = o * (1 - ink_s[..., None]) + col_s * ink_s[..., None]
# 파란 띠(카드 안쪽 폭 전체)
bar = rrect(X0 + lw + 7, bar_y, X1 - lw - 7, bar_y + bar_h, 2) * (1 - ink_s)
o = o * (1 - bar[..., None]) + np.float32([150, 196, 238]) * bar[..., None]
# 슬롯(목줄 고리 구멍)
sw = max(int((X1 - X0) * 0.22), 14)
slot = rrect((X0 + X1) // 2 - sw // 2, slot_y, (X0 + X1) // 2 + sw // 2, slot_y + 6, 3)
o = o * (1 - slot[..., None]) + np.float32([45, 45, 55]) * slot[..., None]
print("ink shift", dx, dy)

res = a.copy(); res[..., :3] = np.clip(o, 0, 255).astype(np.uint8)
res[..., 3] = np.maximum(res[..., 3], (outer * 255).astype(np.uint8))
out.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray(res).save(out); print("saved", out)
