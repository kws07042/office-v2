"""입상 누끼 가장자리 정리(로컬 픽셀 처리만, 생성 모델 없음).
문제: 반투명 가장자리 픽셀에 옛 밝은 배경색이 섞여 어두운 배경 위에서 머리카락 둘레가 흰 점선처럼 보이고,
      잘린 머리 끝 조각이 몸과 떨어져 점처럼 떠 있다.
처리:
 1) 가장자리(알파 250 미만) 픽셀이 가장 가까운 안쪽(알파 250 이상을 1px 깎은 곳) 픽셀보다 밝으면 그 안쪽 색으로 바꾼다.
    어두운 가장자리(테두리 선)는 그대로. 알파는 그대로.
 2) 불투명 테두리 2px 안에서 가장 가까운 안쪽 색보다 훨씬 밝고 채도 낮은 픽셀(배경 잔여)도 같은 색으로 바꾼다.
 3) 진한(알파>128) 덩어리 중 --speck(기본 40)px 미만 조각(본체와 떨어진 점·점선 가닥)과, 남은 옅은 조각(최대 알파<128, 400px 미만)을 지운다.
사용: python hair_edge_clean.py <out_dir> <in.png> [<in.png> ...] [--speck=40] [--lum=45]
"""
import sys, os
import numpy as np, cv2
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {a.split("=")[0][2:]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--")}
SPECK = int(opt.get("speck", 40)); LUM = int(opt.get("lum", 45))
out_dir = args[0]; os.makedirs(out_dir, exist_ok=True)

for path in args[1:]:
    a = np.asarray(Image.open(path).convert("RGBA")).copy()
    al = a[..., 3]
    solid = (al >= 250).astype(np.uint8)
    interior = cv2.erode(solid, np.ones((3, 3), np.uint8))
    # 가장 가까운 안쪽 픽셀 좌표
    _, lab = cv2.distanceTransformWithLabels(1 - interior, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(interior)
    lut_y = np.zeros(lab.max() + 1, np.int32); lut_x = np.zeros(lab.max() + 1, np.int32)
    # DIST_LABEL_PIXEL: 0인 픽셀(=안쪽)마다 번호, 행 우선 순서
    lut_y[lab[ys, xs]] = ys; lut_x[lab[ys, xs]] = xs
    ny, nx = lut_y[lab], lut_x[lab]
    near = a[ny, nx, :3].astype(np.int16)
    rgb = a[..., :3].astype(np.int16)
    edge = (al > 0) & (al < 250)
    # 불투명 테두리 2px: 깎인 1px + 그 안쪽 1px
    rim = (solid > 0) & (cv2.erode(interior, np.ones((3, 3), np.uint8)) == 0)
    lum = rgb.mean(-1); nlum = near.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    bright_rim = rim & (lum > nlum + LUM) & (sat < 40)
    # 가장자리는 안쪽보다 밝을 때만 바꾼다(배경 잔여). 더 어두운 가장자리는 테두리 선이라 그대로 둔다.
    fix = (edge & (lum > nlum + 12)) | bright_rim
    a[..., :3][fix] = near[fix].astype(np.uint8)
    # 떠 있는 작은 조각 지우기: 진한(알파>128) 덩어리 중 --speck px 미만 조각과 그 둘레(본체 2px 안은 제외),
    # 그다음 남은 옅은 덩어리(알파>8) 중 가장 진한 값이 128 미만이고 400px 미만인 것(점선을 잇던 옅은 다리)
    n, cc, st, _ = cv2.connectedComponentsWithStats((al > 128).astype(np.uint8), connectivity=8)
    small = np.zeros(n, bool); small[1:] = st[1:, cv2.CC_STAT_AREA] < SPECK
    big = (~small[cc]) & (cc > 0)
    kill = (cv2.dilate(small[cc].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~(cv2.dilate(big.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
    al2 = al.copy(); al2[kill] = 0
    n2, cc2, st2, _ = cv2.connectedComponentsWithStats((al2 > 8).astype(np.uint8), connectivity=8)
    mx = np.zeros(n2, np.int32); np.maximum.at(mx, cc2.ravel(), al2.ravel().astype(np.int32))
    faint = np.zeros(n2, bool); faint[1:] = (mx[1:] < 128) & (st2[1:, cv2.CC_STAT_AREA] < 400)
    kill |= faint[cc2]
    a[..., 3][kill] = 0
    small_n = int(small.sum()) + int(faint.sum())
    Image.fromarray(a).save(os.path.join(out_dir, os.path.basename(path)))
    print(os.path.basename(path), "edge", int(edge.sum()), "bright_rim", int(bright_rim.sum()), "specks", small_n, "speck_px", int(kill.sum()))
