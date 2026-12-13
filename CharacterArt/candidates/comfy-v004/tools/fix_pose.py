# fix_pose.py <who> <pose> [표정,...] — 포즈 하나를 정리해 comfy-v004/characters/<who>/에 쓴다.
# 순서: 원본 neutral → (포즈 전체 선명화) → 몸 부분 수정(fix_body.py의 함수) → 외곽 알파 정리 = 공통 몸
#       각 표정: (흐리면 얼굴 상자 선명화) → 표정이 실제로 다른 곳(눈·눈썹·입·홍조)만 공통 몸 위에 합성.
#       → 얼굴 밖 픽셀과 알파는 모든 표정이 공통 몸과 같다.
# 원본(Source/game/images/characters)은 읽기만 한다. 로컬 파일·로컬 GPU만.
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import *

ROOT = "C:/Users/rhgks/Documents/Codex/office-v2-comfy"
SRC = f"{ROOT}/Source/game/images/characters"
OUT = f"{ROOT}/CharacterArt/candidates/comfy-v004/characters"
DIAG = json.load(open(f"{ROOT}/CharacterArt/candidates/comfy-v004/diag_auto_before.json", encoding="utf-8"))
WORK = os.environ.get("WORK", "C:/Users/rhgks/AppData/Local/Temp/claude/ea17732799471dc1/4b930c19-ec19-41c4-b0c9-ad57769801a1/scratchpad/work")

# 포즈별 설정: box=얼굴 상자(없으면 진단값), body_sharpen=포즈 전체 선명화, face_sharpen_below=이 비율 밑이면 얼굴 선명화
CFG = {
    "jihyun_office_pose02": {"box": [420, 112, 634, 262]},
            # 리아: 머리색이 피부색과 비슷해 진단 상자(정수리부터)를 쓰면 합성 범위가 정수리 머리까지 번짐 → 위쪽을 홍채 윗선-45px(눈썹 높이)로 제한
    "ria_casual_pose01": {"box": [421, 166, 600, 343]},
    "ria_casual_pose02": {"box": [418, 166, 601, 359]},
    "ria_home_pose01": {"box": [432, 166, 624, 308]},
    "ria_home_pose02": {"box": [431, 175, 594, 309]},
    "ria_office_pose01": {"box": [434, 159, 657, 299]},
    "ria_office_pose02": {"box": [434, 158, 670, 299]},
    "ria_office_pose03": {"box": [437, 158, 657, 295]},
    "ria_special_pose01": {"box": [445, 159, 640, 355]},  # 진단 상자는 흔드는 손까지 포함 → 얼굴만
    "ria_winter_pose01": {"box": [447, 166, 674, 304]},
    # body_sharpen(포즈 전체 선명화)은 화질 B안(crisp)과 겹쳐 눈·머리 하이라이트가 과하게 붉어짐(지현 집2 슬픔) → 2026-12-13 모두 끔
    "seoyun_office_pose03": {"box": [438, 105, 605, 275]},  # 진단 상자가 어깨·팔까지 포함 → 얼굴만
}

