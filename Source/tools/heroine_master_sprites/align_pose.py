"""다른 포즈 그림(투명 PNG 또는 초록 배경 RGB)을 마스터와 같은 크기·위치로 맞춘다.
머리끝·발끝(알파 경계)으로 배율과 세로 위치를, 머리 윗부분(전체 키의 6%) 중심으로 가로 위치를 맞춘다.
겹쳐 보기 그림(1024x1536, 50px 격자 — pose_swap.py 마스크 좌표와 같은 단위)도 저장한다.
사용: python align_pose.py <master.png> <pose_src.png> <out_aligned.png> <out_overlay.png>
"""
import sys
import numpy as np
from PIL import Image, ImageDraw

master_p, src_p, out_p, ov_p = sys.argv[1:5]
M = Image.open(master_p).convert("RGBA")
src = Image.open(src_p)
if "A" not in src.getbands():  # 초록 배경 크로마키
    g = np.asarray(src.convert("RGB")).astype(np.float32)
    r, gg, b = g[..., 0], g[..., 1], g[..., 2]
    dom = gg - np.maximum(r, b)
    a = np.clip(1 - (dom - 20) / 60, 0, 1)
    g[..., 1] = np.where(dom > 0, np.maximum(r, b), gg)
    src = Image.fromarray(np.dstack([g, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
src = src.convert("RGBA")


def bb(im):
    A = np.asarray(im.getchannel("A")); ys, xs = np.nonzero(A > 16)
    return xs.min(), ys.min(), xs.max(), ys.max()


def headcx(im, b):
    A = np.asarray(im.getchannel("A")); band = A[b[1]:b[1] + int((b[3] - b[1]) * 0.06)]
    ys, xs = np.nonzero(band > 16); return xs.mean()


mb, sb = bb(M), bb(src)
s = (mb[3] - mb[1]) / (sb[3] - sb[1])
S = src.resize((round(src.width * s), round(src.height * s)), Image.LANCZOS)
sb2 = bb(S)
dx, dy = headcx(M, mb) - headcx(S, sb2), mb[1] - sb2[1]
big = Image.new("RGBA", (M.width + 4000, M.height + 4000))
big.alpha_composite(S, (2000 + int(round(dx)), 2000 + int(round(dy))))
A = big.crop((2000, 2000, 2000 + M.width, 2000 + M.height))
A.save(out_p)
print("scale %.4f dx %.1f dy %d aligned bbox %s" % (s, dx, dy, bb(A)))
bg = Image.new("RGBA", M.size, (255, 255, 255, 255))
for im in (M, A):
    t = im.copy(); t.putalpha(im.getchannel("A").point(lambda v: v // 2)); bg.alpha_composite(t)
o = bg.convert("RGB").resize((1024, 1536)); d = ImageDraw.Draw(o)
for y in range(0, 1536, 50):
    d.line([(0, y), (1024, y)], fill=(0, 200, 0)); d.text((2, y + 1), str(y), fill=(255, 0, 0))
for x in range(0, 1024, 50):
    d.line([(x, 0), (x, 1536)], fill=(0, 200, 0)); d.text((x + 1, 2), str(x), fill=(255, 0, 0))
o.save(ov_p)
