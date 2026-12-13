# strand_gaps.py <characters 폴더> <out.json> — 머리카락 끊김 후보 찾기(읽기 전용).
# 가는 부분(폭 약 5px 이하)의 골격 끝점끼리, 서로 다른 가는 조각에 속하고 12px 안에서 마주 보면 '끊김 후보'.
# 떨어진 조각(불투명 기준 본체와 안 이어진 3px 이상)도 함께 기록.
import sys, os, glob, json
import numpy as np, cv2
from PIL import Image
from skimage.morphology import skeletonize

root, out = sys.argv[1], sys.argv[2]
K = np.ones((3, 3), np.uint8)


def endpoints(sk):
    n = cv2.filter2D(sk.astype(np.uint8), -1, K, borderType=cv2.BORDER_CONSTANT) - sk.astype(np.uint8)
    return np.argwhere(sk & (n == 1))


def tangent(sk, y, x, steps=6):
    # 끝점에서 골격을 따라 들어가며 방향(끝점 쪽을 향하는 단위벡터)
    pts = [(y, x)]; seen = {(y, x)}; cy, cx = y, x
    for _ in range(steps):
        nxt = None
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                p = (cy + dy, cx + dx)
                if p in seen or not (0 <= p[0] < sk.shape[0] and 0 <= p[1] < sk.shape[1]): continue
                if sk[p]: nxt = p
        if nxt is None: break
        seen.add(nxt); pts.append(nxt); cy, cx = nxt
    v = np.array(pts[0], float) - np.array(pts[-1], float)
    nv = np.linalg.norm(v)
    return v / nv if nv > 0 else v


res = {}
for f in sorted(glob.glob(os.path.join(root, "*", "*_neutral.png"))):
    name = os.path.basename(f)[:-12]
    A = np.asarray(Image.open(f).convert("RGBA"))[..., 3]
    m = (A > 128).astype(np.uint8)
    thick = cv2.dilate(cv2.erode(m, np.ones((6, 6), np.uint8)), np.ones((6, 6), np.uint8))
    thin = (m > 0) & ~(cv2.dilate(thick, K, iterations=1) > 0)
    k, lab, st, _ = cv2.connectedComponentsWithStats(thin.astype(np.uint8), 8)
    sk = skeletonize(thin)
    eps = endpoints(sk)
    cand = []
    for i in range(len(eps)):
        y1, x1 = eps[i]; l1 = lab[y1, x1]
        if st[l1, 4] < 2: continue
        t1 = tangent(sk, y1, x1)
        for j in range(i + 1, len(eps)):
            y2, x2 = eps[j]; l2 = lab[y2, x2]
            if l2 == l1 or st[l2, 4] < 2: continue
            d = np.hypot(y2 - y1, x2 - x1)
            if d < 2 or d > 12: continue
            u = np.array([y2 - y1, x2 - x1], float) / d
            t2 = tangent(sk, y2, x2)
            small = min(st[l1, 4], st[l2, 4]) < 6
            # 두 끝이 서로를 향하고(끝 방향이 상대 쪽), 그 사이가 투명(틈)일 때. 아주 작은 점 조각(점선 가닥)은 방향 대신 거리 6px 이하로
            if small:
                if d > 6: continue
            elif np.dot(t1, u) < 0.5 or np.dot(t2, -u) < 0.5: continue
            ys = np.linspace(y1, y2, int(d) + 1).round().astype(int); xs = np.linspace(x1, x2, int(d) + 1).round().astype(int)
            if (A[ys, xs] < 128).sum() < 1: continue
            cand.append([int(x1), int(y1), int(x2), int(y2), round(float(d), 1)])
    k2, lab2, st2, _ = cv2.connectedComponentsWithStats(m, 8)
    big = 1 + int(np.argmax(st2[1:, 4]))
    floats = [[int(st2[i, 0]), int(st2[i, 1]), int(st2[i, 2]), int(st2[i, 3]), int(st2[i, 4])] for i in range(1, k2) if i != big and st2[i, 4] >= 3]
    res[name] = {"gaps": cand, "floats": floats}
    print(name, "끊김후보", len(cand), "떨어진조각", len(floats))
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("총 끊김후보", sum(len(v["gaps"]) for v in res.values()), "떨어진조각", sum(len(v["floats"]) for v in res.values()))
