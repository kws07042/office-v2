"""생활복 운동화 보정(2048 기본 몸, 리아·서윤): 어두운 쪽 신발 면을 밝은 흰 신발 밝기에 맞추고(어두운 윤곽선 유지),
신발 안 작은 반투명 틈만 메운다(작은 닫힘 연산, 배경으로 번지지 않게). 로컬 픽셀 처리만.
사용: python ria_shoe_touchup.py <in_2048.png> <out_2048.png> <split_x> [y_top=2620] [--no-hull]
"""
import sys
import numpy as np, cv2
from PIL import Image
src, out, split = sys.argv[1], sys.argv[2], int(sys.argv[3])
ytop = int(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith('--') else 2620
im = np.asarray(Image.open(src).convert("RGBA")).copy()
rgb = im[..., :3].astype(np.float32); a = im[..., 3].copy()
H, W = a.shape
reg = np.zeros((H, W), bool); reg[ytop:, :] = True
mx, mn = rgb.max(-1), rgb.min(-1)
shoe = reg & (a > 200) & ((mx - mn) < 35) & (mx > 105)
left = shoe & (np.arange(W)[None, :] < split); right = shoe & (np.arange(W)[None, :] >= split)
lm, rm = rgb[left].mean(), rgb[right].mean()
# 어두운 쪽 신발 면을 밝은 쪽에 맞춰 밝기 곡선으로 올림(밝은 면 많이, 어두운 음영은 덜). 리아는 오른쪽, 서윤은 왼쪽이 어두웠다.
dark_m, dark_v, bright_v = (right, rm, lm) if rm < lm else (left, lm, rm)
gain = (255 - bright_v) / max(255 - dark_v, 1.0)
lifted = 255 - (255 - rgb) * gain
w = cv2.GaussianBlur(dark_m.astype(np.float32), (0, 0), 1.5)[..., None]
rgb = rgb * (1 - w) + lifted * w
# 작은 틈 메우기: 신발 근처에서 불투명 영역을 5px 닫힘, 새로 생긴 칸만(원래 알파<250)
op = ((a > 200) & reg).astype(np.uint8)
closed = cv2.morphologyEx(op, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
gap = (closed > 0) & (a < 250) & reg
near = cv2.dilate(shoe.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
gap &= near
u8 = np.clip(rgb, 0, 255).astype(np.uint8)
inp = cv2.inpaint(u8, (gap * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA)
u8[gap] = inp[gap]; a[gap] = 255
Image.fromarray(np.dstack([u8, a])).save(out)
print("left %.0f right %.0f -> gain %.2f, gaps %d" % (lm, rm, gain, int(gap.sum())))

if "--no-hull" in sys.argv:  # 두 신발이 겹친 포즈(서윤)는 볼록 윤곽이 신발 사이 배경까지 덮어 쓰지 않음
    sys.exit(0)
# 2단계: 신발마다 볼록 윤곽 안의 남은 틈(가장자리 끈 고리 근처)을 메운다. 두 신발 사이 배경은 각 신발 윤곽 밖이라 그대로.
im2 = np.asarray(Image.open(out).convert("RGBA")).copy()
rgb2, a2 = im2[..., :3].copy(), im2[..., 3].copy()
sh = (reg & (a2 > 200) & ((im2[..., :3].max(-1).astype(int) - im2[..., :3].min(-1)) < 35) & (im2[..., :3].max(-1) > 105)).astype(np.uint8)
sh = cv2.morphologyEx(sh, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(sh, connectivity=8)
total = 0
for i in sorted(range(1, n), key=lambda k: -st[k, cv2.CC_STAT_AREA])[:2]:
    pts = cv2.findNonZero((lab == i).astype(np.uint8))
    hull = np.zeros_like(sh); cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
    hull = cv2.erode(hull, np.ones((5, 5), np.uint8))
    gap2 = (hull > 0) & (a2 < 250)
    if gap2.any():
        inp2 = cv2.inpaint(rgb2, (gap2 * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA)
        rgb2[gap2] = inp2[gap2]; a2[gap2] = 255; total += int(gap2.sum())
Image.fromarray(np.dstack([rgb2, a2])).save(out)
print("edge gaps", total)
