# notch_find.py <characters 폴더> <out.json> — 외곽의 작은 파임·구멍 후보(읽기 전용).
# 알파>128을 5x5 타원으로 닫았을 때 새로 채워지는 작은 조각(면적 2~40px) 중 둘레의 80% 이상이 몸인 것.
import sys, os, glob, json
import numpy as np, cv2
from PIL import Image
root, out = sys.argv[1], sys.argv[2]
res = {}
for f in sorted(glob.glob(os.path.join(root, "*", "*_neutral.png"))):
    name = os.path.basename(f)[:-12]
    A = np.asarray(Image.open(f).convert("RGBA"))[..., 3]
    m = (A > 128).astype(np.uint8)
    cl = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    new = (cl > 0) & (m == 0)
    k, lab, st, _ = cv2.connectedComponentsWithStats(new.astype(np.uint8), 8)
    c = []
    for i in range(1, k):
        if not (2 <= st[i, 4] <= 40): continue
        comp = (lab == i).astype(np.uint8)
        ring = (cv2.dilate(comp, np.ones((3, 3), np.uint8)) > 0) & (comp == 0)
        frac = float(m[ring].mean())
        if frac >= 0.8:
            c.append([int(st[i, 0]), int(st[i, 1]), int(st[i, 2]), int(st[i, 3]), int(st[i, 4]), round(frac, 2)])
    res[name] = c
    print(name, len(c))
json.dump(res, open(out, "w", encoding="utf-8"), indent=1)
print("총", sum(len(v) for v in res.values()))
