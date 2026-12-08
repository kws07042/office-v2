# GUI 에셋 팩(gui/custom, 2026-12) 연결 도구.
# - 원본 PNG는 바꾸지 않는다. 시안에 남은 자리표시 줄·가이드선은 같은 그림의 깨끗한 부분을 잘라 덮는다(복제 패치).
# - 가로로 늘어나는 틀은 Frame 9조각으로 쓴다. 모서리는 원본 비율 그대로, 가운데만 늘어난다.
# - gui/custom/master_sheets/ 는 참고용 원본 시트라 게임에서 쓰지 않는다.
# 좌표는 모두 원본 PNG의 픽셀 기준이다.

init -8 python:
    GX_DIR = "gui/custom/"

    def gx(name):
        return GX_DIR + name + ".png"

    def _gx_src(src):
        if isinstance(src, str) and "/" not in src:
            return gx(src)
        return src

    def gx_crop(src, box):
        return Crop(tuple(box), _gx_src(src))

    def gx_patch(src, size, origin=(0, 0), patches=()):
        """src의 origin부터 size만큼 잘라 쓰고, 그 위에 같은 그림의 깨끗한 조각을 덧댄다.
        patches: (dx, dy, w, h, sx, sy[, 좌우 뒤집기]) — d는 잘라낸 결과 기준, s는 원본 기준.
        sx가 (sx, sy, sw, sh)처럼 네 값 튜플이면 그 영역을 w×h로 늘려 덮는다."""
        base = _gx_src(src)
        layers = [(0, 0), Crop((origin[0], origin[1], size[0], size[1]), base)]
        for p in patches:
            dx, dy, w, h = p[:4]
            if isinstance(p[4], tuple):
                piece = Transform(Crop(p[4], base), xysize=(w, h))
                flip = len(p) > 5 and p[5]
            else:
                piece = Crop((p[4], p[5], w, h), base)
                flip = len(p) > 6 and p[6]
            if flip:
                piece = Transform(piece, xzoom=-1)
            layers += [(dx, dy), piece]
        return Composite(tuple(size), *layers)

    def gx_skin(src, image_size, corners, xband, yband):
        """시안 패널에서 9조각 틀에 필요한 깨끗한 조각만 모은다: 네 모서리 + 가로 띠 + 세로 띠.
        자리표시 줄이 있는 가운데는 버리고 비어 있는 띠만 쓴다."""
        base = _gx_src(src)
        W, H = image_size
        l, t, r, b = corners
        x0, x1 = xband
        y0, y1 = yband
        bw, bh = x1 - x0, y1 - y0
        cols = ((0, 0, l), (l, x0, bw), (l + bw, W - r, r))
        rows = ((0, 0, t), (t, y0, bh), (t + bh, H - b, b))
        layers = []
        for dy, sy, h in rows:
            for dx, sx, w in cols:
                layers += [(dx, dy), Crop((sx, sy, w, h), base)]
        return Composite((l + bw + r, t + bh + b), *layers)

    def gx_frame(disp, borders, zoom=1.0):
        """9조각 틀. borders는 원본 픽셀 기준(왼, 위, 오른, 아래), zoom만큼 키워서 쓴다."""
        l, t, r, b = [int(round(v * zoom)) for v in borders]
        child = Transform(disp, zoom=zoom) if zoom != 1.0 else disp
        return Frame(child, l, t, r, b)

    # ── 대화창 ───────────────────────────────────────────────
    # 원본 895×240: 가이드선(세로 x110·446·782, 가로 y137)과 판 밖 십자 표시를 지운다.
    # 이름표 자리는 원본에서 비어 있는 홈이라, 이름표(어두운 알약)는 코드가 그린다.
    _gx_dlg_clean = gx_patch("dialogue_box", (851, 187), origin=(14, 40), patches=(
        (0, 97, 851, 2, 14, 133),
        (96, 4, 2, 183, 104, 44),
        (432, 4, 2, 183, 440, 44),
        (768, 4, 2, 183, 776, 44),
    ))
    # 이름표가 없는 지문: 윗변 홈을 깨끗한 윗변으로 메운다.
    _gx_dlg_plain = Composite((851, 187), (0, 0), _gx_dlg_clean, (34, 0), Crop((334, 0, 214, 26), _gx_dlg_clean))
    GX_DLG_ZOOM = 1.3
    GX_DLG_BORDERS = (252, 30, 201, 60)
    gx_dialogue_frame = gx_frame(_gx_dlg_clean, GX_DLG_BORDERS, GX_DLG_ZOOM)
    gx_dialogue_frame_plain = gx_frame(_gx_dlg_plain, GX_DLG_BORDERS, GX_DLG_ZOOM)
    # 대화창 오른쪽 아래에 그려진 조작 아이콘 다섯 개(가운데 좌표, 잘라낸 판의 오른쪽·아래 끝 기준).
    GX_DLG_CONTROLS = (
        ("자동 진행", -177, "auto"),
        ("빨리 넘기기", -140, "skip"),
        ("지난 대사", -103, "history"),
        ("메뉴", -67, "menu"),
        ("대화창 숨기기", -30, "hide"),
    )
    GX_DLG_CONTROL_DY = -36

    # ── 선택지 ───────────────────────────────────────────────
    # 위·아래 가운데 재단 표시를 지우고, 알약 몸통 높이에 맞춰 자른다.
    def _gx_choice(name, width, rows, left):
        y0, y1 = rows
        img = gx_patch(name, (width, y1 - y0), origin=(0, y0), patches=((262, 0, 26, y1 - y0, 232, y0),))
        return gx_frame(img, (left, 16, 42, 16), 1.5)

    gx_choice_idle = _gx_choice("choice_idle", 469, (14, 71), 42)
    gx_choice_hover = _gx_choice("choice_hover", 475, (2, 64), 42)
    gx_choice_intimate = _gx_choice("choice_intimate", 468, (0, 61), 64)
    gx_choice_intimate_hover = Transform(gx_choice_intimate, matrixcolor=BrightnessMatrix(0.08))

    # ── 빠른 메뉴 아이콘 ─────────────────────────────────────
    # 작은 아이콘 셋은 원본 아래쪽에 잘린 영문 글자가 붙어 있어 원 모양까지만 쓴다.
    GX_ICON_CROP = {
        "icon_auto": (0, 0, 75, 68),
        "icon_skip": (0, 0, 75, 68),
        "icon_config": (0, 0, 75, 61),
    }

    def gx_icon(name, size):
        src = gx(name)
        if name in GX_ICON_CROP:
            src = Crop(GX_ICON_CROP[name], src)
        return Transform(src, xysize=(size, size), fit="contain")

    # 휴대폰 아이콘: 안 읽은 메시지가 없을 때는 빨간 점(107~131, 13~37)을 비워 두고
    # 그 자리를 반대편 테두리를 뒤집어 채운다. 덧대기만 하면 투명한 부분으로 점이 비쳐서 구멍부터 낸다.
    _gx_phone_src = _gx_src("icon_phone_unread")
    gx_phone_icon_read = Composite((149, 151),
        (0, 0), Crop((0, 0, 149, 13), _gx_phone_src),
        (0, 13), Crop((0, 13, 107, 25), _gx_phone_src),
        (132, 13), Crop((132, 13, 17, 25), _gx_phone_src),
        (0, 38), Crop((0, 38, 149, 113), _gx_phone_src),
        (107, 13), Transform(Crop((17, 13, 25, 25), _gx_phone_src), xzoom=-1))

    # ── 호감도 막대 ──────────────────────────────────────────
    # 원본의 분홍 채움(70% 정도)을 빈 홈으로 덮고, 값만큼 다시 채운다.
    _gx_aff_base = gx_patch("affinity_bar", (242, 67), patches=((58, 23, 112, 16, (172, 23, 26, 16)),))
    _gx_aff_fill = Frame(Crop((58, 23, 112, 16), gx("affinity_bar")), 8, 0, 8, 0)

    def gx_affinity(value):
        value = max(0, min(100, int(value)))
        w = int(round(112 * value / 100.0))
        layers = [(0, 0), _gx_aff_base]
        if w >= 16:
            layers += [(58, 23), Transform(_gx_aff_fill, xysize=(w, 16))]
        elif w > 0:
            layers += [(58, 23), Crop((58, 23, w, 16), gx("affinity_bar"))]
        return Composite((242, 67), *layers)

    # ── 상단 HUD 막대 ────────────────────────────────────────
    # 날짜·장소 글자 길이에 맞춰 두 군데가 늘어나도록 다섯 조각으로 나눈다(하트 막대는 오른쪽 호감도 위젯이 맡는다).
    gx_hud_left = gx_crop("hud_bar_blank", (0, 0, 172, 75))
    gx_hud_stretch = Frame(gx_crop("hud_bar_blank", (180, 0, 8, 75)), 0, 0, 0, 0)
    gx_hud_pin = gx_crop("hud_bar_blank", (300, 0, 52, 75))
    gx_hud_right = gx_crop("hud_bar_blank", (721, 0, 24, 75))

    # ── 알림 토스트 ──────────────────────────────────────────
    gx_toast = gx_patch("affinity_toast", (476, 57), patches=((48, 17, 196, 14, 48, 31),))

    # ── 시스템 화면 ──────────────────────────────────────────
    # 저장 칸 카드: 화면 칸·구분선은 살리고 자리표시 줄·작은 아이콘 줄·쪽 점을 지운다.
    # (아이콘 줄 간격이 21px라 글자를 넣으면 겹쳐서, 정보 줄은 화면에서 넓게 다시 놓는다.)
    gx_save_card = gx_patch("save_slot_card", (506, 321), patches=(
        (262, 80, 206, 54, (420, 140, 40, 60)),
        (262, 140, 150, 68, (420, 140, 40, 60)),
        (122, 206, 48, 16, (60, 210, 40, 14)),
        (44, 238, 428, 44, (60, 214, 40, 14)),
    ))
    gx_save_card_hover = Transform(gx_save_card, matrixcolor=TintMatrix("#FFE4EC"))

    # 확인 팝업: 빈 틀 + 어두운 버튼(예)·외곽선 버튼(아니요).
    gx_modal_skin = gx_skin("confirm_modal", (455, 239), (30, 30, 30, 30), (200, 260), (64, 84))
    gx_modal_frame = gx_frame(gx_modal_skin, (30, 30, 30, 30), 1.5)
    _gx_modal_buttons = gx_patch("confirm_modal", (455, 239), patches=((88, 177, 84, 9, 88, 168), (283, 177, 84, 9, 283, 168)))
    gx_modal_yes = gx_frame(Crop((38, 163, 184, 40), _gx_modal_buttons), (14, 14, 14, 14), 1.25)
    gx_modal_no = gx_frame(Crop((233, 163, 184, 40), _gx_modal_buttons), (14, 14, 14, 14), 1.25)
    gx_modal_yes_hover = Transform(gx_modal_yes, matrixcolor=BrightnessMatrix(0.12))
    gx_modal_no_hover = Transform(gx_modal_no, matrixcolor=TintMatrix("#FFE4EC"))

    # 설정: 슬라이더(트랙·손잡이·스피커 아이콘)와 토글 스위치.
    gx_slider_track = Frame(gx_crop("pref_slider", (44, 12, 180, 8)), 4, 0, 4, 0)
    gx_slider_fill = Transform(gx_slider_track, matrixcolor=TintMatrix("#F2A3B6"))
    gx_slider_thumb = gx_crop("pref_slider", (276, 3, 30, 27))
    gx_slider_low = gx_crop("pref_slider", (2, 3, 26, 27))
    gx_slider_high = gx_crop("pref_slider", (437, 3, 33, 27))
    gx_toggle_off = gx_crop("toggle_switch", (2, 2, 74, 47))
    gx_toggle_on = Transform(gx_toggle_off, xzoom=-1, matrixcolor=TintMatrix("#FFB8C8"))

    # 공용 대형 메뉴판: 빈 틀 + 탭 알약(고른 탭은 진한 테두리) + 목록 줄.
    gx_panel_skin = gx_skin("full_menu_panel", (455, 302), (24, 24, 24, 24), (300, 380), (140, 152))
    gx_panel_frame = gx_frame(gx_panel_skin, (24, 24, 24, 24), 1.6)
    gx_tab_on = gx_frame(gx_crop("full_menu_panel", (28, 25, 75, 24)), (12, 10, 12, 10), 1.5)
    gx_tab_off = gx_frame(gx_crop("full_menu_panel", (110, 25, 75, 24)), (12, 10, 12, 10), 1.5)
    gx_tab_mark = gx_crop("full_menu_panel", (30, 53, 70, 5))
    gx_panel_close = gx_crop("full_menu_panel", (406, 25, 23, 23))
    _gx_row = gx_patch("full_menu_panel", (455, 302), patches=((44, 102, 166, 30, (230, 104, 40, 24)),))
    gx_row_frame = gx_frame(Crop((36, 95, 384, 42), _gx_row), (14, 14, 14, 14), 1.5)
    gx_row_frame_hover = Transform(gx_row_frame, matrixcolor=TintMatrix("#FFE4EC"))
    gx_tab_hover = Transform(gx_tab_off, matrixcolor=TintMatrix("#FFE4EC"))

    # 결과 카드: 사진 틀·두 줄·진행 막대·버튼 두 개. 글줄과 막대 손잡이를 지우고 결과 값으로 다시 그린다.
    gx_result_card = gx_patch("schedule_result_card", (206, 279), patches=(
        (52, 148, 104, 36, (60, 176, 80, 8)),
        (28, 186, 152, 22, (140, 186, 30, 22)),
    ))
    gx_result_fill = Frame(gx_crop("schedule_result_card", (30, 186, 80, 22)), 11, 0, 4, 0)
    gx_result_thumb = gx_crop("schedule_result_card", (112, 185, 28, 25))

    # 휴대폰 테두리(베젤)와 PC 메신저 창 틀.
    gx_phone_skin = gx_skin("phone_frame", (171, 320), (24, 24, 24, 24), (125, 140), (200, 260))
    gx_phone_bezel = gx_frame(gx_phone_skin, (24, 24, 24, 24), 1.4)
    gx_pc_skin = gx_skin("pc_messenger_window", (508, 405), (70, 34, 30, 24), (360, 440), (220, 300))
    gx_pc_window = gx_frame(gx_pc_skin, (70, 34, 30, 24), 2.5)
    GX_PC_RIM = (40, 20, 40, 38)

    # 사원증: 머리 줄·사진 칸·바코드는 살리고 회사명 줄과 이름 줄 두 개를 지운다.
    gx_id_card = gx_patch("employee_id_card", (156, 327), patches=(
        (24, 134, 64, 12, 24, 127),
        (22, 228, 72, 12, 22, 253),
        (22, 240, 72, 12, 22, 253),
    ))

    # 이름표 왼쪽 세로 막대: 말하는 히로인의 시그니처 색(silk_ui.rpy의 SILK_TAG_STRIPE).
    # 지현 버건디, 유진 올리브, 리아 피치, 서윤 슬레이트블루. 그 밖의 화자는 원본 막대의 분홍.
    GX_SPEAKER_BAR_DEFAULT = "#D688A5"

    def gx_speaker_bar(who):
        return SILK_TAG_STRIPE.get(silk_speaker_key(who), GX_SPEAKER_BAR_DEFAULT)

    def gx_name_size(who):
        n = len(who or "")
        return 32 if n <= 4 else (27 if n <= 6 else 23)

    # 대화창 자리(1920×1080): 왼쪽, 위, 너비, 높이.
    GX_DLG_BOX = (160, 770, 1600, 250)

    def gx_dialogue_control(kind):
        return {
            "auto": Preference("auto-forward", "toggle"),
            "skip": Skip(),
            "history": ShowMenu("history"),
            "menu": ShowMenu(),
            "hide": HideInterface(),
        }[kind]

    # 빠른 메뉴: 기존 항목 이름 → 아이콘 파일.
    GX_QUICK_ICON = {
        "rollback": "icon_rollback", "history": "icon_log", "auto": "icon_auto", "skip": "icon_skip",
        "save": "icon_save", "load": "icon_load", "qsave": "icon_qsave", "qload": "icon_qload",
        "album": "icon_album", "prefs": "icon_config", "menu": "icon_main_menu",
    }

