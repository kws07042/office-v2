"""마스터 얼굴(face_box) 위치를 몸 그림에서 넓게(±R) 찾아 face_graft --shift 값을 출력한다. 로컬 처리만.
사용: python find_face_shift.py <body.png> <master.png> x0,y0,x1,y1 [R=160]"""
import sys
import numpy as np, cv2
from PIL import Image
b, m, box = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(",")]
R = int(sys.argv[4]) if len(sys.argv) > 4 else 160
g = lambda p: cv2.cvtColor(np.asarray(Image.alpha_composite(Image.new("RGBA", Image.open(p).size, (128, 128, 128, 255)), Image.open(p).convert("RGBA")).convert("RGB")), cv2.COLOR_RGB2GRAY)
gb, gm = g(b), g(m)
x0, y0, x1, y1 = box
best = None
for s in (0.9, 0.95, 1.0, 1.05, 1.1):
    tpl = cv2.resize(gm[y0:y1, x0:x1], None, fx=s, fy=s)
    win = gb[max(0, y0 - R):y1 + R, max(0, x0 - R):x1 + R]
    res = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED); _, sc, _, loc = cv2.minMaxLoc(res)
    cx = max(0, x0 - R) + loc[0] + tpl.shape[1] / 2 - (x0 + x1) / 2
    cy = max(0, y0 - R) + loc[1] + tpl.shape[0] / 2 - (y0 + y1) / 2
    if best is None or sc > best[0]:
        best = (sc, s, int(round(cx)), int(round(cy)))
print("score %.3f scale %.2f shift %d,%d" % best)
