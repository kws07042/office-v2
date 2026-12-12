# diag_auto.py <characters 폴더> <out.json> — 입상 전체 자동 검사(읽기 전용). 로컬 파일만.
# 항목: 크기·모드 / 떨어진 조각(≥5px) / 알파 구멍(몸 안 작은 투명 구멍·반투명 핀홀) / 외곽 계단(경계의 안티앨리어싱 없는 비율, 머리·전체)
#      / 배경색 번짐(경계 띠의 초록·파랑·보라·분홍 비율이 안쪽보다 높은지) / 선명도(얼굴·전체 라플라시안, 같은 포즈 neutral 대비)
#      / 같은 포즈 표정끼리 얼굴 밖 차이(neutral 대비, 얼굴 상자 밖 다른 픽셀 수)
import sys, os, glob, json, re
import numpy as np, cv2
from PIL import Image

root, out = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(os.path.join(root, "*", "*.png")))
pat = re.compile(r"^(ria|jihyun|yujin|seoyun)_([a-z]+_pose\d\d)_([a-z]+)\.png$")
K3 = np.ones((3, 3), np.uint8)


def load(p):
    return np.asarray(Image.open(p).convert("RGBA"))


def lap(gray, mask):
    v = cv2.Laplacian(gray, cv2.CV_32F, ksize=3)
    return float(v[mask].var()) if mask.sum() > 100 else 0.0


def hue_masks(rgb):
    r, g, b = [rgb[..., i].astype(int) for i in range(3)]
    green = (g > r + 25) & (g > b + 15)
    blue = (b > r + 30) & (b > g + 10)
    purple = (b > g + 25) & (r > g + 15) & (abs(r - b) < 50)
    pink = (r > g + 45) & (b > g + 20) & (r > b + 10) & (r > 170)
    return {"green": green, "blue": blue, "purple": purple, "pink": pink}


