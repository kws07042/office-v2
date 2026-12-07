# 6차: 캐주얼2 안경 잡은 검지 끝과 머리 사이의 옅은 회색 머리카락 조각 지우기. 로컬 파일만.
# 줄마다 오른쪽 머리 본체(불투명 연속 구간)의 왼쪽 끝을 찾고, 그 왼쪽~검지 사이의 살색·손가락 외곽선 아닌 픽셀만 지운다.
import sys, numpy as np, cv2
from PIL import Image
p_in, p_out = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(p_in).convert("RGBA")).copy()
R, G, B, A = [a[..., i].astype(int) for i in range(4)]
skin = (R > G + 25) & (R > 150) & (A > 128)
dark = np.maximum(np.maximum(R, G), B) < 70
near_skin = cv2.dilate(skin.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
n = 0
for y in range(262, 342):
    x = 868
    while x > 815 and (A[y, x] > 200 or A[y, x - 1] > 200 or A[y, x - 2] > 200): x -= 1  # 1~2px 틈은 건너뜀
    hx = x + 1  # 머리 본체 시작
    for xx in range(815, hx - 4):  # 머리 가장자리 안티앨리어싱 4px은 남김
        if A[y, xx] and not skin[y, xx] and not (dark[y, xx] and near_skin[y, xx]):
            a[y, xx, 3] = 0; n += 1
# 아래쪽(검지 마디 위) 남은 옅은 조각: 머리 본체가 없는 좁은 범위만
for y in range(342, 358):
    for xx in range(815, 840):
        if a[y, xx, 3] and a[y, xx, 3] < 230 and not skin[y, xx] and not (dark[y, xx] and near_skin[y, xx]):
            a[y, xx, 3] = 0; n += 1
Image.fromarray(a).save(p_out); print(p_out, n, "px")