# 공통 몸 수리 목록(2026-12-13 전수 확대 검수): 끊긴 가닥 잇기(auto_bridge: 상자 안 마주 보는 끝 반복 잇기), 떨어진 조각(floats: 상자),
# 외곽 파임 닫기(close_boxes), 작은 구멍 메우기 제외(hole_exclude: 신발끈 고리·허벅지 사이 등 원래 뚫린 곳)
REPAIR = {
    "ria_special_pose01": {"outline": [["smooth", [193, 290, 300, 405], 1.0, {"line_w": 1.0, "line_rgb": [110, 52, 52]}]]},  # 손가락 외곽 점선·흐림 → 이어진 가는 갈색 선(2026-12-13)
    "ria_office_pose01": {"outline": [["smooth", [209, 299, 305, 412], 1.0, {"line_w": 1.0, "line_rgb": [110, 52, 52]}]]},  # 손가락 외곽 점선·흐림 → 이어진 가는 갈색 선(2026-12-13)
    "seoyun_winter_pose01": {"outline": [["smooth", [535, 1280, 580, 1410], 3.0]]},  # 오른쪽 종아리 외곽 잔돌기(원본) → 매끈한 선(2026-12-13)
    "ria_home_pose01": {"outline": [["smooth", [217, 307, 305, 412], 1.0, {"line_w": 1.0, "line_rgb": [110, 52, 52]}]]},  # 손가락 외곽 점선·흐림 → 이어진 가는 갈색 선(2026-12-13)
    "jihyun_casual_pose01": {"floats": [[730, 520, 745, 545]]},
    "jihyun_casual_pose02": {"alpha_sigma": 3.5, "alpha_band": 4},  # 외곽이 4~6px 계단(저해상도 확대 흔적) — 이 포즈만 더 매끈하게
    "jihyun_office_pose01": {"auto_bridge": [[638, 230, 678, 295]], "floats": [[650, 252, 660, 264]], "hole_exclude": [[530, 1115, 545, 1135]]},
    "jihyun_office_pose02": {"auto_bridge": [[638, 230, 678, 295]]},
    "jihyun_office_pose03": {"auto_bridge": [[638, 230, 678, 295]]},
    "jihyun_winter_pose01": {"auto_bridge": [[638, 230, 678, 295], [422, 165, 452, 235]]},
    "ria_casual_pose01": {"auto_bridge": [[650, 275, 690, 305]], "outline": [["smooth", [215, 304, 305, 412], 1.0, {"line_w": 1.0, "line_rgb": [110, 52, 52]}]]},
    "ria_casual_pose02": {"auto_bridge": [[650, 275, 690, 305]], "hole_exclude": [[525, 1320, 540, 1335]]},
    "ria_office_pose02": {"auto_bridge": [[650, 275, 690, 305]]},
    "ria_winter_pose01": {"auto_bridge": [[650, 275, 690, 305]], "floats": [[465, 105, 474, 113, 0]], "outline": [["smooth", [215, 302, 305, 412], 1.0, {"line_w": 1.0, "line_rgb": [110, 52, 52]}]]},
    "seoyun_casual_pose02": {"hole_exclude": [[455, 1375, 470, 1390]]},
    "seoyun_office_pose02": {"auto_bridge": [[615, 250, 650, 290]]},
    "seoyun_office_pose03": {"close_boxes": [[440, 1175, 465, 1200], [548, 1355, 570, 1390]],
                             "outline": [["refit", [520, 1190, 590, 1352], "right", 3], ["smooth", [540, 1345, 580, 1402], 3.0], ["smooth", [505, 1140, 545, 1235], 3.0]]},
    "seoyun_special_pose01": {"auto_bridge": [[618, 238, 648, 272], [660, 350, 692, 382]], "floats": [[630, 252, 640, 264], [673, 363, 683, 373], [707, 400, 715, 408]]},
    "yujin_winter_pose01": {"auto_bridge": [[605, 185, 640, 260]], "floats": [[618, 228, 630, 254]], "outline": [["smooth", [490, 1075, 555, 1245], 4.0]]},
    "yujin_office_pose02": {"outline": [["smooth", [490, 1075, 555, 1245], 4.0]]},
    "yujin_office_pose03": {"outline": [["smooth", [490, 1075, 555, 1245], 4.0]]},
}
for _k, _v in REPAIR.items():
    CFG.setdefault(_k, {}).update(_v)



