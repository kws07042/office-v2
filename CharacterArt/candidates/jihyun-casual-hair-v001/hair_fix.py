"""지현 생활복 머리 정리: (1) pose02 왼쪽 머리 볼륨 살리기(바깥으로 밀기), (2) 머리 테두리 지저분한 점·가는 찌꺼기·회청색 얼룩 지우기.
네트워크 없음. 입력 PNG를 읽어 새 PNG를 쓴다(원본 덮어쓰기 안 함).
사용: python -I hair_fix.py <in.png> <out.png> [--volume]
"""
import sys
import numpy as np, cv2
from PIL import Image


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def volume_left(a, amp=22.0):
    """pose02 전용: 얼굴 왼쪽(화면 기준) 머리를 최대 amp px 바깥으로 민다.
    머리 띠 전체를 통째로 옮기고, 얼굴 윤곽 8px 앞의 짧은 구간(그늘진 안쪽 머리)만 늘려 틈을 메운다. 얼굴·윤곽선은 그대로."""
    H, W = a.shape[:2]
    ys = np.arange(H, dtype=np.float32)
    xs = np.arange(W, dtype=np.float32)[None, :]
    A = (amp * smoothstep(55, 115, ys) * (1 - smoothstep(205, 262, ys)))[:, None]
    # xa(y): 얼굴 피부 시작(neutral 및 전 표정 최솟값) - 8px. 정수리 위는 머리뿐이라 안쪽까지.
    ky = np.array([0, 70, 125, 200, 230, H], np.float32)
    kx = np.array([500, 500, 460, 460, 480, 480], np.float32)
    xa = np.interp(ys, ky, kx)
    # 행마다 들쭉날쭉하면 머리결이 물결치므로 크게 부드럽게
    xa = np.convolve(np.pad(xa, 30, mode='edge'), np.ones(61) / 61, 'valid')[:, None]
    R = A + 12.0
    t = np.clip((xa - xs) / np.maximum(R, 1e-3), 0, 1)   # 얼굴쪽 0 → 바깥쪽 1
    dx = (A * smoothstep(0, 1, t)).astype(np.float32)
    mapx = (xs + dx).astype(np.float32)
    mapy = np.repeat(ys[:, None], W, axis=1).astype(np.float32)
    f = a.astype(np.float32) / 255
    pm = f.copy(); pm[..., :3] *= pm[..., 3:4]
    out = cv2.remap(pm, mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    out = np.clip(out, 0, 1)
    al = out[..., 3:4]
    rgb = np.where(al > 1e-4, out[..., :3] / np.maximum(al, 1e-4), 0)
    res = np.concatenate([rgb, al], 2)
    return (np.clip(res, 0, 1) * 255 + .5).astype(np.uint8)


def volume_layer(a, amp=16.0, band=(405, 462), y0=85, y1=150, shade=0.8):
    """pose02 전용(v2): 원래 왼쪽 머리 띠(x band)를 그대로 복사해 amp px 왼쪽으로 옮긴 뒤 원본 '뒤'에 깐다.
    원본 픽셀은 하나도 바뀌지 않고, 투명하던 바깥에만 선명한 머리 가닥이 한 겹 더 생긴다(흐림·번짐 없음)."""
    H, W = a.shape[:2]
    ys = np.arange(H, dtype=np.float32)
    A = amp * smoothstep(y0, y1, ys) * (1 - smoothstep(215, 268, ys))   # 관자놀이 아래에서 뒤로 비져나오게
    r, g, b, al = [a[..., i].astype(np.int32) for i in range(4)]
    lum = (r * 299 + g * 587 + b * 114) // 1000
    hair = (((r > g + 25) & (g < 135)) | (lum < 70)) & (al > 0)
    src = a.copy()
    keep = np.zeros((H, W), bool); keep[:, band[0]:band[1]] = True
    src[~(keep & hair & (al > 160))] = 0   # 옅은 낱가닥 찌꺼기는 복사하지 않음
    src[..., :3] = (src[..., :3].astype(np.float32) * shade).astype(np.uint8)   # 뒷머리라 조금 어둡게
    xs = np.arange(W, dtype=np.float32)[None, :]
    mapx = (xs + A[:, None]).astype(np.float32)
    mapy = np.repeat(ys[:, None], W, axis=1).astype(np.float32)
    f = src.astype(np.float32) / 255; f[..., :3] *= f[..., 3:4]
    cp = cv2.remap(f, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    o = a.astype(np.float32) / 255; o[..., :3] *= o[..., 3:4]
    res = o + cp * (1 - o[..., 3:4])          # 원본이 위, 복사본은 뒤
    al2 = res[..., 3:4]
    rgb = np.where(al2 > 1e-4, res[..., :3] / np.maximum(al2, 1e-4), 0)
    return (np.clip(np.concatenate([rgb, al2], 2), 0, 1) * 255 + .5).astype(np.uint8)


def clean_edges(a, skip_boxes=(), boxes=None, pockets=None, wide_close=()):
    """boxes(없으면 전체) 안의 머리 테두리만: 1~2px 돌기·점선 찌꺼기 제거(알파 미디언), 반투명 테두리와 회청색 얼룩을 주변 머리색으로."""
    r, g, b, al = [a[..., i].astype(np.int32) for i in range(4)]
    lum = (r * 299 + g * 587 + b * 114) // 1000
    hairish = (al > 200) & (((r > g + 25) & (g < 135)) | (r > g + 60) | (lum < 70))
    chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    nonhair = (al > 200) & ~hairish & (chroma >= 22)   # 회색 찌꺼기는 코트·피부로 치지 않음
    excl = cv2.dilate(nonhair.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0   # 코트·피부 윤곽선(어두운 선)까지 보호
    zone = cv2.dilate(hairish.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    edge = cv2.dilate((al < 250).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    R = np.zeros(al.shape, bool)
    if boxes is None:
        R[:] = True
    for x0, y0, x1, y1 in (boxes or []):
        R[y0:y1, x0:x1] = True
    zone = zone & ~excl & edge & R
    # 1) 알파: 미디언(5x5 한 번 + 3x3)으로 점·가는 털 찌꺼기 제거. 새로 채우지는 않음(min).
    # 0) 머리와 1~2px 떨어져 따로 노는 가는 윤곽선: 알파 닫힘으로 틈을 메워 한 덩어리로(메운 곳 색은 아래 2)에서 머리색)
    clo = cv2.morphologyEx(a[..., 3], cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    nal0 = a[..., 3].copy()
    clo5 = cv2.morphologyEx(a[..., 3], cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    for x0, y0, x1, y1 in wide_close:   # 틈이 2~3px인 곳(머리 옆 윤곽선)만 넓게 메움
        clo[y0:y1, x0:x1] = clo5[y0:y1, x0:x1]
    filled = zone & (clo > nal0)
    nal0[filled] = clo[filled]
    med = cv2.medianBlur(nal0, 3)
    nal = nal0.copy()
    nal[zone] = np.minimum(nal0[zone], med[zone])
    # 계단처럼 깔쭉한 윤곽: 알파를 살짝 흐린 뒤 다시 조여 매끈한 안티에일리어싱 윤곽으로(평균 두께 유지)
    gb = cv2.GaussianBlur(nal.astype(np.float32) / 255, (0, 0), 1.0)
    sm = np.clip((gb - 0.5) * 2.4 + 0.5, 0, 1) * 255
    nal = np.where(zone, sm, nal).astype(np.uint8)
    # 남은 아주 옅은 픽셀(<40) 중 주변이 거의 비어 있는 것 제거
    soft = cv2.blur((nal > 40).astype(np.float32), (5, 5))
    nal[zone & (nal < 60) & (soft < 0.35)] = 0
    # 2) 색: 머리 근처 반투명/튀는색 픽셀을 주변 불투명 머리색으로
    src = hairish & (al > 240)
    col = a[..., :3].astype(np.float32) * src[..., None]
    wgt = src.astype(np.float32)
    k = (7, 7)
    cs = cv2.blur(col, k); ws = cv2.blur(wgt, k)
    for _ in range(3):  # 멀리까지 번지게
        need = ws < 1e-3
        cs = np.where(need[..., None], cv2.blur(cs, (9, 9)), cs)
        ws = np.where(need, cv2.blur(ws, (9, 9)), ws)
    near = cs / np.maximum(ws[..., None], 1e-4)
    odd = ((b > r) | ((np.abs(r - g) < 25) & (lum > 105))) & (al > 0)
    fix = zone & ((nal < 235) | odd | filled) & (ws > 1e-3)
    odd = odd | filled
    out = a.copy()
    t = np.where(odd, 1.0, 0.75)[..., None]
    out[..., :3] = np.where(fix[..., None], (a[..., :3] * (1 - t) + near * t), a[..., :3]).astype(np.uint8)
    # 2b) 머리 테두리의 회색 윤곽선(채도 없는 어두운 선)은 짙은 머리 윤곽색으로
    ro, go, bo = [out[..., i].astype(np.int32) for i in range(3)]
    mxo = np.maximum(np.maximum(ro, go), bo); mno = np.minimum(np.minimum(ro, go), bo)
    lo = (ro * 299 + go * 587 + bo * 114) // 1000
    gl = zone & (mxo - mno < 22) & (nal > 0)
    tgt = np.where((lo < 120)[..., None], near * 0.55, near)
    out[..., :3] = np.where(gl[..., None], np.clip(tgt, 0, 255), out[..., :3]).astype(np.uint8)
    # 3) 그림 전체 테두리(투명 3px 이내)의 푸른·회색 얼룩: 근처 불투명(푸르지 않은) 색으로. 지현 생활복엔 푸른 소품 없음.
    r2, g2, b2 = [out[..., i].astype(np.int32) for i in range(3)]
    lum2 = (r2 * 299 + g2 * 587 + b2 * 114) // 1000
    bluish = (b2 > r2 + 8) & (g2 > r2 - 5) & (lum2 > 80)
    greyish = (np.abs(r2 - g2) < 18) & (np.abs(r2 - b2) < 18) & (lum2 > 70)
    near_tr = cv2.dilate((nal < 20).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    bad = near_tr & (nal > 0) & (bluish | (greyish & (nal < 200))) & R & ~excl   # 상자 안, 코트·피부 윤곽 밖에서만
    good = (nal > 240) & ~bluish & ~greyish
    c2 = out[..., :3].astype(np.float32) * good[..., None]; w2 = good.astype(np.float32)
    c2 = cv2.blur(c2, (9, 9)); w2 = cv2.blur(w2, (9, 9))
    for _ in range(3):
        need = w2 < 1e-3
        c2 = np.where(need[..., None], cv2.blur(c2, (11, 11)), c2)
        w2 = np.where(need, cv2.blur(w2, (11, 11)), w2)
    bad &= w2 > 1e-3
    out[..., :3] = np.where(bad[..., None], c2 / np.maximum(w2[..., None], 1e-4), out[..., :3]).astype(np.uint8)
    # 바깥으로 튀어나온 푸른 얼룩 덩어리(투명에 닿은 작은 덩어리)는 지운다
    # 회색 얼룩도 같은 규칙(가방 금속 고리 등은 skip_boxes로 제외)
    gry = greyish & (nal > 0)
    for x0, y0, x1, y1 in skip_boxes:
        gry[y0:y1, x0:x1] = False
    blu = ((bluish | gry) & (nal > 0)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(blu, connectivity=8)
    trm = (nal < 20).astype(np.uint8)
    for i in range(1, n):
        if st[i, 4] > 80 or not R[st[i, 1] + st[i, 3] // 2, st[i, 0] + st[i, 2] // 2]:
            continue
        x, y, w, h = st[i, :4]
        sl = (slice(max(0, y - 3), y + h + 3), slice(max(0, x - 3), x + w + 3))
        mm = lab[sl] == i
        ring = cv2.dilate(mm.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~mm
        if (ring & (trm[sl] > 0)).sum() >= max(3, 0.3 * ring.sum()):
            sub = nal[sl]; sub[mm] = 0; nal[sl] = sub
    # 머리 가닥 사이에 남은 배경(회색·회청색) 주머니: 머리에 둘러싸이고 코트·피부·가방과 떨어진 것만 투명으로
    r3, g3, b3 = [out[..., i].astype(np.int32) for i in range(3)]
    lum3 = (r3 * 299 + g3 * 587 + b3 * 114) // 1000
    mx3 = np.maximum(np.maximum(r3, g3), b3); mn3 = np.minimum(np.minimum(r3, g3), b3)
    gb3 = ((b3 > r3 + 4) & (g3 > r3 - 8)) | (((mx3 - mn3) < 32) & (lum3 > 90))
    mxa = np.maximum(np.maximum(r, g), b); mna = np.minimum(np.minimum(r, g), b)
    gb_orig = (((b > r + 4) & (g > r - 8)) & (lum > 80)) | (((mxa - mna) < 32) & (lum > 90))   # 어두운 윤곽선(푸른 검정)은 제외
    other = (al > 200) & ~hairish & ~gb_orig   # 원본 기준(메운 틈은 코트로 치지 않음)
    PR = np.zeros(al.shape, bool)
    for x0, y0, x1, y1 in (pockets or []):
        PR[y0:y1, x0:x1] = True
    cand = gb_orig & (al > 0) & (nal > 0) & R & PR
    for x0, y0, x1, y1 in skip_boxes:
        cand[y0:y1, x0:x1] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), connectivity=8)
    trn = nal < 20
    for i in range(1, n):
        if st[i, 4] > 400:
            continue
        x, y, w, h = st[i, :4]
        sl = (slice(max(0, y - 4), y + h + 4), slice(max(0, x - 4), x + w + 4))
        mm = lab[sl] == i
        ring = cv2.dilate(mm.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~mm
        rs = max(1, ring.sum())
        f_other = (ring & other[sl]).sum() / rs
        f_hair = (ring & (hairish[sl] | trn[sl])).sum() / rs
        f_h = (ring & hairish[sl]).sum() / rs
        if f_other < 0.15 and f_hair > 0.6 and f_h > 0.3:   # 머리에 닿아 있고 머리·투명에 둘러싸인 배경 찌꺼기만
            grow = cv2.dilate(mm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~hairish[sl] & ~excl[sl]
            sub = nal[sl]; sub[mm | grow] = 0; nal[sl] = sub
    out[..., 3] = nal
    out[out[..., 3] == 0, :3] = 0
    return out, int(zone.sum()), int((a[..., 3] != nal).sum()), int(fix.sum() + bad.sum())


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    a = np.array(Image.open(src).convert('RGBA'))
    if '--volume' in sys.argv:
        a = volume_left(a)
    a, z, ach, cch = clean_edges(a)
    Image.fromarray(a, 'RGBA').save(dst)
    print(dst, 'zone', z, 'alpha_changed', ach, 'color_fixed', cch)
