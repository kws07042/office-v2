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
