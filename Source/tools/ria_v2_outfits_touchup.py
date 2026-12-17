"""리아 v2 통일 후보(final_1024) 보정. 로컬 픽셀 처리만, 결과는 out 폴더에 새로 쓴다.
1) 초록빛: G가 R·B보다 모두 큰 픽셀만 G를 낮춘다(파란 머리끈·하늘색 옷은 B>G라 그대로).
2) 특별복 정수리 푸른 하이라이트: 머리 상자 안에서 밝고 B>R인 저채도 픽셀을 머리 하이라이트 색(같은 밝기, 따뜻한 금발)으로.
   진한 파랑(머리끈)은 채도가 높아 제외.
3) (쓰지 않음, ria_shoe_touchup.py로 대체) 생활복 운동화: 발 아래 밝은 무채색 덩어리 두 개 중 어두운 쪽을 밝은 쪽 밝기에 맞추고(윤곽선은 유지),
   신발 실루엣 안 반투명 구멍을 불투명으로 메운다(색은 주변에서 채움).
사용: python ria_v2_outfits_touchup.py <final_1024_dir> <out_dir>
"""
import glob, os, sys
import numpy as np, cv2
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)


def degreen(rgb, a):
    r, g, b = [rgb[..., i].astype(np.int16) for i in range(3)]
    m = (g > r + 2) & (g > b + 2) & (a > 0)
    rgb[..., 1] = np.where(m, np.maximum(r, b), g).astype(np.uint8)
    return int(m.sum())


def hair_highlight(rgb, a, box):
    x0, y0, x1, y1 = box
    sub = rgb[y0:y1, x0:x1].astype(np.int16)
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    mx, mn = sub.max(-1), sub.min(-1)
    m = (b > r + 4) & (mx > 150) & ((mx - mn) < 60) & (a[y0:y1, x0:x1] > 200)
    L = sub.mean(-1)
    warm = np.stack([np.clip(L * 1.04, 0, 255), np.clip(L * 0.97, 0, 255), np.clip(L * 0.86, 0, 255)], -1)
    m3 = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)[..., None]
    rgb[y0:y1, x0:x1] = (sub * (1 - m3) + warm * m3).astype(np.uint8)
    return int(m.sum())


def shoes(rgb, a):
    H = rgb.shape[0]
    y0 = int(H * 0.84)
    sub = rgb[y0:].astype(np.int16); al = a[y0:]
    mx, mn = sub.max(-1), sub.min(-1)
    light = ((mx - mn) < 30) & (mx > 120) & (al > 60)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(light.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), connectivity=8)
    comps = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:2]
    if len(comps) < 2:
        return "신발 덩어리 부족"
    masks = [(lab == i) for i in comps]
    means = [sub[m & light].mean() for m in masks]
    dark, bright = (0, 1) if means[0] < means[1] else (1, 0)
    # 1) 구멍 메우기: 신발 실루엣(닫힘) 안의 반투명 픽셀
    filled = 0
    for m in masks:
        hull = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)) > 0
        hole = hull & (al < 250)
        if hole.any():
            blk = rgb[y0:].copy()
            inp = cv2.inpaint(blk, (hole * 255).astype(np.uint8), 4, cv2.INPAINT_TELEA)
            rgb[y0:][hole] = inp[hole]; a[y0:][hole] = 255; filled += int(hole.sum())
    # 2) 어두운 신발 밝히기: 윤곽(어두운 선)은 두고 면만 밝은 신발 평균 쪽으로
    sub = rgb[y0:].astype(np.float32)
    m = cv2.morphologyEx(masks[dark].astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    face = m & (sub.max(-1) > 110) & ((sub.max(-1) - sub.min(-1)) < 40)
    gain = means[bright] / max(means[dark], 1.0)
    lifted = 255 - (255 - sub) / gain ** 2.2  # 밝은 면은 더, 어두운 면은 덜 올림
    lifted = np.clip(lifted, 0, 255)
    w = cv2.GaussianBlur(face.astype(np.float32), (0, 0), 1.2)[..., None]
    rgb[y0:] = (sub * (1 - w) + lifted * w).astype(np.uint8)
    return "밝기 %.0f->%.0f, 구멍 %dpx" % (means[dark], means[bright], filled)


for f in sorted(glob.glob(os.path.join(src, "*.png"))):
    n = os.path.basename(f)
    im = np.asarray(Image.open(f).convert("RGBA")).copy()
    rgb, a = im[..., :3].copy(), im[..., 3].copy()
    log = ["초록 %d" % degreen(rgb, a)]
    if "_special_" in n and n.startswith("ria_"):  # 서윤 등 푸른 하이라이트가 원래 디자인인 머리에는 쓰지 않음
        log.append("정수리 %d" % hair_highlight(rgb, a, (400, 20, 640, 200)))
    Image.fromarray(np.dstack([rgb, a])).save(os.path.join(dst, n), optimize=True)
    print(n, " / ".join(log))