# 친밀 장면·이벤트 컷의 작은 막대: 사진 찍기 · 창 숨기기 · 기록함(그림 순서대로).
screen gx_cg_minibar():
    fixed:
        xanchor 1.0 xpos 1875 ypos 140 xysize (203, 66)
        add gx("cg_mode_minibar")
        for n, (alt_label, act) in enumerate((("화면 사진 찍기", Screenshot()), ("창 숨기기", HideInterface()), ("기록함", ShowMenu("progression_hub")))):
            button:
                xpos 18 + n * 56 ypos 8 xysize (56, 50) padding (0, 0)
                background None
                hover_background Transform(silk("flat", "#FFFFFF", 14), alpha=0.22)
                action act
                alt alt_label

# 히로인 호감도 막대(affinity_bar.png): 값만큼 분홍으로 채운다.
screen gx_affinity_bar(value):
    add gx_affinity(value)

# 마음이 크게 움직였을 때 잠깐 뜨는 알림(affinity_toast.png).
screen gx_toast_note(message):
    fixed:
        xalign 0.5 ypos 128 xysize (476, 57)
        at (silk_header_in(-20) if silk_motion_on() else silk_still)
        add gx_toast
        text message xpos 52 yalign 0.5 size 22 color "#2B2F38" outlines [] xmaximum 380

