# GUI 에셋 팩(gui/custom, 2026-12) 연결 도구.
# - 원본 PNG는 바꾸지 않는다. 시안에 남은 자리표시 줄·가이드선은 같은 그림의 깨끗한 부분을 잘라 덮는다(복제 패치).
# - 가로로 늘어나는 틀은 Frame 9조각으로 쓴다. 모서리는 원본 비율 그대로, 가운데만 늘어난다.
# - gui/custom/master_sheets/ 는 참고용 원본 시트라 게임에서 쓰지 않는다.
# 좌표는 모두 원본 PNG의 픽셀 기준이다.

init -8 python:
    GX_DIR = "gui/custom/"
    # 누끼 정리본(Source/tools/gui_defringe.py로 만든 같은 크기 사본). 원본은 gui/custom/에 그대로 둔다.
    GX_CLEAN_DIR = "gui/custom/clean/"
    # 다시 그려 받은 고해상도 판(제미나이 생성 → Source/tools/gui_chroma_key.py로 누끼). 있으면 가장 먼저 쓴다.
    # 출처·프롬프트·해시: Docs/gui-assets-v2-provenance.md
    GX_V2_DIR = "gui/custom/v2/"

    def gx(name):
        for d in (GX_V2_DIR, GX_CLEAN_DIR):
            path = d + name + ".png"
            if renpy.loadable(path):
                return path
        return GX_DIR + name + ".png"

    def gx_is_v2(name):
        return gx(name).startswith(GX_V2_DIR)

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
    # A 묶음(v2) gui_dialogue_box: 흰 판 + 짙은 3px 테두리 + 안쪽 가는 회색 선, 모서리 반지름 16px.
    # 판 안이 고른 흰색이라 네 모서리(24px)만 두고 가운데를 늘린다. 이름표(어두운 알약)는 코드가 그린다.
    GX_DLG_BORDERS = (24, 24, 24, 24)
    gx_dialogue_frame = Frame(GX_V2_DIR + "gui_dialogue_box.png", *GX_DLG_BORDERS)
    # 이름표가 없는 지문도 같은 판을 쓴다(새 판은 윗변에 홈이 없다).
    gx_dialogue_frame_plain = gx_dialogue_frame
    # 판 오른쪽 아래 조작 버튼 다섯 개(가운데 x는 판 오른쪽 끝 기준). 아이콘은 SILK_ICONS를 코드로 그린다.
    GX_DLG_CONTROLS = (
        ("자동 진행", -216, "auto"),
        ("빨리 넘기기", -172, "skip"),
        ("지난 대사", -128, "history"),
        ("메뉴", -84, "menu"),
        ("대화창 숨기기", -40, "hide"),
    )
    GX_DLG_CONTROL_DY = -34

    def gx_dialogue_control_icon(kind, color):
        return Fixed(Transform(silk("icon", kind, color, size=(26, 26)), align=(0.5, 0.5)), xysize=(44, 42))

    # ── 선택지 ───────────────────────────────────────────────
    # A 묶음(v2) gui_choice_*: 높이 86px 알약(투명 여백 2px 포함 90px). 양 끝 반원(45px)만 두고 가운데를 늘린다.
    # 친밀 선택지는 하트가 왼쪽 끝(x 26~45)에 있어 왼쪽 조각을 넉넉히 잡는다.
    GX_CHOICE_CAP = 45

    def _gx_choice(name, left=GX_CHOICE_CAP):
        return Frame(GX_V2_DIR + name + ".png", left, 0, GX_CHOICE_CAP, 0)

    gx_choice_idle = _gx_choice("gui_choice_idle")
    gx_choice_hover = _gx_choice("gui_choice_hover")
    gx_choice_intimate = _gx_choice("gui_choice_intimate", 52)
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
        if name in GX_ICON_CROP and not gx_is_v2(name):
            src = Crop(GX_ICON_CROP[name], src)
        return Transform(src, xysize=(size, size), fit="contain")

    # 휴대폰 아이콘 읽음 상태: 새 판(v2)은 읽음 그림이 따로 있다. 없으면 원본에서 빨간 점(107~131, 13~37)을
    # 비워 두고 그 자리를 반대편 테두리를 뒤집어 채운다(덧대기만 하면 투명한 부분으로 점이 비쳐서 구멍부터 낸다).
    if renpy.loadable(GX_V2_DIR + "icon_phone_read.png"):
        gx_phone_icon_read = GX_V2_DIR + "icon_phone_read.png"
    else:
        _gx_phone_src = _gx_src("icon_phone_unread")
        gx_phone_icon_read = Composite((149, 151),
            (0, 0), Crop((0, 0, 149, 13), _gx_phone_src),
            (0, 13), Crop((0, 13, 107, 25), _gx_phone_src),
            (132, 13), Crop((132, 13, 17, 25), _gx_phone_src),
            (0, 38), Crop((0, 38, 149, 113), _gx_phone_src),
            (107, 13), Transform(Crop((17, 13, 25, 25), _gx_phone_src), xzoom=-1))

    # ── 호감도 막대 ──────────────────────────────────────────
    # A 묶음(v2) gui_affinity_bar(170×50): 왼쪽 하트 + 빈 홈. 홈 안쪽은 x 53~165, y 14~35.
    # 하트 뒤(60px)와 오른쪽 끝(24px)을 두고 홈만 늘려 GX_AFF_W 폭으로 쓴다.
    # 채움 gui_affinity_fill(95×26, 투명 여백 2px)은 홈 안쪽 왼쪽 끝부터 값만큼 늘린다.
    GX_AFF_W = 226
    GX_AFF_H = 50
    GX_AFF_FILL_X = 53
    GX_AFF_FILL_Y = 14
    _gx_aff_base = Frame(GX_V2_DIR + "gui_affinity_bar.png", 60, 0, 24, 0)
    _gx_aff_fill = Frame(GX_V2_DIR + "gui_affinity_fill.png", 14, 0, 14, 0)

    def gx_affinity(value):
        value = max(0, min(100, int(value)))
        full = GX_AFF_W - 4 - GX_AFF_FILL_X
        w = int(round(full * value / 100.0))
        layers = [(0, 0), Transform(_gx_aff_base, xysize=(GX_AFF_W, GX_AFF_H))]
        if w > 0:
            layers += [(GX_AFF_FILL_X - 2, GX_AFF_FILL_Y - 2), Transform(_gx_aff_fill, xysize=(w + 4, 26))]
        return Composite((GX_AFF_W, GX_AFF_H), *layers)

    # ── 상단 HUD 막대 ────────────────────────────────────────
    # A 묶음(v2) gui_hud_bar(327×58): 짙은 알약 + 왼쪽 분홍 알약(x 11~88, y 13~46)에 장 번호.
    # 분홍 알약까지(96px)와 오른쪽 끝(30px)을 두고 가운데만 늘린다. 달력·핀 아이콘은 코드가 그린다.
    GX_HUD_H = 58
    GX_HUD_PILL_CENTER = (50, 29)
    gx_hud_bar = Frame(GX_V2_DIR + "gui_hud_bar.png", 96, 0, 30, 0)

    # ── 알림 토스트 ──────────────────────────────────────────
    # A 묶음(v2) gui_affinity_toast(183×64): 흰 알약 + 왼쪽 하트(x 12~22). 하트 쪽 34px과 오른쪽 끝 32px을 둔다.
    GX_TOAST_SIZE = (476, 64)
    gx_toast = Frame(GX_V2_DIR + "gui_affinity_toast.png", 34, 0, 32, 0)

    # ── 시스템 화면 ──────────────────────────────────────────
    # 저장 칸 카드(450×286): save_slot_card.png 디자인(회색 겉판 + 머리 줄 + 흰 속판 + 어두운 화면 칸 + 구분선)을
    # SVG로 그린다. 원본은 겉판의 옅은 그림자가 배경과 함께 잘려 위 가장자리가 들쭉날쭉해서 정리로는 고칠 수 없다.
    def silk_b_gxsavecard(w, h):
        def body(W, H):
            out = '<rect x="10" y="9" width="%.1f" height="%.1f" rx="17" fill="#000000" fill-opacity="0.06"/>' % (W - 20, H - 14)
            out += '<rect x="12" y="6" width="%.1f" height="%.1f" rx="16" fill="#E8EAEE" stroke="#D2D5DB" stroke-width="1.5"/>' % (W - 24, H - 18)
            out += '<rect x="39" y="32" width="90" height="3" rx="1.5" fill="#8A8F99"/>'
            out += '<rect x="24" y="52" width="%.1f" height="%.1f" rx="10" fill="#FAFBFC" stroke="#DADDE3" stroke-width="1.5"/>' % (W - 48, H - 86)
            out += '<rect x="40" y="71" width="179" height="106" rx="8" fill="#2E323B" stroke="#3B3F48" stroke-width="1.5"/>'
            out += '<path d="M46 92 V79 A2 2 0 0 1 48 77 H61 M213 156 V169 A2 2 0 0 1 211 171 H198" fill="none" stroke="%s" stroke-width="2.2" stroke-linecap="round"/>' % GX_ACCENT
            out += '<rect x="39" y="205" width="%.1f" height="1.5" fill="#DADDE3"/>' % (W - 79)
            return out
        return _gx_real(w, h, body)

    # (그림 함수 안의 색 상수·_gx_real은 아래 "SVG로 다시 그린다" 묶음에 있고, 그릴 때 찾는다.)
    gx_save_card = silk("gxsavecard")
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

    # ── 크게 키워 쓰던 4종은 SVG로 다시 그린다 ─────────────────────
    # 원본(사원증 156px, 휴대폰 171px, 결과 카드 206px, PC 창 508px)은 시안 시트에서 잘라 낸 작은 조각이라
    # 2~4배로 키우면 흐리고 톱니가 보인다. 같은 디자인(짙은 차콜 + 흰 면 + 분홍 포인트)을 벡터로 그려
    # 어떤 크기에서도 선명하게 한다. 그림 함수는 SilkSVG 규칙대로 720p 단위(w, h)를 받는다.
    GX_INK = "#2B2F38"      # 짙은 차콜(원본 시안의 어두운 면)
    GX_LINE = "#3B3F48"     # 외곽선
    GX_MUTE = "#C9CCD4"     # 연한 회색 선
    GX_FACE = "#F6F7F9"     # 흰 면
    GX_ACCENT = "#E46A7B"   # 분홍 포인트

    def _gx_real(lw, lh, body):
        """실제 픽셀 크기로 그린 SVG 조각을 720p 단위 viewBox에 맞춘다."""
        return '<g transform="scale(%.6f)">%s</g>' % (1.0 / LAYOUT_SCALE, body(lw * LAYOUT_SCALE, lh * LAYOUT_SCALE))

    def _gx_soft_shadow(x, y, w, h, r, dy=8, steps=4, alpha=0.07):
        # 흐림 필터 대신 조금씩 커지는 반투명 사각형을 겹쳐 부드러운 그림자를 만든다.
        out = ""
        for i in range(steps, 0, -1):
            g = i * 3
            out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="#000000" fill-opacity="%.3f"/>' % (
                x - g, y + dy - g, w + 2 * g, h + 2 * g, r + g, alpha)
        return out

    def silk_b_gxphone(w, h):
        # 휴대폰 베젤: 얇은 차콜 테 + 안쪽 테두리 + 옆 버튼. 화면(흰 면)은 office_phone.rpy가 안쪽에 그린다.
        def body(W, H):
            out = _gx_soft_shadow(6, 4, W - 12, H - 8, 64, dy=10)
            out += '<rect x="0" y="230" width="6" height="64" rx="2" fill="#3A3E47"/>'
            out += '<rect x="0" y="312" width="6" height="64" rx="2" fill="#3A3E47"/>'
            out += '<rect x="%.1f" y="290" width="6" height="104" rx="2" fill="#3A3E47"/>' % (W - 6)
            out += '<rect x="3" y="1" width="%.1f" height="%.1f" rx="66" fill="#23262D" stroke="#5A5F6A" stroke-width="2"/>' % (W - 6, H - 2)
            out += '<rect x="10" y="8" width="%.1f" height="%.1f" rx="59" fill="none" stroke="#3A3E47" stroke-width="2"/>' % (W - 20, H - 16)
            return out
        return _gx_real(w, h, body)

    def silk_b_gxpcwin(w, h):
        # PC 메신저 창: 차콜 제목 줄(점 세 개) + 흰 본문 + 외곽선, 아래로 떨어지는 부드러운 그림자.
        # pc_messenger.rpy의 안쪽 여백(46, 20, 46, 44)에 맞춰 창 가장자리는 좌우 26px, 위 18px, 아래 24px 안쪽.
        def body(W, H):
            x0, y0, x1, y1, r = 26.0, 18.0, W - 26.0, H - 24.0, 16.0
            out = _gx_soft_shadow(x0, y0, x1 - x0, y1 - y0, r, dy=10)
            out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (x0, y0, x1 - x0, y1 - y0, r, GX_FACE)
            out += ('<path d="M%.1f 77 V%.1f A%.1f %.1f 0 0 1 %.1f %.1f H%.1f A%.1f %.1f 0 0 1 %.1f %.1f V77 Z" fill="%s"/>' %
                    (x0, y0 + r, r, r, x0 + r, y0, x1 - r, r, r, x1, y0 + r, GX_INK))
            for i, c in enumerate(("#E46A7B", "#E8B86A", "#8DBF96")):
                out += '<circle cx="%.1f" cy="47.5" r="7" fill="%s"/>' % (x0 + 34 + 26 * i, c)
            out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="none" stroke="%s" stroke-width="2"/>' % (
                x0, y0, x1 - x0, y1 - y0, r, GX_LINE)
            return out
        return _gx_real(w, h, body)

    def silk_b_gxresult(w, h):
        # 결과 카드(412×558 기준): 흰 카드 + 안쪽 가는 테 + 회로 같은 장식선 + 오른쪽 위 분홍 접힌 모서리,
        # 가운데 사진 틀(꺾쇠 네 개), 점수 막대 홈, 아래 버튼 두 칸. 글자·하트·채움은 minigames.rpy가 얹는다.
        def body(W, H):
            out = _gx_soft_shadow(8, 6, W - 16, H - 16, 22, dy=8, alpha=0.06)
            out += '<rect x="8" y="6" width="%.1f" height="%.1f" rx="22" fill="#FFFFFF" stroke="%s" stroke-width="2.5"/>' % (W - 16, H - 16, GX_LINE)
            out += '<rect x="22" y="20" width="%.1f" height="%.1f" rx="14" fill="none" stroke="#DADDE3" stroke-width="1.5"/>' % (W - 44, H - 44)
            # 장식선(원본의 회로 같은 꺾인 선)
            out += '<path d="M22 112 H48 L64 96 V60 L84 40 H150 M%.1f 112 H%.1f L%.1f 96 V70" fill="none" stroke="#E3E5EA" stroke-width="2"/>' % (W - 22, W - 48, W - 64)
            out += '<path d="M22 300 H52 L70 318 V420 M%.1f 300 H%.1f L%.1f 318 V420" fill="none" stroke="#E3E5EA" stroke-width="2"/>' % (W - 22, W - 52, W - 70)
            # 분홍 접힌 모서리
            out += '<path d="M%.1f 6 H%.1f A22 22 0 0 1 %.1f 28 V74 Z" fill="%s"/>' % (W - 82, W - 30, W - 8, GX_ACCENT)
            # 사진 틀 + 꺾쇠
            out += '<rect x="111" y="95" width="190" height="190" rx="18" fill="#EEF0F3"/>'
            k = 30
            for cx, cy, sx, sy in ((99, 83, 1, 1), (313, 83, -1, 1), (99, 297, 1, -1), (313, 297, -1, -1)):
                out += '<path d="M%d %d L%d %d L%d %d" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' % (
                    cx, cy + sy * k, cx, cy, cx + sx * k, cy, GX_LINE)
            # 점수 막대 홈
            out += '<rect x="60" y="383" width="296" height="22" rx="11" fill="#E9EBEF" stroke="#D3D6DC" stroke-width="1.5"/>'
            # 버튼 두 칸(왼쪽: 최고 기록, 오른쪽: 계속)
            out += '<rect x="60" y="450" width="134" height="50" rx="10" fill="#FFFFFF" stroke="%s" stroke-width="2"/>' % GX_LINE
            out += '<rect x="216" y="450" width="136" height="50" rx="10" fill="#FFFFFF" stroke="%s" stroke-width="2.5"/>' % GX_LINE
            return out
        return _gx_real(w, h, body)

    def silk_b_gxbarfill(w, h):
        return '<rect x="0" y="0" width="%.1f" height="%.1f" rx="%.1f" fill="#4A4F59"/>' % (w, h, h / 2.0)

    def silk_b_gxthumb(w, h):
        r = min(w, h) / 2.0
        return ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#FFFFFF" stroke="%s" stroke-width="1.6"/>'
                '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (w / 2.0, h / 2.0, r - 1, GX_LINE, w / 2.0, h / 2.0, r * 0.45, GX_ACCENT))

    def silk_b_gxidcard(w, h):
        # 사원증(원본 156×327 좌표로 그리고 크기에 맞춰 늘린다). 목걸이 줄·금속 고리·카드·짙은 윗면·
        # 사진 칸·분홍 띠·바코드·아래 짙은 띠. 회사명·이름·사번 글자는 player_name.rpy가 얹는다.
        f = w / 156.0
        o = '<g transform="scale(%.6f)">' % f
        # 그림자
        for i in range(3, 0, -1):
            g = i * 1.2
            o += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="#000000" fill-opacity="0.10"/>' % (9 - g, 112 - g, 137 + 2 * g, 208 + 2 * g, 8 + g)
        # 목걸이 줄(화면에는 아래쪽만 보인다) + 금속 조임쇠 + 집게
        o += '<rect x="71" y="0" width="14" height="92" fill="%s"/>' % GX_INK
        o += '<rect x="73" y="0" width="1.2" height="92" fill="#4A4F59"/>'
        o += '<rect x="69" y="86" width="18" height="12" rx="2" fill="#C9CCD4" stroke="#6B7180" stroke-width="0.8"/>'
        o += '<rect x="70" y="91" width="16" height="1" fill="#9EA3AC"/>'
        o += '<rect x="72.5" y="97" width="11" height="24" rx="4" fill="none" stroke="#8A8F99" stroke-width="2.2"/>'
        o += '<rect x="75.5" y="101" width="5" height="10" rx="2" fill="none" stroke="#B4B8C0" stroke-width="1.2"/>'
        # 카드
        o += '<rect x="9" y="110" width="137" height="208" rx="8" fill="%s" stroke="%s" stroke-width="0.9"/>' % (GX_FACE, GX_LINE)
        o += '<path d="M9 189 V118 A8 8 0 0 1 17 110 H138 A8 8 0 0 1 146 118 V189 Z" fill="%s"/>' % GX_INK
        o += '<path d="M9 301 H146 V310 A8 8 0 0 1 138 318 H17 A8 8 0 0 1 9 310 Z" fill="%s"/>' % GX_INK
        # 장식선: 짙은 면 위는 어두운 회색, 흰 면 위는 연한 회색
        o += '<path d="M116 110 V150 L128 162 V189 M132 110 V140" fill="none" stroke="#454A55" stroke-width="0.9"/>'
        o += '<path d="M128 189 V236 L121 243 V301 M140 189 V250" fill="none" stroke="#DCDFE4" stroke-width="0.9"/>'
        # 분홍 띠
        o += '<rect x="98" y="187" width="48" height="3" fill="%s"/>' % GX_ACCENT
        o += '<rect x="9" y="298" width="72" height="3" fill="%s"/>' % GX_ACCENT
        # 고리 끼우는 홈
        o += '<rect x="64" y="117" width="28" height="6" rx="3" fill="#C9CCD4"/>'
        # 사진 칸
        o += '<rect x="25" y="161" width="47" height="57" rx="3.5" fill="#EEF0F3" stroke="%s" stroke-width="0.9"/>' % GX_LINE
        o += '<circle cx="48.5" cy="182" r="8" fill="none" stroke="%s" stroke-width="1.1"/>' % GX_LINE
        o += '<path d="M33 211 C33 198, 64 198, 64 211" fill="none" stroke="%s" stroke-width="1.1"/>' % GX_LINE
        # 바코드
        x = 24.0
        for i, bw in enumerate(MC_BARCODE):
            if i % 2 == 0:
                o += '<rect x="%.2f" y="272" width="%.2f" height="18" fill="%s"/>' % (x, bw * 0.62, GX_INK)
            x += bw * 0.62 + 0.35
        return o + '</g>'

    # 사원증 SVG를 원래 그림(156×327을 4.2배)과 같은 크기·좌표로 쓴다.
    GX_ID_CARD_SIZE = (655, 1373)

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
        xanchor 1.0 xpos 1875 ypos 140 xysize (156, 76)
        add gx("gui_cg_minibar")
        # 아이콘 가운데 x: 36·78·119, y: 38 (A 묶음 v2 gui_cg_minibar 156×76 기준).
        for n, (alt_label, act) in enumerate((("화면 사진 찍기", Screenshot()), ("창 숨기기", HideInterface()), ("기록함", ShowMenu("progression_hub")))):
            button:
                xpos (15, 57, 98)[n] ypos 15 xysize (42, 46) padding (0, 0)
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
        xalign 0.5 ypos 128 xysize GX_TOAST_SIZE
        at (silk_header_in(-20) if silk_motion_on() else silk_still)
        add gx_toast
        text message xpos 42 yalign 0.5 size 22 color "#2B2F38" outlines [] xmaximum 380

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
