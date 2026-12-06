"""열린 더플코트 토글 2차: 왼쪽 늘어진 짙은 끈 → 크림 밧줄 + 끝에 가로로 매달린 막대(뿔) 토글, 오른쪽 금속 링 → 늘어진 흰 밧줄 고리."""
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert("RGBA")).copy()
rgb = a[..., :3].astype(np.float32); lum = rgb.mean(-1)
ROPE = np.array([236, 228, 214], np.float32)
# 왼쪽 끈: 상자 안 중간 어두운(45<lum<120) 비-코트 픽셀을 밧줄색으로(검은 윤곽선은 그대로)
mus = (rgb[..., 0] - rgb[..., 2] > 50) & (lum > 110)
L = [(905,852,945,945,(928,940)), (895,1048,935,1155,(912,1150)), (878,1272,925,1370,(902,1366)), (862,1488,905,1590,(884,1585))]
for x0,y0,x1,y1,_ in L:
    sub = (lum[y0:y1,x0:x1] > 45) & (lum[y0:y1,x0:x1] < 120) & ~mus[y0:y1,x0:x1]
    blk = rgb[y0:y1,x0:x1]; s = (lum[y0:y1,x0:x1][..., None] - 45) / 75
    blk[sub] = (ROPE * (0.82 + 0.18 * s))[sub]
# 오른쪽 링 지우기: 상자 안 밝은 픽셀 + 둘레 윤곽 → inpaint
R = [(1100,845,1145,895,(1122,846)), (1114,1045,1162,1115,(1138,1046)), (1110,1258,1158,1326,(1134,1259)), (1118,1480,1170,1542,(1144,1481))]
m = np.zeros(lum.shape, np.uint8)
for x0,y0,x1,y1,_ in R:
    sub = (lum[y0:y1,x0:x1] > 160).astype(np.uint8); m[y0:y1,x0:x1] |= cv2.dilate(sub, np.ones((7,7),np.uint8))
fill = cv2.inpaint(np.ascontiguousarray(rgb.astype(np.uint8)[..., ::-1]), m, 7, cv2.INPAINT_TELEA)[..., ::-1]
rgb[m > 0] = fill[m > 0]
im = Image.fromarray(np.dstack([np.clip(rgb,0,255).astype(np.uint8), a[...,3]])); d = ImageDraw.Draw(im)
LINE, HORN, HORNH, ROPEL = (30,18,16), (74,46,34), (138,98,72), (92,72,62)
def peg(cx, cy, ang=-12, Lh=46, W=13):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def poly(l, w):  # 끝이 가늘어지는 막대
        pts = []
        for t in np.linspace(-1, 1, 21):
            ww = w * (1 - 0.35 * t * t); pts.append((cx + c*l*t - s*ww, cy + s*l*t + c*ww))
        for t in np.linspace(1, -1, 21):
            ww = w * (1 - 0.35 * t * t); pts.append((cx + c*l*t + s*ww, cy + s*l*t - c*ww))
        return pts
    d.polygon(poly(Lh+4, W+4), fill=LINE); d.polygon(poly(Lh, W), fill=HORN)
    d.line([(cx - c*Lh*0.7 + s*W*0.4, cy - s*Lh*0.7 - c*W*0.4), (cx + c*Lh*0.6 + s*W*0.4, cy + s*Lh*0.6 - c*W*0.4)], fill=HORNH, width=4)
for *_, (px, py) in L:
    d.line([(px-5,py-14),(px,py+2)], fill=ROPEL, width=10); d.line([(px+5,py-14),(px,py+2)], fill=ROPEL, width=10)
    d.line([(px-5,py-14),(px,py+2)], fill=tuple(ROPE.astype(int)), width=5); d.line([(px+5,py-14),(px,py+2)], fill=tuple(ROPE.astype(int)), width=5)
    peg(px, py + 6)
for *_, (tx, ty) in R:
    pts = [(tx-9,ty), (tx-13,ty+22), (tx-10,ty+44), (tx,ty+54), (tx+10,ty+44), (tx+13,ty+22), (tx+9,ty)]
    d.line(pts, fill=ROPEL, width=12, joint="curve"); d.line(pts, fill=tuple(ROPE.astype(int)), width=7, joint="curve")
im.save(out); print("ring mask", int(m.sum()))
