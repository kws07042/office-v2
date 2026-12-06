"""옷 한 벌의 색만 다른 색 계열로 바꾼다(로컬 픽셀 처리만, 생성 모델 없음). 유진 겨울 케이프 코트를 외출복 카디건 색(세이지)으로.
기준 옷 색(--src)과 Lab 거리가 --dist 안이고 큰 연결 덩어리에 속한 픽셀을, 밝기 L은 그대로 두고 a·b만 대상 색(--dst)으로 옮긴다
(기준 색과의 a·b 차이는 --keep 비율만 남긴다). --exclude 다각형(목도리 등)과 피부(분홍빛)는 건드리지 않는다.
사용: python coat_recolor.py <in.png> <out.png> --src=R,G,B --dst=R,G,B [--dist=38] [--keep=0.5] [--minarea=20000] [--exclude=x,y,...] [--region=x,y,...(이 다각형 안만)] [--lmin=40(L*)]
"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
args = [a for a in sys.argv[1:] if not a.startswith('--')]
opt = {a.split('=')[0][2:]: a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--')}
im = np.asarray(Image.open(args[0]).convert('RGBA')).copy()
rgb = im[..., :3]
lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
c = lambda s: cv2.cvtColor(np.uint8([[[int(v) for v in s.split(',')]]]), cv2.COLOR_RGB2LAB)[0, 0].astype(np.float32)
S, D = c(opt['src']), c(opt['dst'])
dist = float(opt.get('dist', 38)); keep = float(opt.get('keep', 0.5)); minarea = int(opt.get('minarea', 20000))
dab = np.sqrt(((lab[..., 1:] - S[1:]) ** 2).sum(-1))
m = (dab < dist) & (im[..., 3] > 128) & (lab[..., 0] > 40)
if 'region' in opt:
    v = [int(x) for x in opt['region'].split(',')]; rg = Image.new('L', (im.shape[1], im.shape[0]), 0)
    ImageDraw.Draw(rg).polygon(list(zip(v[0::2], v[1::2])), fill=255); m &= np.asarray(rg) > 0
m &= lab[..., 0] > float(opt.get('lmin', 40)) * 255 / 100
if 'exclude' in opt:
    v = [int(x) for x in opt['exclude'].split(',')]; ex = Image.new('L', (im.shape[1], im.shape[0]), 0)
    ImageDraw.Draw(ex).polygon(list(zip(v[0::2], v[1::2])), fill=255); m &= np.asarray(ex) == 0
n, cc, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
big = np.zeros(n, bool); big[1:] = st[1:, cv2.CC_STAT_AREA] >= minarea; m = big[cc]
m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)
new = lab.copy(); new[..., 1:] = D[1:] + (lab[..., 1:] - S[1:]) * keep
new[..., 0] = lab[..., 0] + (D[0] - S[0]) * 0.6
out = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
im[..., :3] = (rgb * (1 - w[..., None]) + out * w[..., None]).astype(np.uint8)
Image.fromarray(im).save(args[1]); print('recolored', int(m.sum()))