rows, groups = {}, {}
for p in files:
    n = os.path.basename(p); m = pat.match(n)
    a = load(p); A = a[..., 3]; rgb = a[..., :3]
    r = {"file": os.path.relpath(p, root).replace("\\", "/"), "size": list(Image.open(p).size), "mode": Image.open(p).mode}
    body = A > 16
    ys, xs = np.where(body)
    top, bot = int(ys.min()), int(ys.max()); hgt = bot - top
    # 떨어진 조각
    nlab, lab, st, _ = cv2.connectedComponentsWithStats(body.astype(np.uint8), 8)
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    frags = [dict(x=int(st[i, 0]), y=int(st[i, 1]), w=int(st[i, 2]), h=int(st[i, 3]), area=int(st[i, 4]))
             for i in range(1, nlab) if i != big and st[i, 4] >= 5]
    r["fragments"] = len(frags); r["fragments_list"] = sorted(frags, key=lambda d: -d["area"])[:8]
    # 알파 구멍: 투명(≤16) 영역 중 테두리에 닿지 않고 면적 1~400px(팔·다리 사이 큰 틈은 제외)
    hole = (~body).astype(np.uint8)
    nh, lh, sh, _ = cv2.connectedComponentsWithStats(hole, 4)
    H, W = A.shape
    holes = [dict(x=int(sh[i, 0]), y=int(sh[i, 1]), w=int(sh[i, 2]), h=int(sh[i, 3]), area=int(sh[i, 4])) for i in range(1, nh)
             if sh[i, 0] > 0 and sh[i, 1] > 0 and sh[i, 0] + sh[i, 2] < W and sh[i, 1] + sh[i, 3] < H and sh[i, 4] <= 400]
    # 반투명 핀홀: 불투명(≥250)에 둘러싸인 알파 17~200 픽셀
    opaque = (A >= 250).astype(np.uint8)
    surround = cv2.erode(cv2.dilate(opaque, K3, iterations=2), K3, iterations=2) > 0
    pin = surround & (A > 16) & (A < 200)
    r["holes"] = len(holes); r["holes_list"] = sorted(holes, key=lambda d: -d["area"])[:8]; r["pinholes_px"] = int(pin.sum())
    # 외곽 계단: 경계 픽셀(몸이면서 바로 옆이 투명) 중 알파 255인 비율. 머리(위 30%)와 전체.
    edge = body & (cv2.dilate((~body).astype(np.uint8), K3) > 0)
    hard = edge & (A >= 250)
    head = np.zeros_like(body); head[top:top + int(hgt * 0.30)] = True
    r["hard_edge_all"] = round(float(hard.sum()) / max(edge.sum(), 1), 3)
    r["hard_edge_hair"] = round(float((hard & head).sum()) / max((edge & head).sum(), 1), 3)
    # 계단 모양: 머리 경계 윤곽을 따라가며 1px 단위 직각 꺾임 비율
    cs, _ = cv2.findContours((A > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :]
    sel = c[(c[:, 1] >= top) & (c[:, 1] < top + int(hgt * 0.30))]
    if len(sel) > 50:
        d = np.diff(sel, axis=0); axis = (d[:, 0] == 0) | (d[:, 1] == 0)
        r["stair_hair"] = round(float(axis.mean()), 3)
    else:
        r["stair_hair"] = None
    # 배경색 번짐: 경계 바깥쪽 띠(알파 17~250 + 경계 2px)와 안쪽 띠(경계에서 4~10px 안) 색 비율 비교
    band = (cv2.dilate(edge.astype(np.uint8), K3, iterations=1) > 0) & body
    inner = (cv2.erode(body.astype(np.uint8), K3, iterations=4) > 0) & ~(cv2.erode(body.astype(np.uint8), K3, iterations=10) > 0)
    hm = hue_masks(rgb); fr = {}
    for k, v in hm.items():
        e = float((v & band).sum()) / max(band.sum(), 1); i = float((v & inner).sum()) / max(inner.sum(), 1)
        fr[k] = [round(e, 4), round(i, 4), int((v & band).sum())]
    r["fringe"] = fr
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    r["sharp_all"] = round(lap(gray, body & (A >= 250)), 1)
    r["_top"], r["_bot"] = top, bot
    rows[n] = r
    if m:
        groups.setdefault((m.group(1), m.group(2)), {})[m.group(3)] = (n, a)

# 같은 포즈: 얼굴 상자, 얼굴 밖 차이, 얼굴 선명도 비율
for (who, pose), ex in groups.items():
    base_name = "neutral" if "neutral" in ex else sorted(ex)[0]
    bn, ba = ex[base_name]
    top, bot = rows[bn]["_top"], rows[bn]["_bot"]; hgt = bot - top
    union = np.zeros(ba.shape[:2], bool)
    diffs = {}
    for e, (n, a) in ex.items():
        if e == base_name: continue
        dm = np.abs(a.astype(int) - ba.astype(int)).max(-1) > 8
        diffs[e] = dm
        union |= dm
    headzone = np.zeros_like(union); headzone[top:top + int(hgt * 0.22)] = True
    u = union & headzone
    if u.sum() > 50:
        yy, xx = np.where(u)
        # 얼굴 상자: 머리 영역 차이의 1~99% 범위 + 12px
        fb = [int(np.percentile(xx, 1)) - 12, int(np.percentile(yy, 1)) - 12, int(np.percentile(xx, 99)) + 12, int(np.percentile(yy, 99)) + 12]
    else:
        fb = None
    fm = np.zeros_like(union)
    if fb: fm[max(fb[1], 0):fb[3], max(fb[0], 0):fb[2]] = True
    bgray = cv2.cvtColor(ba[..., :3], cv2.COLOR_RGB2GRAY)
    face_sharp_base = lap(bgray, fm & (ba[..., 3] >= 250)) if fb else 0
    for e, (n, a) in ex.items():
        r = rows[n]; r["pose_group"] = f"{who}_{pose}"; r["face_box"] = fb; r["base"] = base_name
        if e != base_name:
            dm = diffs[e]
            r["outside_face_diff_px"] = int((dm & ~fm).sum())
            ys2, xs2 = np.where(dm & ~fm)
            r["outside_face_diff_bbox"] = [int(xs2.min()), int(ys2.min()), int(xs2.max()), int(ys2.max())] if len(xs2) else None
        else:
            r["outside_face_diff_px"] = 0; r["outside_face_diff_bbox"] = None
        g = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY)
        fs = lap(g, fm & (a[..., 3] >= 250)) if fb else 0
        r["sharp_face"] = round(fs, 1)
        r["sharp_face_ratio"] = round(fs / face_sharp_base, 3) if face_sharp_base else None
for r in rows.values():
    r.pop("_top", None); r.pop("_bot", None)
json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("checked", len(rows), "->", out)