# 공용 대형 메뉴판의 탭 알약(full_menu_panel.png): 고른 탭은 진한 테두리.
style gx_tab_button is button:
    background gx_tab_off
    hover_background gx_tab_hover
    selected_background gx_tab_on
    selected_hover_background gx_tab_on
    insensitive_background gx_tab_off
    padding (30, 12, 30, 15)
    yminimum 63
    keyboard_focus True
style gx_tab_button_text is default:
    font "fonts/GowunDodum-Regular.ttf"
    size 27
    color "#5A606C"
    hover_color "#8E1C3D"
    selected_color "#1E222B"
    selected_hover_color "#1E222B"
    insensitive_color "#A9AEB8"

# 알림 토스트를 띄우는 마음 변화(affinity_v2.rpy의 bond_flash).
init python:
    def gx_bond_message(kind):
        st = renpy.store
        who = getattr(st, "active_route", None) or getattr(st, "cream_focus", None)
        name = {"ria": "리아", "jihyun": "지현", "yujin": "유진", "seoyun": "서윤"}.get(who, "")
        if kind == "drop":
            return (name + "의 마음이 조금 멀어졌어요.") if name else "마음이 조금 멀어졌어요."
        return (name + "와 한 걸음 더 가까워졌어요.") if name else "한 걸음 더 가까워졌어요."
