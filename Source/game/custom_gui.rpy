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

    # ── 목업 스타일 공용 면(코드로 그림) ─────────────────────
    # 따뜻한 아이보리 판 + 웜그레이 가는 선 + 겹친 반투명 사각형으로 만든 부드러운 그림자.
    # 그림자는 판 밖으로 번지므로, 판 크기만큼 자리를 잡고 그림만 바깥으로 넓혀 그린다(GxSoftPad).
    GX_IVORY = "#FBF7F2"
    GX_WARM_LINE = "#DCD2C9"
    GX_ROSE = "#E46A7B"
    GX_SOFT_PAD = (20, 14, 20, 28)

    def _gx_soft_rect(x, y, w, h, r, fill, opacity=1.0, stroke=None, sw=1.5, shadow=True, highlight=True):
        # 반지름이 짧은 변의 절반을 넘으면 SVG가 타원으로 그리므로 알약 모양에서 멈춘다.
        r = min(r, w / 2.0, h / 2.0)
        out = ""
        if shadow:
            for spread, dy, op in ((18, 12, 0.022), (13, 10, 0.03), (9, 7, 0.04), (5, 5, 0.05), (2.5, 3, 0.06)):
                out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="#3A2B2E" fill-opacity="%.3f"/>' % (
                    x - spread, y - spread + dy, w + 2 * spread, h + 2 * spread, r + spread, op)
        out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s" fill-opacity="%.3f"/>' % (x, y, w, h, r, fill, opacity)
        if highlight:
            out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="none" stroke="#FFFFFF" stroke-opacity="0.75" stroke-width="1.5"/>' % (
                x + sw + 0.75, y + sw + 0.75, w - 2 * sw - 1.5, h - 2 * sw - 1.5, max(0, r - sw - 0.75))
        if stroke:
            out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="none" stroke="%s" stroke-width="%.1f"/>' % (
                x + sw / 2.0, y + sw / 2.0, w - sw, h - sw, max(0, r - sw / 2.0), stroke, sw)
        return out

    def silk_b_gxsoft(lw, lh, pad, r, fill, opacity, stroke, sw, shadow, heart):
        l, t, rr, b = pad
        def body(W, H):
            out = _gx_soft_rect(l, t, W - l - rr, H - t - b, r, fill, opacity, stroke, sw, shadow, highlight=(fill == GX_IVORY or fill == "#FFFFFF"))
            if heart:
                # 친밀 선택지: 왼쪽 끝 흰 하트(지름 26px).
                cy = t + (H - t - b) / 2.0
                out += '<path transform="translate(%.1f %.1f) scale(0.82)" fill="#FFFFFF" d="%s"/>' % (l + 28, cy - 12, SILK_HEART)
            return out
        return _gx_real(lw, lh, body)

    class GxSoftPad(renpy.Displayable):
        """자리는 받은 크기 그대로, 그림은 pad만큼 바깥으로 넓혀 그린다(그림자 자리)."""
        def __init__(self, child, pad, **kwargs):
            super(GxSoftPad, self).__init__(**kwargs)
            self.child = child
            self.pad = pad

        def render(self, width, height, st, at):
            l, t, r, b = self.pad
            cr = renpy.render(self.child, width + l + r, height + t + b, st, at)
            rv = renpy.Render(width, height)
            rv.blit(cr, (-l, -t))
            return rv

        def visit(self):
            return [self.child]

    _gx_soft_cache = {}
    def gx_soft(fill=GX_IVORY, opacity=1.0, stroke=GX_WARM_LINE, sw=1.5, r=22, shadow=True, heart=False, pad=GX_SOFT_PAD):
        """목업 스타일 면. 그림자가 있으면 pad만큼 밖으로 번진다."""
        if not shadow:
            pad = (0, 0, 0, 0)
        key = (fill, opacity, stroke, sw, r, shadow, heart, pad)
        if key not in _gx_soft_cache:
            _gx_soft_cache[key] = GxSoftPad(silk("gxsoft", pad, r, fill, opacity, stroke, sw, shadow, heart), pad)
        return _gx_soft_cache[key]

    # 저장·불러오기·기록 화면(목업 04·05)의 카드·알약·탭 면.
    GX_SLOT_SIZE = (520, 214)
    gx_slot_card = gx_soft("#FFFFFF", 0.97, "#E3DAD2", 1.5, r=18, pad=(10, 6, 10, 16))
    gx_slot_card_hover = gx_soft("#FFF1F3", 0.98, GX_ROSE, 2.5, r=18, pad=(10, 6, 10, 16))
    gx_gallery_locked = gx_soft("#F4EFEA", 0.96, "#E3DAD2", 1.5, r=18, pad=(10, 6, 10, 16))

    def silk_b_gxdashed(lw, lh, stroke, fill):
        def body(W, H):
            return '<rect x="1.5" y="1.5" width="%.1f" height="%.1f" rx="18" fill="%s" fill-opacity="0.55" stroke="%s" stroke-width="2" stroke-dasharray="7 6"/>' % (W - 3, H - 3, fill, stroke)
        return _gx_real(lw, lh, body)

    gx_slot_empty = silk("gxdashed", "#CFC4BB", "#FBF7F2")
    gx_slot_empty_hover = silk("gxdashed", GX_ROSE, "#FFF1F3")
    gx_menu_panel = gx_soft(GX_IVORY, 0.95, "#E3DAD2", 1.5, r=30, pad=(28, 18, 28, 40))
    gx_pill = gx_soft("#FFFFFF", 0.95, "#DCD2C9", 1.5, r=40, shadow=False)
    gx_pill_hover = gx_soft("#FFF1F3", 1.0, GX_ROSE, 2.0, r=40, shadow=False)
    gx_pill_on = gx_soft("#9C2449", 1.0, None, 1.5, r=40, shadow=False)
    gx_menutab_on = gx_soft("#FCE4E8", 1.0, GX_ROSE, 1.5, r=40, shadow=False)
    gx_filter_on = gx_soft("#A63858", 1.0, None, 1.5, r=40, shadow=False)
    gx_tabbar = gx_soft("#F2ECE6", 0.92, "#E3DAD2", 1.5, r=40, shadow=False)

    # ── 대화창 ───────────────────────────────────────────────
    # 목업(02_dialogue_choices): 반투명 아이보리 판 + 웜그레이 가는 선 + 부드러운 그림자, 모서리 반지름 24px.
    # 이름표(짙은 차콜 + 히로인 색 막대)와 조작 줄(아이콘 + 작은 영문 이름)은 화면에서 코드로 얹는다.
    # A 묶음(v2) gui_dialogue_box.png는 지우지 않고 남겨 둔다(되돌릴 때 GX_DLG_LEGACY를 True로).
    GX_DLG_LEGACY = False
    GX_DLG_BORDERS = (24, 24, 24, 24)
    if GX_DLG_LEGACY:
        gx_dialogue_frame = Frame(GX_V2_DIR + "gui_dialogue_box.png", *GX_DLG_BORDERS)
    else:
        gx_dialogue_frame = gx_soft(GX_IVORY, 0.96, GX_WARM_LINE, 1.5, r=24)
    # 이름표가 없는 지문도 같은 판을 쓴다.
    gx_dialogue_frame_plain = gx_dialogue_frame
    # 이름표 판: 차콜, 모서리 14px(예전 판. 지금 대화창은 gx_name_plate_for를 쓴다).
    gx_name_plate = gx_soft("#2B2F38", 0.97, None, 1.5, r=14, pad=(10, 6, 10, 16))

    def gx_name_plate_for(who):
        """히로인은 머리색 판, 도현·그 밖의 인물은 흰 판 + 먹색 테두리."""
        if silk_is_heroine_speaker(who):
            return gx_soft(silk_name_tag_color(who), 0.98, None, 1.5, r=12, pad=(10, 6, 10, 16))
        return gx_soft("#FFFFFF", 0.98, SILK_TAG_INK, 2.5, r=12, pad=(10, 6, 10, 16))
    gx_dialogue_night = gx_soft("#202635", 0.97, "#495064", 1.5, r=24)

    # 대화창 아래 한 줄. (표시 이름, 버튼 폭, 선 아이콘)
    GX_READ_TOOLS = (
        ("되돌리기", 136, "rollback"), ("기록", 98, "log"),
        ("자동", 98, "auto"), ("스킵", 98, "skip"), ("숨기기", 118, "hide"),
    )
    GX_FILE_TOOLS = (
        ("저장", 98, "save"), ("불러오기", 136, "load"), ("설정", 98, "prefs"),
    )
    GX_EXTRA_TOOLS = (
        ("퀵저장", 118, "qsave"), ("퀵로드", 118, "qload"), ("기록함", 118, "album"),
        ("게임 메뉴", 136, "history"), ("타이틀", 118, "menu"),
    )
    GX_DLG_CONTROLS = GX_READ_TOOLS + GX_FILE_TOOLS + GX_EXTRA_TOOLS + (("더보기", 118, "burger"),)

    # ── 선택지 ───────────────────────────────────────────────
    # 아이보리 바탕, 포커스는 남색 면과 번호 밑줄.
    # 친밀한 장면으로 이어지는 줄은 장미색 면(목업처럼 하트 없이).
    GX_CHOICE_CAP = 45
    GX_CHOICE_PAD = (8, 6, 8, 12)

    def _gx_choice(name, left=GX_CHOICE_CAP):
        return Frame(GX_V2_DIR + name + ".png", left, 0, GX_CHOICE_CAP, 0)

    gx_choice_idle = gx_soft(GX_IVORY, 0.96, "#D9CFC7", 1.5, r=20, pad=GX_CHOICE_PAD)
    gx_choice_hover = gx_soft("#283246", 0.99, "#F5B7A3", 2.5, r=20, pad=GX_CHOICE_PAD)
    gx_choice_intimate = gx_soft("#A53858", 0.99, None, 1.5, r=20, pad=GX_CHOICE_PAD)
    gx_choice_intimate_hover = gx_soft("#772745", 1.0, "#FFFFFF", 2.5, r=20, pad=GX_CHOICE_PAD)

    def gx_choice_hover_for(color):
        """고른 칸을 장면 상대의 머리색으로 채운다."""
        return gx_soft(color, 0.99, None, 1.5, r=20, pad=GX_CHOICE_PAD)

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

    # SilkSVG는 1080p 출력에서 54px 아이콘을 36단위로 그린다.
    def silk_b_chat_bubble(w, h, unread):
        ink = "#963B54" if unread else "#535B68"
        shape = (
            '<g transform="translate(%s %s) scale(0.8125)" stroke="%s" fill="none" stroke-width="1.85" stroke-linejoin="round">'
            '<path d="M9 4.5h14a6 6 0 0 1 6 6V18a6 6 0 0 1-6 6H13l-6.3 4v-4.5A5.9 5.9 0 0 1 3 18v-7.5a6 6 0 0 1 6-6Z"/>'
            '<g fill="%s" stroke="none"><circle cx="10.7" cy="14.5" r="1.45"/><circle cx="16" cy="14.5" r="1.45"/><circle cx="21.3" cy="14.5" r="1.45"/></g></g>'
        ) % (w / 2.0 - 13, h / 2.0 - 13, ink, ink)
        if unread:
            shape += '<circle cx="28" cy="8" r="5" fill="#CC4762" stroke="#FCF9F4" stroke-width="2"/>'
        return shape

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
    # A 묶음(v2) gui_affinity_toast(183×64): 흰 알약 + 왼쪽 하트(x 12~22). 하트 쪽 34px과 오른쪽 끝 32px을 둔다.
    GX_TOAST_SIZE = (476, 64)
    gx_toast = Frame(GX_V2_DIR + "gui_affinity_toast.png", 34, 0, 32, 0)

    # ── 시스템 화면·특수 화면: C 묶음(v2) ─────────────────────
    # 사용자가 받아 온 C 묶음 17장(gui/custom/v2/gui_*.png, 이미 누끼·크기 맞춤된 투명 PNG).
    # 출처·해시·검수: Docs/gui-assets-v2-provenance.md. 그림에 없는 안쪽 칸(사진 칸·바코드·막대 홈 등)만 SVG로 얹는다.
    GX_INK = "#2B2F38"      # 짙은 차콜
    GX_LINE = "#3B3F48"     # 외곽선
    GX_MUTE = "#C9CCD4"     # 연한 회색 선
    GX_FACE = "#F6F7F9"     # 흰 면
    GX_ACCENT = "#E46A7B"   # 분홍 포인트

    def _gx_c(name):
        return GX_V2_DIR + name + ".png"

    def _gx_real(lw, lh, body):
        """실제 픽셀 크기로 그린 SVG 조각을 720p 단위 viewBox에 맞춘다."""
        return '<g transform="scale(%.6f)">%s</g>' % (1.0 / LAYOUT_SCALE, body(lw * LAYOUT_SCALE, lh * LAYOUT_SCALE))

    def _gx_layers(size, *children):
        return Fixed(*children, xysize=size)

    # 저장 칸 카드(450×286): gui_save_card(640×400, 회색 겉판 + 흰 속판)를 줄이고 화면 칸·꺾쇠·구분선을 얹는다.
    def silk_b_gxsaveparts(w, h):
        def body(W, H):
            out = '<rect x="40" y="71" width="179" height="106" rx="8" fill="#2E323B" stroke="#3B3F48" stroke-width="1.5"/>'
            out += '<path d="M46 92 V79 A2 2 0 0 1 48 77 H61 M213 156 V169 A2 2 0 0 1 211 171 H198" fill="none" stroke="%s" stroke-width="2.2" stroke-linecap="round"/>' % GX_ACCENT
            out += '<rect x="39" y="205" width="%.1f" height="1.5" fill="#DADDE3"/>' % (W - 79)
            return out
        return _gx_real(w, h, body)

    gx_save_card = _gx_layers((450, 286), Transform(_gx_c("gui_save_card"), xysize=(450, 286)), silk("gxsaveparts", size=(450, 286)))
    gx_save_card_hover = Transform(gx_save_card, matrixcolor=TintMatrix("#FFE4EC"))

    # 확인 팝업: gui_confirm_modal(810×300, 윗변 분홍 띠) 9조각 + 버튼(예: 차콜 판, 아니요: 흰 판 외곽선, 320×80).
    gx_modal_frame = Frame(_gx_c("gui_confirm_modal"), 30, 30, 30, 30)
    gx_modal_yes = Frame(_gx_c("gui_modal_yes"), 26, 22, 26, 22)
    gx_modal_no = Frame(_gx_c("gui_modal_no"), 26, 22, 26, 22)
    gx_modal_yes_hover = Transform(gx_modal_yes, matrixcolor=BrightnessMatrix(0.12))
    gx_modal_no_hover = Transform(gx_modal_no, matrixcolor=TintMatrix("#FFE4EC"))

    # 설정: 슬라이더 홈(600×60 → 0.4배, 높이 24)·손잡이(128 → 46px)와 토글(170×100 → 90×53).
    # 채운 쪽은 홈을 분홍으로 물들인다. 스피커 아이콘은 원본 pref_slider.png 그대로.
    gx_slider_track = Frame(Transform(_gx_c("gui_slider_track"), zoom=0.4), 12, 0, 12, 0)
    gx_slider_fill = Transform(gx_slider_track, matrixcolor=TintMatrix("#FF7A8C"))
    gx_slider_thumb = Transform(_gx_c("gui_slider_knob"), zoom=0.36)
    gx_slider_low = gx_crop("pref_slider", (2, 3, 26, 27))
    gx_slider_high = gx_crop("pref_slider", (437, 3, 33, 27))
    GX_TOGGLE_ZOOM = 0.53
    gx_toggle_off = _gx_c("gui_toggle_off")
    gx_toggle_on = _gx_c("gui_toggle_on")

    # 공용 대형 메뉴판(gui_panel 900×500) + 탭 알약(240×80 → 0.85배) + 닫기(128 → 37px) + 목록 줄(640×160).
    gx_panel_frame = Frame(_gx_c("gui_panel"), 32, 32, 32, 32)
    gx_tab_on = Frame(Transform(_gx_c("gui_tab_on"), zoom=0.85), 34, 0, 34, 0)
    gx_tab_off = Frame(Transform(_gx_c("gui_tab_off"), zoom=0.85), 34, 0, 34, 0)
    gx_tab_hover = Transform(gx_tab_off, matrixcolor=TintMatrix("#FFE4EC"))
    gx_panel_close = Transform(_gx_c("gui_close"), xysize=(37, 37))
    gx_row_frame = Frame(_gx_c("gui_row"), 32, 32, 32, 32)
    gx_row_frame_hover = Transform(gx_row_frame, matrixcolor=TintMatrix("#FFE4EC"))

    # 휴대폰 틀 gui_phone_frame(520×960): 몸체 x 51~469, 옆 버튼 46~474, 베젤 17px, 화면 68~452 × 84~876.
    # 베젤이 22px(office_phone.rpy의 안쪽 여백)이 되게 키우고, 모서리를 지키며 가운데만 늘려 623×1043에 맞춘다.
    # 옆 버튼이 몸체 밖으로 6px씩 나와서 틀을 636 폭으로 그리고 왼쪽으로 6px 옮긴다.
    GX_PHONE_ZOOM = 22.0 / 17.0
    gx_phone_frame = _gx_layers((623, 1043), Fixed(
        Frame(Transform(Crop((46, 67, 428, 826), _gx_c("gui_phone_frame")), zoom=GX_PHONE_ZOOM), 110, 110, 110, 110),
        xysize=(636, 1043), xpos=-6))

    # PC 메신저 창 gui_pc_window(960×640): 제목 줄 높이 44px(윗 테두리 포함), 왼쪽 점 세 개(x 17~52).
    # 제목 줄이 59px(pc_messenger.rpy의 제목 줄 자리 y 18~77)이 되게 키우고, 둘레에 투명 여백(왼·오른 26, 위 18, 아래 24)을
    # 붙인 뒤 9조각으로 쓴다. 창 크기(1592×922, 1232×814 등)가 달라도 여백·제목 줄·점 위치가 그대로다.
    GX_PC_ZOOM = 59.0 / 44.0
    _gx_pc_w, _gx_pc_h = int(round(948 * GX_PC_ZOOM)), int(round(628 * GX_PC_ZOOM))
    _gx_pc_padded = Fixed(
        Transform(Crop((6, 6, 948, 628), _gx_c("gui_pc_window")), xysize=(_gx_pc_w, _gx_pc_h), xpos=26, ypos=18),
        xysize=(_gx_pc_w + 52, _gx_pc_h + 42))
    gx_pc_window = Frame(_gx_pc_padded, 26 + 80, 18 + 62, 26 + 30, 24 + 30)

    # 결과 카드(412×558): gui_result_card(500×675, 장식선·분홍 접힌 모서리)를 줄이고
    # 사진 틀(꺾쇠)·점수 막대 홈·버튼 두 칸을 얹는다. 글자·하트·채움은 minigames.rpy가 얹는다.
    def silk_b_gxresultparts(w, h):
        def body(W, H):
            out = '<rect x="111" y="95" width="190" height="190" rx="18" fill="#EEF0F3"/>'
            k = 30
            for cx, cy, sx, sy in ((99, 83, 1, 1), (313, 83, -1, 1), (99, 297, 1, -1), (313, 297, -1, -1)):
                out += '<path d="M%d %d L%d %d L%d %d" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>' % (
                    cx, cy + sy * k, cx, cy, cx + sx * k, cy, GX_LINE)
            out += '<rect x="60" y="383" width="296" height="22" rx="11" fill="#E9EBEF" stroke="#D3D6DC" stroke-width="1.5"/>'
            out += '<rect x="60" y="450" width="134" height="50" rx="10" fill="#FFFFFF" stroke="%s" stroke-width="2"/>' % GX_LINE
            out += '<rect x="216" y="450" width="136" height="50" rx="10" fill="#FFFFFF" stroke="%s" stroke-width="2.5"/>' % GX_LINE
            return out
        return _gx_real(w, h, body)

    gx_result_card = _gx_layers((412, 558), Transform(_gx_c("gui_result_card"), xysize=(412, 558)), silk("gxresultparts", size=(412, 558)))

    def silk_b_gxbarfill(w, h):
        return '<rect x="0" y="0" width="%.1f" height="%.1f" rx="%.1f" fill="#4A4F59"/>' % (w, h, h / 2.0)

    def silk_b_gxthumb(w, h):
        r = min(w, h) / 2.0
        return ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#FFFFFF" stroke="%s" stroke-width="1.6"/>'
                '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (w / 2.0, h / 2.0, r - 1, GX_LINE, w / 2.0, h / 2.0, r * 0.45, GX_ACCENT))

    # 사원증: gui_id_card(480×900; 줄 0~235, 고리 ~335, 카드 x 48~432 · y 296~876, 짙은 윗면 ~518, 아래 띠 830~).
    # 1.5배로 키우면 카드가 화면 (668~1244, 158~1028)에 와서 player_name.rpy의 글자 자리(옛 156×327 좌표 ×4.2)와 맞는다.
    # 그림에 없는 사진 칸·바코드·왼쪽 아래 분홍 띠는 옛 좌표(156×327) 그대로 SVG로 얹는다.
    GX_ID_CARD_SIZE = (655, 1373)

    def silk_b_gxidparts(w, h):
        f = w / 156.0
        o = '<g transform="scale(%.6f)">' % f
        o += '<rect x="9" y="298" width="72" height="3" fill="%s"/>' % GX_ACCENT
        o += '<rect x="25" y="161" width="47" height="57" rx="3.5" fill="#EEF0F3" stroke="%s" stroke-width="0.9"/>' % GX_LINE
        o += '<circle cx="48.5" cy="182" r="8" fill="none" stroke="%s" stroke-width="1.1"/>' % GX_LINE
        o += '<path d="M33 211 C33 198, 64 198, 64 211" fill="none" stroke="%s" stroke-width="1.1"/>' % GX_LINE
        x = 24.0
        for i, bw in enumerate(MC_BARCODE):
            if i % 2 == 0:
                o += '<rect x="%.2f" y="272" width="%.2f" height="18" fill="%s"/>' % (x, bw * 0.62, GX_INK)
            x += bw * 0.62 + 0.35
        return o + '</g>'

    gx_id_card = _gx_layers(GX_ID_CARD_SIZE,
        Transform(_gx_c("gui_id_card"), zoom=1.5, xpos=-34, ypos=18),
        silk("gxidparts", size=GX_ID_CARD_SIZE))

    # 히로인 시그니처 색 = 머리색(silk_ui.rpy의 SILK_TAG_STRIPE). 연락처 HUD 막대 등에 쓴다.
    # 리아 꿀빛 금발, 지현 와인 레드, 유진 애쉬 그레이, 서윤 푸른 흑발. 그 밖의 화자는 원본 막대의 분홍.
    GX_SPEAKER_BAR_DEFAULT = "#D688A5"

    def gx_speaker_bar(who):
        return SILK_TAG_STRIPE.get(silk_speaker_key(who), GX_SPEAKER_BAR_DEFAULT)

    def gx_name_size(who):
        n = len(who or "")
        return 32 if n <= 4 else (27 if n <= 6 else 23)

    # 대화창 자리(1920×1080): 왼쪽, 위, 너비, 높이.
    GX_DLG_BOX = (144, 772, 1632, 272)

    def gx_read_actions():
        return {
            "rollback": Rollback(), "log": ShowMenu("history"),
            "auto": Preference("auto-forward", "toggle"), "skip": Skip(),
            "hide": HideInterface(), "save": ShowMenu("save"), "load": ShowMenu("load"),
            "qsave": QuickSave(), "qload": QuickLoad(confirm=True),
            "album": ShowMenu("progression_hub"), "prefs": ShowMenu("preferences"),
            "history": ShowMenu(), "menu": MainMenu(confirm=True),
            "burger": ToggleScreenVariable("read_more"),
        }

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

# C 묶음 탭 알약(gui_tab_on·gui_tab_off): 고른 탭은 분홍 테두리.
# 거르개 알약(목업 05): 흰 알약 + 웜그레이 가는 선, 고른 것은 장미색 면 + 흰 글자.
style gx_tab_button is button:
    background gx_pill
    hover_background gx_pill_hover
    selected_background gx_filter_on
    selected_hover_background gx_filter_on
    insensitive_background gx_pill
    padding (30, 12, 30, 15)
    yminimum 63
    keyboard_focus True
style gx_tab_button_text is default:
    font "fonts/Pretendard-Regular.otf"
    size 25
    color "#3B3F48"
    hover_color "#C2416A"
    selected_color "#FFFFFF"
    selected_hover_color "#FFFFFF"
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
