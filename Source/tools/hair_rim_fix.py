"""어두운 머리 바깥 테두리의 밝은 가닥 정리(로컬 픽셀 처리만, 생성 모델 없음).
문제: 원화에 머리 바깥쪽 가닥이 살구색·흰색으로 불투명하게 칠해진 곳이 있다(옛 밝은 배경에 맞춘 테두리 빛).
      밝은 배경 위에서는 이 가닥이 머리와 따로 놀며 계단처럼 자글자글한 띠로 보인다.
처리:
 1) 머리색 기준: 실루엣 맨 위 --head px 줄 안의 불투명 픽셀 중앙값(그 히로인의 머리색). 머리색에서 --hairdist 안이면서
    머리 꼭대기 40줄과 이어진 덩어리이고 --ymax 줄 위인 것만 머리 픽셀(같은 색 옷·바지 제외).
 2) 밝은 픽셀(밝기 > 머리 밝기 + --lift) 중 실루엣 바깥에서 --ext px 안에 있는 것만 후보.
 3) 밝은 연결 덩어리 중 두꺼운 것(타원 9px로 열어도 30% 이상 또는 200px 이상 남음: 얼굴·손·코트·셔츠)은 보호.
 4) 남은 가는 덩어리 중 둘레(5px)의 머리 비율이 --frac 이상이고, 평균 R-B가 --rb 이상(살구빛)이거나 --small px 미만인 것을
    주변 머리색(가우시안 σ=4 가중 평균)으로 --mix 비율만큼 바꾼다. 가닥 둘레 1px 중간 밝기 픽셀도 함께(줄무늬 방지).
 5) 흰·회색 가는 선(채도<30, 5px로 열면 15% 미만 남음)이 머리 옆에 붙어 있으면 주변 어두운 픽셀 평균색으로 바꾼다.
 알파는 그대로. 밝은 머리(머리 밝기 > --maxhair)는 건너뛴다(금발·은발은 밝은 가닥이 머리 자체).
사용: python hair_rim_fix.py <out_dir> <in.png> [...] [--head=160] [--hairdist=70] [--lift=95] [--ext=12] [--rb=56] [--small=60] [--frac=0.25] [--mix=0.85] [--maxhair=120] [--ymax=1100]
"""
import sys, os
import numpy as np, cv2
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = {a.split("=")[0][2:]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--")}
HEAD = int(opt.get("head", 160)); HD = float(opt.get("hairdist", 70)); LIFT = float(opt.get("lift", 95))
EXT = int(opt.get("ext", 12)); FRAC = float(opt.get("frac", 0.25)); MIX = float(opt.get("mix", 0.85)); MAXH = float(opt.get("maxhair", 120))
RB = float(opt.get("rb", 56)); SMALL = int(opt.get("small", 60)); YMAX = int(opt.get("ymax", 1100))
out_dir = args[0]; os.makedirs(out_dir, exist_ok=True)

for path in args[1:]:
    a = np.asarray(Image.open(path).convert("RGBA")).copy()
    al = a[..., 3]; rgb = a[..., :3].astype(np.float32); lum = rgb.mean(-1)
    rows = np.nonzero((al > 250).any(1))[0]
    top = rows[0]
    head = (al[top:top + HEAD] > 250)
    hc = np.median(rgb[top:top + HEAD][head], 0); hl = float(hc.mean())
    name = os.path.basename(path)
    if hl > MAXH:
        Image.fromarray(a).save(os.path.join(out_dir, name)); print(name, "skip light hair", hc.round()); continue
    hair = (np.sqrt(((rgb - hc) ** 2).sum(-1)) < HD) & (al > 128)
    # 머리 꼭대기와 이어진 머리 덩어리만(같은 색 옷·바지 제외), 그리고 --ymax 줄 위만
    hn, hcc = cv2.connectedComponents(hair.astype(np.uint8), connectivity=8)
    topids = np.unique(hcc[top:top + 40][hair[top:top + 40]])
    hair = np.isin(hcc, topids[topids > 0]); hair[YMAX:] = False
    # 실루엣 바깥(이미지 가장자리와 이어진 투명 영역)
    ext = (al < 20).astype(np.uint8)
    n, cc = cv2.connectedComponents(ext)
    border = set(np.unique(np.concatenate([cc[0], cc[-1], cc[:, 0], cc[:, -1]]))) - {0}
    exterior = np.isin(cc, list(border)).astype(np.uint8)
    near_ext = cv2.dilate(exterior, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * EXT + 1, 2 * EXT + 1))) > 0
    pale = ((lum > hl + LIFT) & (al > 0)).astype(np.uint8)
    # 밝은 연결 덩어리마다 판정: 살구빛 테두리 가닥은 피부보다 주황기가 강하다(덩어리 평균 R-B가 --rb 이상).
    # 작은 덩어리(--small px 미만)는 둘레의 머리 비율이 --frac 이상이면 가닥으로 본다. 얼굴·손 같은 큰 피부 덩어리는 R-B가 낮아 보호.
    n2, cc2, st2, _ = cv2.connectedComponentsWithStats(pale, connectivity=8)
    cnt = np.maximum(st2[:, cv2.CC_STAT_AREA], 1).astype(np.float64)
    rb = np.bincount(cc2.ravel(), weights=(rgb[..., 0] - rgb[..., 2]).ravel(), minlength=n2) / cnt
    ring = (cv2.dilate(pale, np.ones((5, 5), np.uint8)) > 0) & (pale == 0)
    # 둘레 픽셀을 가장 가까운 덩어리에 붙여 머리 비율 계산
    lab = cv2.dilate(cc2.astype(np.float32), np.ones((5, 5), np.uint8)).astype(np.int32)
    tot = np.bincount(lab[ring].ravel(), minlength=n2).astype(np.float64)
    hh = np.bincount(lab[ring].ravel(), weights=hair[ring].astype(np.float64), minlength=n2)
    hfrac = hh / np.maximum(tot, 1)
    # 두꺼운 덩어리(9px 원으로 열어도 남는 부분이 30% 이상이거나 200px 이상: 코트·피부·셔츠)는 보호
    op9 = cv2.morphologyEx(pale, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    tk9 = np.bincount(cc2.ravel(), weights=op9.ravel().astype(np.float64), minlength=n2)
    thin = (tk9 < 0.3 * cnt) & (tk9 < 200)
    strand = thin & (hfrac >= FRAC) & ((rb >= RB) | (cnt < SMALL))
    strand[0] = False
    fix = strand[cc2] & near_ext & (pale > 0)
    # 가닥 둘레 1px의 중간 밝기 픽셀도 같이(줄무늬 방지)
    band = (cv2.dilate(fix.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~fix & (lum > hl + 40) & (al > 0) & (pale == 0)
    fix = fix | band
    w = cv2.GaussianBlur(hair.astype(np.float32), (0, 0), 4)
    loc = cv2.GaussianBlur(rgb * hair[..., None], (0, 0), 4) / np.maximum(w, 1e-4)[..., None]
    loc[w < 1e-3] = hc
    new = rgb * (1 - MIX) + loc * MIX
    a[..., :3][fix] = np.clip(new[fix], 0, 255).astype(np.uint8)
    # 흰·회색 가는 선(머리와 옷 사이 옛 배경 띠): 덩어리 평균 채도 < 30, 5px로 열면 남는 비율 < 0.15, 둘레 머리 비율 >= --frac
    # → 주변 어두운 불투명 픽셀(밝지 않은 곳) 평균색으로.
    sat = rgb.max(-1) - rgb.min(-1)
    ms = np.bincount(cc2.ravel(), weights=sat.ravel(), minlength=n2) / cnt
    op = cv2.morphologyEx(pale, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    thickr = np.bincount(cc2.ravel(), weights=op.ravel().astype(np.float64), minlength=n2) / cnt
    wl = (ms < 30) & (thickr < 0.15) & (hfrac >= FRAC); wl[0] = False
    fix2 = wl[cc2] & near_ext & (pale > 0) & ~fix
    dark = ((pale == 0) & (al > 200)).astype(np.float32)
    w2 = cv2.GaussianBlur(dark, (0, 0), 3)
    loc2 = cv2.GaussianBlur(rgb * dark[..., None], (0, 0), 3) / np.maximum(w2, 1e-4)[..., None]
    ok2 = fix2 & (w2 > 1e-3)
    a[..., :3][ok2] = np.clip(rgb[ok2] * (1 - MIX) + loc2[ok2] * MIX, 0, 255).astype(np.uint8)
    fix = fix | ok2
    Image.fromarray(a).save(os.path.join(out_dir, name))
    print(name, "hair", hc.round(), "fixed", int(fix.sum()))
