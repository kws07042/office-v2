# fix_body.py — 포즈·표정별 부분 수정 함수. 이름 규칙:
#   <who>_<pose>(N)            : 공통 몸(neutral) 수정
#   <who>_<pose>_<expr>(Es)    : 합성 전 표정 이미지 수정
#   <who>_<pose>_<expr>_mask(m): 합성 마스크 조정
#   <who>_<pose>_<expr>_post(o): 합성 후 수정
from fixlib import *


def _poly_mask(shape, pts, soft=1.2):
    m = np.zeros(shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    f = cv2.GaussianBlur(m.astype(np.float32), (0, 0), soft) if soft else m.astype(np.float32)
    return np.maximum(f, m * 1.0)


def jihyun_office_pose01_protect(body):
    # 턱에 댄 오른손 검지 끝: 표정 원본들에는 지워져 있으므로 공통 몸의 손가락을 항상 위에 둔다
    return _poly_mask(body.shape, [(511, 219), (525, 219), (534, 258), (534, 274), (511, 274)])


def jihyun_office_pose01(N):
    # 왼쪽 어깨 위 점선처럼 끊긴 가는 머리카락 한 가닥 → 매끈한 한 가닥으로
    return redraw_strand(N, (436, 168, 452, 262))


def jihyun_special_pose01(N):
    # 얼굴 왼쪽 가는 호 모양 가닥이 원본부터 점선처럼 끊김(2026-12-13 사용자 지적) → 한 가닥으로 다시 그림
    return redraw_strand(N, (422, 160, 446, 268))


# jihyun_winter_pose01: 왼쪽 어깨 V자는 코트 어깨 주름 디자인으로 보여 손대지 않음(확인 필요).


def jihyun_office_pose03(N):
    # 왼쪽 어깨 쪽 머리의 살구색(탈색처럼 보이는) 가닥 → 같은 머리의 장밋빛 하이라이트 색으로. 명암 유지, 손·재킷 흰 테두리 제외
    poly = _poly_mask(N.shape, [(395, 268), (428, 238), (463, 238), (463, 276), (440, 300), (426, 330), (418, 397), (399, 397), (399, 428), (356, 428), (356, 370)], soft=0)
    rgb = N[..., :3].astype(np.float32); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    peach = np.clip((g - 110) / 50, 0, 1) * (r > 170) * ((r - b) > 30) * (N[..., 3] > 0)
    w = (peach * poly)[..., None]
    w = np.maximum(w, cv2.GaussianBlur(w[..., 0], (0, 0), 0.8)[..., None] * (poly[..., None] > 0) * (r[..., None] > 120))
    gain = np.array([171 / 246, 87 / 208, 87 / 184], np.float32)
    out = N.copy()
    out[..., :3] = (rgb * (1 - w) + rgb * gain * w).round().clip(0, 255).astype(np.uint8)
    return out


def _clean_above_lid(img, boxes, up=6, keep=1):
    """감은 눈 선(진한 곡선) 바로 위의 중간 밝기 잔상(회색 속눈썹 번짐)을 주변 피부색으로 메운다."""
    out = img.copy(); rgb = img[..., :3].astype(np.float32); lum = rgb.mean(-1)
    for (x0, y0, x1, y1) in boxes:
        L = lum[y0:y1, x0:x1]; dark = (L < 60).astype(np.uint8)
        # 진한 선의 각 열 맨 윗점 위쪽 up px 띠
        band = np.zeros_like(dark)
        for x in range(dark.shape[1]):
            ys = np.where(dark[:, x])[0]
            if len(ys): t = ys.min(); band[max(0, t - up):max(0, t - keep), x] = 1
        RB = rgb[y0:y1, x0:x1, 0] - rgb[y0:y1, x0:x1, 2]
        m = band.astype(bool) & (((L > 70) & (L < 216)) | (RB < 44))
        if not m.any(): continue
        mm = np.zeros(lum.shape, np.uint8); mm[y0:y1, x0:x1] = m
        mm = cv2.dilate(mm, np.ones((2, 2), np.uint8))
        bgr = np.ascontiguousarray(out[..., 2::-1])
        fixed = cv2.inpaint(bgr, mm, 3, cv2.INPAINT_TELEA)[..., ::-1]
        out[..., :3][mm > 0] = fixed[mm > 0]
    return out


def jihyun_casual_pose02_smile(Es):
    return _clean_above_lid(Es, [(482, 176, 528, 192), (560, 158, 602, 174)])


_OUT = "C:/Users/rhgks/Documents/Codex/office-v2-comfy/CharacterArt/candidates/comfy-v004/characters"


def _erase_mouth(img, box, drop=10, grow=2):
    """box 안에서 피부보다 G가 drop 이상 낮은 픽셀(입선·입술)을 LaMa로 피부로 메운다."""
    from lama_run import inpaint
    x0, y0, x1, y1 = box; g = img[y0:y1, x0:x1, 1].astype(int)
    m = np.zeros(img.shape[:2], np.uint8); m[y0:y1, x0:x1] = g < np.median(g) - drop
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=grow)
    P = 56; X0, Y0, X1, Y1 = max(0, x0 - P), max(0, y0 - P), x1 + P, y1 + P  # 주변 맥락 포함해 잘라서
    out = img.copy()
    res = inpaint(np.ascontiguousarray(img[Y0:Y1, X0:X1, :3]), m[Y0:Y1, X0:X1] > 0)
    # LaMa는 잘라 넣은 영역 전체를 다시 그려 색이 바뀐다(지현 집2 슬픔 눈이 빨개진 원인) → 지운 자리(+1px 부드럽게)만 붙인다
    w = cv2.GaussianBlur(cv2.dilate(m[Y0:Y1, X0:X1], np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)[..., None]
    out[Y0:Y1, X0:X1, :3] = (img[Y0:Y1, X0:X1, :3] * (1 - w) + res * w).round().clip(0, 255).astype(np.uint8)
    return out


def _paste_lines(dst, src, sbox, center, scale=1.0, angle=0.0):
    """src의 sbox 안 선·입술 명암(피부 대비 어두운 비율)만 곱하기로 dst의 center에 얹는다."""
    x0, y0, x1, y1 = sbox; P = src[y0:y1, x0:x1, :3].astype(np.float32)
    ref = np.median(P.reshape(-1, 3), axis=0)
    ratio = np.clip(P / ref, 0, 1)
    ratio = np.where(ratio.min(-1, keepdims=True) > 0.97, 1.0, ratio)
    h, w = ratio.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
    M[0, 2] += center[0] - w / 2; M[1, 2] += center[1] - h / 2
    R = cv2.warpAffine(ratio, M, (dst.shape[1], dst.shape[0]), flags=cv2.INTER_CUBIC, borderValue=(1, 1, 1))
    out = dst.copy(); out[..., :3] = (dst[..., :3].astype(np.float32) * np.clip(R, 0, 1)).round().clip(0, 255).astype(np.uint8)
    return out


def jihyun_home_pose02_sad(Es):
    # 슬픔인데 웃는 입 → 같은 지현 집1 sad의 입(선·입술 명암)으로. 집1 결과(characters/)가 먼저 만들어져 있어야 한다.
    e = _erase_mouth(Es, (526, 216, 574, 245))
    src = load(f"{_OUT}/jihyun/jihyun_home_pose01_sad.png")
    return _paste_lines(e, src, (536, 224, 568, 242), (550, 232), scale=0.9)


def jihyun_home_pose02_serious(Es):
    e = _erase_mouth(Es, (526, 216, 574, 245))
    src = load(f"{_OUT}/jihyun/jihyun_home_pose01_serious.png")
    return _paste_lines(e, src, (528, 224, 566, 242), (549, 232), scale=0.9)


# ---------------- 유진 ----------------
_SRC = "C:/Users/rhgks/Documents/Codex/office-v2-comfy/Source/game/images/characters"


def _neutral_from_smile(N, who, pose, mbox, center, keep_box):
    """neutral 얼굴이 다른 표정과 어긋날 때: 같은 포즈 smile 얼굴에서 입만 neutral 입으로 바꿔 새 neutral 얼굴로."""
    S = load(f"{_SRC}/{who}/{who}_{pose}_smile.png")
    S2 = _erase_mouth(S, mbox, drop=8)
    x0, y0, x1, y1 = mbox
    S2 = _paste_lines(S2, N, (x0 - 4, y0 - 4, x1 + 4, y1 + 4), center, scale=1.0)
    m = feature_mask(N, S2, keep_box)
    out, _ = compose_face(N, S2, m, extra=soft_diff(N, S2, keep_box))
    out[..., 3] = N[..., 3]
    return out


def yujin_home_pose02(N):
    # neutral만 안경테 모양·렌즈 위치가 다르고 흐림 → smile 얼굴 + neutral 입(확인 필요)
    return _neutral_from_smile(N, "yujin", "home_pose02", (500, 216, 544, 232), (522, 224), (434, 124, 591, 252))


def yujin_casual_pose02(N):
    # neutral만 눈 색이 옅은 회갈색 → smile 얼굴 + neutral 입(확인 필요)
    return _neutral_from_smile(N, "yujin", "casual_pose02", (498, 212, 550, 228), (524, 220), (433, 121, 592, 255))


def _smooth_hatch(img, boxes, sigma=2.2):
    """렌즈 안 빗금 홍조를 부드러운 홍조로: 밝은 피부·홍조 픽셀만 흐린 값으로 바꾼다(안경테·속눈썹 같은 어두운 선과 그 2px 주변은 그대로)."""
    out = img.copy(); rgb = img[..., :3].astype(np.float32); lum = rgb.mean(-1)
    for (x0, y0, x1, y1) in boxes:
        sub = rgb[y0:y1, x0:x1]; L = lum[y0:y1, x0:x1]
        dark = cv2.dilate((L < 150).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        ok = (~dark).astype(np.float32)
        acc = cv2.GaussianBlur(sub * ok[..., None], (0, 0), sigma); w = cv2.GaussianBlur(ok, (0, 0), sigma)
        bl = acc / np.maximum(w, 1e-3)[..., None]
        sel = ~dark
        o = out[y0:y1, x0:x1, :3]; o[sel] = bl[sel].round().clip(0, 255).astype(np.uint8)
    return out


# laugh: 렌즈 안 빗금 홍조 → blush 표정처럼 부드러운 홍조(획만 펴고 색은 유지)
def _clean_pale(img, boxes, rb=22, lo=120):
    """감은 눈 위 회백색 속눈썹 획(흰 얼룩처럼 보임) → 주변 피부로 메움. 붉은 쌍꺼풀 선·피부(R-B 큼)는 제외."""
    out = img.copy()
    for (x0, y0, x1, y1) in boxes:
        sub = out[y0:y1, x0:x1, :3].astype(int)
        L = sub @ np.array([0.299, 0.587, 0.114])
        m = (((sub[..., 0] - sub[..., 2]) < rb) & (L > lo)).astype(np.uint8)
        m = cv2.dilate(m, np.ones((3, 3), np.uint8))
        red = cv2.dilate((((sub[..., 0] - sub[..., 2]) > 50) & (L < 215)).astype(np.uint8), np.ones((3, 3), np.uint8))
        m = m & (1 - red)  # 붉은 쌍꺼풀 선과 그 1px 주변은 보호
        out[y0:y1, x0:x1, :3] = cv2.inpaint(np.ascontiguousarray(out[y0:y1, x0:x1, :3]), m, 3, cv2.INPAINT_TELEA)
    return out


def yujin_office_pose01_laugh(Es):
    # 오른쪽 감은 눈 위 회백색 획 정리(왼쪽은 회색 머리와 겹쳐 제외) + 렌즈 안 빗금 홍조 정리
    return _smooth_hatch(_clean_pale(Es, [(535, 152, 592, 178)]), [(460, 176, 512, 202), (538, 174, 585, 200)])


def yujin_office_pose02_laugh(Es):
    return _smooth_hatch(_clean_pale(Es, [(535, 156, 595, 180)]), [(456, 180, 510, 202), (536, 178, 587, 200)])


def yujin_office_pose03_laugh(Es):
    return _smooth_hatch(Es, [(460, 180, 510, 202), (540, 178, 594, 200)])


def yujin_special_pose01_laugh(Es):
    return _smooth_hatch(_clean_pale(Es, [(537, 160, 592, 184)]), [(465, 185, 512, 207), (535, 183, 589, 205)])


def yujin_special_pose01(N):
    # 재킷·스커트 바깥 가장자리 색이 회색 점선처럼 끊김 → 외곽 2px 띠 색을 띠를 따라 고르게
    return smooth_edge_color(N)




# 리아: 진단 '머리 외곽 (갈색) 점선' — 9개 포즈 모두 외곽 2px 띠 색을 띠를 따라 고르게(알파 정리 전)
def ria_casual_pose01(N):
    return smooth_edge_color(N)


def ria_casual_pose02(N):
    return smooth_edge_color(N)


def ria_home_pose01(N):
    return smooth_edge_color(N)


def ria_home_pose02(N):
    return smooth_edge_color(N)


def ria_office_pose01(N):
    return smooth_edge_color(N)


def ria_office_pose02(N):
    return smooth_edge_color(N)


def ria_office_pose03(N):
    return smooth_edge_color(N)


def ria_special_pose01(N):
    return smooth_edge_color(N)


def ria_winter_pose01(N):
    return smooth_edge_color(N)




# 서윤: 진단 "머리 외곽 점선" — 9개 포즈 모두 외곽 2px 띠 색을 고르게
def seoyun_casual_pose01(N):
    return smooth_edge_color(N)


def seoyun_casual_pose02(N):
    return smooth_edge_color(N)


def seoyun_home_pose01(N):
    return smooth_edge_color(N)


def seoyun_home_pose02(N):
    return smooth_edge_color(N)


def seoyun_office_pose01(N):
    return smooth_edge_color(N)


def seoyun_office_pose02(N):
    return smooth_edge_color(N)


def seoyun_office_pose03(N):
    return smooth_edge_color(N)


def seoyun_special_pose01(N):
    # [알려진] 오른쪽 머리 가닥의 라벤더 점무늬(체크 노이즈) → 머리 띠 안에서만 3x3 중앙값으로 고르게(가닥 색·모양 유지)
    out = N.copy(); x0, y0, x1, y1 = 605, 130, 668, 330
    sub = N[y0:y1, x0:x1]; med = cv2.medianBlur(np.ascontiguousarray(sub[..., :3]), 3)
    rgb = sub[..., :3].astype(np.int16); lum = rgb.mean(-1)
    # 머리(푸른·라벤더 계열, b>=r)만 바꾸고 후드(베이지, r>b)·검은 외곽선(lum<=45)은 원본 유지 → 후드 모서리 선이 점으로 끊기지 않게
    sel = (sub[..., 3] > 230) & (rgb[..., 2] >= rgb[..., 0]) & (lum > 45) & (med.astype(np.int16).mean(-1) > 45)
    o = out[y0:y1, x0:x1, :3]; o[sel] = med[sel]
    # 후드 모서리 안쪽의 흰 잔점(원본 합성 자국) → 주변 베이지로 메움
    hx0, hy0, hx1, hy1 = 600, 280, 640, 310
    h = out[hy0:hy1, hx0:hx1, :3]; hm = (h.astype(np.int16).mean(-1) > 228).astype(np.uint8)
    if hm.any():
        out[hy0:hy1, hx0:hx1, :3] = cv2.inpaint(np.ascontiguousarray(h), cv2.dilate(hm, np.ones((3, 3), np.uint8)), 2, cv2.INPAINT_TELEA)
    return smooth_edge_color(out)


def seoyun_winter_pose01(N):
    return smooth_edge_color(N)




# 서윤: 입술·턱에 댄 손가락과 턱 아래(손·목)는 표정마다 섞이지 않게 공통 몸 고정
def _finger_below(body, finger, below_y):
    m = _poly_mask(body.shape, finger)
    m[below_y:, :] = 1.0
    return m


def seoyun_casual_pose01_protect(body):
    return _finger_below(body, [(512, 232), (530, 232), (562, 292), (536, 300)], 262)


def seoyun_home_pose01_protect(body):
    return _finger_below(body, [(512, 240), (528, 240), (560, 300), (535, 305)], 266)


def seoyun_special_pose01_protect(body):
    return _finger_below(body, [(524, 228), (540, 228), (572, 285), (548, 292)], 255)


def seoyun_winter_pose01_protect(body):
    return _finger_below(body, [(513, 236), (530, 236), (565, 300), (540, 305)], 262)


def seoyun_casual_pose01_blush(Es):
    # 홍조가 세로 줄무늬 사각형(합성 자국) → 부드러운 홍조. 점·속눈썹 같은 어두운 선과 주변은 그대로
    return _smooth_hatch(Es, [(466, 180, 504, 228), (534, 180, 566, 228)], sigma=2.6)


def _blush_boxes(Es, who, pose, pad=6, min_area=150):
    """blush 표정이 neutral보다 붉어진 볼 영역(가장 큰 덩어리 2개)의 상자."""
    N = load(f"{_SRC}/{who}/{who}_{pose}_neutral.png")
    e = cv2.GaussianBlur(Es[..., :3].astype(np.float32), (0, 0), 3); n = cv2.GaussianBlur(N[..., :3].astype(np.float32), (0, 0), 3)
    red = ((n[..., 1] - e[..., 1]) > 6) & ((e[..., 0] - e[..., 1]) > (n[..., 0] - n[..., 1]) + 4) & (Es[..., 3] > 250)
    k, lab, st, _ = cv2.connectedComponentsWithStats(red.astype(np.uint8), 8)
    idx = sorted(range(1, k), key=lambda i: -st[i, 4])[:2]
    return [(int(st[i, 0]) - pad, int(st[i, 1]) - pad, int(st[i, 0] + st[i, 2]) + pad, int(st[i, 1] + st[i, 3]) + pad) for i in idx if st[i, 4] >= min_area]


def _seoyun_blush(pose):
    def f(Es):
        # 세로 줄무늬 홍조(합성 자국) → 부드러운 홍조. 점·속눈썹 등 어두운 선과 그 주변은 그대로
        return _smooth_hatch(Es, _blush_boxes(Es, "seoyun", pose), sigma=2.6)
    return f


seoyun_casual_pose02_blush = _seoyun_blush("casual_pose02")
seoyun_office_pose01_blush = _seoyun_blush("office_pose01")
seoyun_office_pose02_blush = _seoyun_blush("office_pose02")
seoyun_special_pose01_blush = _seoyun_blush("special_pose01")
seoyun_winter_pose01_blush = _seoyun_blush("winter_pose01")


# 지현·유진 몸 외곽: 점선처럼 끊긴 외곽선 색을 리아·서윤과 같은 방식으로 고르게(2026-12-12 전수 확대 검수 후 추가)
def _with_edge(f):
    def g(N):
        return smooth_edge_color(f(N) if f else N)
    return g


for _g in ["jihyun_casual_pose01", "jihyun_casual_pose02", "jihyun_home_pose01", "jihyun_home_pose02", "jihyun_office_pose01",
           "jihyun_office_pose02", "jihyun_office_pose03", "jihyun_special_pose01", "jihyun_winter_pose01",
           "yujin_casual_pose01", "yujin_casual_pose02", "yujin_home_pose01", "yujin_home_pose02", "yujin_office_pose01",
           "yujin_office_pose02", "yujin_office_pose03", "yujin_winter_pose01"]:
    globals()[_g] = _with_edge(globals().get(_g))


def yujin_home_pose01_protect(body):
    # 얼굴 밖 왼쪽 아래 머리끝 틈 가장자리(476~490, 250~262): 표정 원본마다 미세하게 다른 머리끝 → 공통 몸 유지(외곽 색 고르기 후 잔여 2~3px 발생 자리)
    p = np.zeros(body.shape[:2], np.float32); p[250:262, 476:490] = 1
    return p