def run(who, pose, only=None):
    import fixlib
    fixlib.HULL_UNION = True  # 앞머리 사이 이마 조각(눈썹 자리)까지 포함 — 지현 눈썹 두 줄 문제(사용자 지적)로 전체 적용
    g = f"{who}_{pose}"; cfg = CFG.get(g, {})
    files = sorted(glob.glob(f"{SRC}/{who}/{g}_*.png"))
    exprs = [os.path.basename(f)[len(g) + 1:-4] for f in files]
    base = "neutral" if "neutral" in exprs else exprs[0]
    box = cfg.get("box") or DIAG[f"{g}_{base}.png"]["face_box"]
    box = [box[0] - 12, box[1] - 12, box[2] + 12, box[3] + 12]
    N0 = load(f"{SRC}/{who}/{g}_{base}.png")
    N = N0
    if cfg.get("body_sharpen"):
        ys, xs = np.where(N[..., 3] > 0)
        N = sharpen_rgba_region(N, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    import fix_body
    fb = getattr(fix_body, g, None)
    if fb: N = fb(N)
    body = remove_specks(smooth_alpha(N, sigma=cfg.get("alpha_sigma", 2.0), band=cfg.get("alpha_band", 3)), maxarea=40)  # 정리 후 본체와 떨어진 40px 이하 점 제거(지현·유진·리아는 해당 없음: 조각 0)
    body = repair_body(body, cfg)  # 끊긴 가닥·떨어진 조각·외곽 파임·작은 구멍(2026-12-13 전수 검수)
    body, _ = solidify_interior(body)  # 몸 안쪽 반투명(누끼 흔적, 배경 비침) → 불투명(2026-12-13 5차 검수)
    for o in cfg.get("outline", []):  # 다리 윤곽 턱·들쭉날쭉 → 매끈한 곡선+일정한 검은 선(2026-12-13 "완벽해질 때까지" 전수 검수)
        body = smooth_outline(body, o[1], sigma=o[2], **(o[3] if len(o) > 3 else {})) if o[0] == "smooth" else refit_edge(body, o[1], o[2], deg=o[3])
    body, _, _ = decontam_edge(body, exclude=cfg.get("decontam_exclude", []))  # 외곽 배경색 섞임(회색 테) 제거 — 머리 끊겨 보이는 원인(2026-12-13 사용자 지적)
    if who == "jihyun": body, _ = soften_dark_rim(body)  # 머리 외곽 검은 테(울퉁불퉁·계단)를 짙은 크림슨으로 — 캐주얼2·업무2(2026-12-13)
    from crisp_esr import crisp_pose
    body = crisp_pose(body, who, box)  # 화질 B안(2026-12-13 사용자 승인): ESRGAN 왕복+후광 없는 선명화, 재묘사 없음
    os.makedirs(WORK, exist_ok=True); save(body, f"{WORK}/{g}_BODY.png")
    log = {}
    for e in exprs:
        if only and e not in only: continue
        if e == base:
            out = body
        else:
            E = load(f"{SRC}/{who}/{g}_{e}.png")
            ratio = DIAG[f"{g}_{e}.png"].get("sharp_face_ratio") or 1
            Es = sharpen_rgba_region(E, box) if (ratio < cfg.get("face_sharpen_below", 0.9) or cfg.get("body_sharpen")) else E
            fe = getattr(fix_body, f"{g}_{e}", None)
            if fe: Es = fe(Es)
            Es = crisp_pose(Es, who, box, region=box)  # 얼굴 영역만 같은 처리(몸과 같은 결과가 되도록)
            m = feature_mask(body, Es, box)
            fm = getattr(fix_body, f"{g}_{e}_mask", None)
            if fm: m = fm(m)
            pr = getattr(fix_body, f"{g}_protect", None)
            hin = cv2.erode(skin_hull(body, box, grow=8).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0  # 검사 범위(눈썹 자리 포함)
            if pr: hin &= pr(body) < 0.01
            # 실루엣 외곽 띠(투명에서 3px 안쪽까지·반투명): 외곽은 공통 몸에서 이미 정리됨 → 표정 원본의 거친 외곽을 되가져오지 않게 항상 공통 몸 사용
            sil = cv2.distanceTransform((body[..., 3] > 250).astype(np.uint8), cv2.DIST_L2, 3) <= 3
            hin &= ~sil
            sd = soft_diff(body, Es, box)
            for it in range(8):
                out, f = compose_face(body, Es, m, extra=sd)
                if pr:  # 얼굴 위에 놓인 손 등: 공통 몸 픽셀 유지
                    p = pr(body)[..., None]
                    out = (out.astype(np.float32) * (1 - p) + body.astype(np.float32) * p).round().astype(np.uint8)
                out[sil] = body[sil]
                out[..., 3] = body[..., 3]
                # 자동 검사: 범위 안에서 결과가 표정 원본(수정본)과 다른 픽셀 → 0이어야 함. 남으면 마스크에 더해 다시 합성
                dd = np.abs(cv2.GaussianBlur(out[..., :3].astype(np.float32), (0, 0), 1) - cv2.GaussianBlur(Es[..., :3].astype(np.float32), (0, 0), 1)).max(-1)
                rm = (dd > 20) & hin
                resid = int(rm.sum())
                if resid == 0: break
                m = m | (cv2.dilate(rm.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=3) > 0)
            log[e] = {"resid": resid, "resid_xy": [[int(x), int(y)] for y, x in np.argwhere(rm)[:6]], "sharpened": bool(ratio < cfg.get("face_sharpen_below", 0.9) or cfg.get("body_sharpen")), "mask_px": int(m.sum())}
        post = getattr(fix_body, f"{g}_{e}_post", None)
        if post: out = post(out)
        save(out, f"{OUT}/{who}/{g}_{e}.png")
    print(g, "box", box, json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
