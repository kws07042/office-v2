# 폰 채팅·푸시 알림 한 벌(Preview/ui-phone-v001.html)의 시스템 화면.
# 타이틀(잠금화면), 저장·불러오기, 설정, 대화 기록(메신저 대화창), 확인창, 저장 알림을 그린다.
# 대화창·선택지·퀵메뉴는 screens.rpy의 2안(이름표 박스)을 그대로 쓴다.
# 표시만 담당하며 관계·분기·저장 내용은 바꾸지 않는다. 저장 파일에는 장면 상대 이름 하나(aw_focus)만 덧붙인다.

init -1 python:
    import time as _pu_time

    PU = {
        "y": "#FEE500", "yd": "#2A2400", "ysub": "#6E6200", "ink": "#1C1D22",
        "mute": "#80838D", "line": "#E7E8ED", "glass": "#FAFAFC", "soft": "#EEEFF3",
        "bubble": "#F1F2F6", "narr": "#6B6E78",
    }
    PU_FONT = "fonts/Pretendard-Regular.otf"
    # 히로인 얼굴: 입상(1024×1536)에서 얼굴 부분 정사각형. 입상마다 몸 중심이 조금씩 다르다.
    PU_FACE_BOX = {
        "ria": (391, 106, 240, 240), "jihyun": (398, 106, 240, 240),
        "seoyun": (393, 106, 240, 240), "yujin": (436, 106, 240, 240),
    }
    PU_HEROINE_KEY = {"강리아": "ria", "리아": "ria", "백지현": "jihyun", "지현": "jihyun",
                      "차유진": "yujin", "유진": "yujin", "한서윤": "seoyun", "서윤": "seoyun"}

    def silk_b_pflat(lw, lh, fill, opacity, r, stroke, sopacity, sw, dash):
        def body(W, H):
            rr = min(r, W / 2.0, H / 2.0)
            out = ""
            if fill:
                out += '<rect x="0" y="0" width="%.1f" height="%.1f" rx="%.1f" fill="%s" fill-opacity="%.3f"/>' % (W, H, rr, fill, opacity)
            if stroke:
                extra = (' stroke-dasharray="%s"' % dash) if dash else ""
                out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="none" stroke="%s" stroke-opacity="%.3f" stroke-width="%.1f"%s/>' % (
                    sw / 2.0, sw / 2.0, W - sw, H - sw, max(0, rr - sw / 2.0), stroke, sopacity, sw, extra)
            return out
        return _gx_real(lw, lh, body)

    def pu_flat(fill, opacity=1.0, r=18, stroke=None, sopacity=1.0, sw=2, dash=None, size=None):
        if size:
            return silk("pflat", fill, opacity, r, stroke, sopacity, sw, dash, size=size)
        return silk("pflat", fill, opacity, r, stroke, sopacity, sw, dash)

    def silk_b_pbubble(lw, lh, fill, mine):
        # 받은 말은 왼쪽 위, 보낸 말은 오른쪽 위 모서리만 작게(6px).
        def body(W, H):
            big, small = 20.0, 6.0
            tl, tr = (big, small) if mine else (small, big)
            br = bl = big
            d = "M%.1f 0 H%.1f Q%.1f 0 %.1f %.1f V%.1f Q%.1f %.1f %.1f %.1f H%.1f Q0 %.1f 0 %.1f V%.1f Q0 0 %.1f 0 Z" % (
                tl, W - tr, W, W, tr, H - br, W, H, W - br, H, bl, H, H - bl, tl, tl)
            return '<path d="%s" fill="%s"/>' % (d, fill)
        return _gx_real(lw, lh, body)

    def silk_b_ptoggle(lw, lh, on):
        def body(W, H):
            r = H / 2.0
            out = '<rect x="0" y="0" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (W, H, r, PU["y"] if on else "#D9DAE0")
            cx = W - r if on else r
            out += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#000000" fill-opacity="0.12"/>' % (cx, r + 2, r - 4)
            out += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#FFFFFF"/>' % (cx, r, r - 4)
            return out
        return _gx_real(lw, lh, body)

    def silk_b_pveil(lw, lh):
        def body(W, H):
            return ('<defs><linearGradient id="v" x1="0" y1="0" x2="1" y2="0">'
                    '<stop offset="0" stop-color="#0E101A" stop-opacity="0.72"/>'
                    '<stop offset="0.4" stop-color="#0E101A" stop-opacity="0.35"/>'
                    '<stop offset="0.62" stop-color="#0E101A" stop-opacity="0"/></linearGradient></defs>'
                    '<rect x="0" y="0" width="%.1f" height="%.1f" fill="url(#v)"/>' % (W, H))
        return _gx_real(lw, lh, body)

    def silk_b_pcheck(lw, lh):
        def body(W, H):
            out = '<rect x="0" y="0" width="%.1f" height="%.1f" rx="13" fill="%s"/>' % (W, H, PU["y"])
            out += '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f" fill="none" stroke="%s" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>' % (
                W * 0.28, H * 0.52, W * 0.44, H * 0.68, W * 0.74, H * 0.34, PU["yd"])
            return out
        return _gx_real(lw, lh, body)

    def pu_glass(r=34, opacity=0.92, stroke=None, sw=1.5, shadow=True):
        return gx_soft(PU["glass"], opacity, stroke, sw, r=r, shadow=shadow, pad=(20, 14, 20, 28))

    def pu_face(person, size, radius):
        """히로인 얼굴 사각 사진(둥근 모서리). 히로인이 아니면 None."""
        key = PU_HEROINE_KEY.get(person, person)
        box = PU_FACE_BOX.get(key)
        if not box:
            return None
        src = "images/characters/%s/%s_office_pose01_smile.png" % (key, key)
        if not renpy.loadable(src):
            return None
        pic = Transform(Crop(box, src), xysize=(size, size))
        return AlphaMask(pic, pu_flat("#FFFFFF", 1.0, radius, size=(size, size)))

    def pu_guess_focus(save_line):
        """aw_focus가 없는 예전 저장: 저장 이름 앞쪽의 히로인 이름으로 장면 상대를 짐작한다."""
        line = save_line or ""
        for name, key in PU_HEROINE_KEY.items():
            if line.startswith(name):
                return key
        return None

    def pu_person_name(key):
        return {"ria": "강리아", "jihyun": "백지현", "yujin": "차유진", "seoyun": "한서윤"}.get(key, "")

    def pu_person_color(key):
        name = pu_person_name(key)
        return SILK_TAG_STRIPE.get(name, PU["mute"]) if name else PU["mute"]

    # 저장 파일에 장면 상대(얼굴·이름 표시용)만 덧붙인다.
    def pu_save_json(d):
        st = renpy.store
        d["aw_focus"] = getattr(st, "cream_focus", None) or getattr(st, "active_route", None)

    config.save_json_callbacks.append(pu_save_json)

    PU_WEEK = ("월", "화", "수", "목", "금", "토", "일")

    def pu_today():
        t = _pu_time.localtime()
        return "%d:%02d" % (t.tm_hour, t.tm_min), "%d월 %d일 %s요일 · 퇴근 완료" % (t.tm_mon, t.tm_mday, PU_WEEK[t.tm_wday])

    def pu_newest():
        """가장 최근 저장 (쪽, 칸, 정보 dict). 없으면 None."""
        try:
            slot = renpy.newest_slot(r"^(\d+|auto|quick)-\d+$")
        except Exception:
            slot = None
        if not slot:
            return None
        page, name = slot.split("-", 1)
        info = renpy.slot_json(slot) or {}
        return page, name, info

    def pu_split_save(line):
        """'리아 R01 · 오늘은 동료 둘이 · 회사 앞' -> ('리아 R01 · 오늘은 동료 둘이', '회사 앞')"""
        line = line or ""
        if " · " in line:
            head, _, place = line.rpartition(" · ")
            return head, place
        return line, ""

transform pu_fade_in(d=0.0):
    on show:
        alpha 0.0 yoffset 14
        pause d
        easein 0.24 alpha 1.0 yoffset 0
    on replace:
        alpha 1.0 yoffset 0

style pu_text is default:
    font "fonts/Pretendard-Regular.otf"
    color "#1C1D22"
    outlines []
    language "korean-with-spaces"

# ── 타이틀: 잠금화면 ─────────────────────────────────────────
style pu_title_button is button:
    background pu_flat("#FAFAFC", 0.16, 22, "#FFFFFF", 0.18, 1.5)
    hover_background pu_flat("#FAFAFC", 0.30, 22, "#FFFFFF", 0.45, 1.5)
    padding (26, 20, 26, 20)
    xsize 274
style pu_title_button_text is pu_text:
    size 24
    bold True
    color "#FFFFFF"
style pu_title_small is button:
    background None
    hover_background pu_flat("#FFFFFF", 0.14, 14)
    padding (12, 6, 12, 8)
style pu_title_small_text is pu_text:
    size 19
    color "#FFFFFFCC"
    hover_color "#FFFFFF"

screen pu_title_note(person, when, line, i=0):
    $ face = pu_face(person, 56, 16)
    frame:
        at (pu_fade_in(0.2 + 0.12 * i) if silk_motion_on() else silk_still)
        xsize 600 padding (22, 18, 22, 18)
        background pu_glass(28, 0.9)
        hbox:
            spacing 18
            if face:
                add face yalign 0.0
            vbox:
                xfill True spacing 4
                fixed:
                    ysize 26
                    hbox:
                        spacing 8
                        add pu_flat(pu_person_color(person), 1.0, 5, size=(10, 10)) yalign 0.5
                        text pu_person_name(person) style "pu_text" size 19 bold True yalign 0.5
                    text when style "pu_text" size 16 color PU["mute"] xalign 1.0 yalign 0.5
                text line style "pu_text" size 22

screen main_menu():
    tag menu
    default show_preview_links = False
    $ clock, today = pu_today()
    $ newest = pu_newest()
    timer 20.0 repeat True action Function(renpy.restart_interaction)
    if renpy.loadable("images/cg/title_keyvisual.jpg"):
        add "images/cg/title_keyvisual.jpg" xysize (1920, 1080)
    else:
        add "silk ground"
    add silk("pveil", size=(1920, 1080))

    text clock style "pu_text" xpos 106 ypos 96 size 150 color "#FFFFFF" kerning -2 outlines [(0, "#0000004D", 0, 4)]
    text today style "pu_text" xpos 116 ypos 262 size 26 color "#E8E9EE"
    vbox:
        xpos 110 ypos 350 spacing 18
        text "퇴근 후, 우리" style "pu_text" size 92 bold True color "#FFFFFF" kerning -1.5 outlines [(0, "#00000059", 0, 4)]
        text "AFTER WORK, US" style "pu_text" size 24 color "#E8E9EE" kerning 6.7

    # 이어하기: 가장 최근 저장에서 바로 이어 읽는다. 저장이 없으면 처음부터.
    if newest:
        $ npage, nslot, ninfo = newest
        $ nfocus = ninfo.get("aw_focus") or pu_guess_focus(ninfo.get("_save_name", ""))
        $ nface = pu_face(nfocus, 78, 22) if nfocus else None
        $ nhead, nplace = pu_split_save(ninfo.get("_save_name", ""))
        $ cont_sub = " · ".join(x for x in (nhead, nplace) if x) or "마지막 저장에서 이어 읽기"
        $ cont_action = FileLoad(nslot, confirm=False, page=npage)
    else:
        $ nface = None
        $ cont_sub = "첫 장부터 읽기"
        $ cont_action = [SetVariable("cream_preview_active", False), SetVariable("cream_preview_mode", None), Start()]
    button:
        id "continue_button"
        at (pu_fade_in(0.05) if silk_motion_on() else silk_still)
        xpos 110 ypos 640 xsize 560
        padding (30, 26, 30, 26)
        background gx_soft(PU["y"], 1.0, None, 1.5, r=30, shadow=True, pad=(20, 14, 20, 28))
        hover_background gx_soft("#F2D900", 1.0, None, 1.5, r=30, shadow=True, pad=(20, 14, 20, 28))
        action cont_action
        alt "이어하기"
        default_focus True
        hbox:
            spacing 20 xfill True
            if nface:
                add nface yalign 0.5
            vbox:
                yalign 0.5 spacing 4
                text "이어하기" style "pu_text" size 32 bold True color PU["yd"]
                text (cont_sub if len(cont_sub) <= 26 else cont_sub[:25] + "…") style "pu_text" size 18 color PU["ysub"]
            text "›" style "pu_text" size 44 color PU["yd"] xalign 1.0 yalign 0.5

    grid 2 2:
        xpos 110 ypos 800 xspacing 12 yspacing 12
        textbutton "처음부터" id "start_button" style "pu_title_button" action [SetVariable("cream_preview_active", False), SetVariable("cream_preview_mode", None), Start()]
        textbutton "불러오기" id "load_button" style "pu_title_button" action ShowMenu("load")
        textbutton "회상" id "gallery_button" style "pu_title_button" action ShowMenu("gallery") alt "회상 갤러리"
        textbutton "설정" id "prefs_button" style "pu_title_button" action ShowMenu("preferences")
    hbox:
        xpos 98 ypos 962 spacing 4
        textbutton "우리의 기록" id "album_button" style "pu_title_small" action ShowMenu("progression_hub")
        textbutton "미니게임" id "minigame_button" style "pu_title_small" action ShowMenu("minigame_hub")
        if spring_story_unlocked():
            textbutton "숨은 이야기" id "spring_story_button" style "pu_title_small" action Start("spring_story")
        textbutton "크레딧" id "credits_button" style "pu_title_small" action ShowMenu("silk_credits")
        if not renpy.variant("web"):
            textbutton "종료" id "quit_button" style "pu_title_small" action Quit(confirm=False)

    # 오른쪽 아래 알림 묶음: 맨 위가 가장 최근, 아래로 갈수록 흐리고 작게.
    vbox:
        xanchor 1.0 xpos 1850 yanchor 1.0 ypos 984 spacing 14
        use pu_title_note("ria", "방금", "오늘 퇴근 같이 할래? 나 회사 앞이야!", 0)
        fixed:
            fit_first True
            at Transform(alpha=0.86, zoom=0.97, xanchor=1.0, xpos=1.0)
            use pu_title_note("seoyun", "3분 전", "오 분 말고 넉넉하게 빼 둘게.", 1)
        fixed:
            fit_first True
            at Transform(alpha=0.66, zoom=0.94, xanchor=1.0, xpos=1.0)
            use pu_title_note("jihyun", "12분 전", "급한 일 아니어도 돼.", 2)
    text ("ver " + config.version) style "pu_text" xanchor 1.0 xpos 1850 ypos 1028 size 16 color "#FFFFFFB3"

    # 개발 중 확인용 진입점. 배포판(개발자 모드 꺼짐)에서는 보이지 않는다.
    if config.developer:
        vbox:
            xanchor 1.0 xpos 1872 ypos 36 spacing 8
            textbutton "테스트 장면" id "preview_toggle" action ToggleScreenVariable("show_preview_links") style "silk_small_button" xalign 1.0
            if show_preview_links:
                hbox:
                    spacing 9 xalign 1.0
                    textbutton "화면 배치 확인" action Start("cream_preview_start") id "cream_preview_button" style "silk_small_button"
                    textbutton "R02 대화 확인" action Start("ria_r02_preview") id "ria_r02_preview_button" style "silk_small_button"
                    textbutton "R08 메신저 확인" action Start("office_phone_preview") id "phone_preview_button" style "silk_small_button"
                hbox:
                    spacing 9 xalign 1.0
                    textbutton "유진 전체 대본 확인" action Start("yujin_early_preview") id "yujin_preview_button" style "silk_small_button"
                    textbutton "지현 전체 대본 확인" action Start("jihyun_early_preview") id "jihyun_preview_button" style "silk_small_button"
                    textbutton "서윤 전체 대본 확인" action Start("seoyun_preview") id "seoyun_preview_button" style "silk_small_button"

# ── 시스템 화면 공통: 흐린 바탕 + 왼쪽 메뉴 ───────────────────
screen pu_backdrop(scene=False):
    if scene and not main_menu:
        add Solid("#2A2D36")
        add Transform(FileCurrentScreenshot(), xysize=(1920, 1080), fit="cover", blur=16)
        add Solid("#0A0C1459")
    elif renpy.loadable("images/cg/title_keyvisual.jpg"):
        add Transform("images/cg/title_keyvisual.jpg", xysize=(1920, 1080), blur=18, zoom=1.06, align=(0.5, 0.5))
        add Solid("#0A0C1440")
    else:
        add "silk ground"

style pu_side_button is button:
    background None
    hover_background pu_flat(PU["soft"], 1.0, 18)
    selected_background pu_flat(PU["ink"], 1.0, 18)
    selected_hover_background pu_flat(PU["ink"], 1.0, 18)
    padding (20, 16, 20, 16)
    xfill True
style pu_side_button_text is pu_text:
    size 23
    bold True
    color "#4A4D57"
    selected_color "#FFFFFF"
style pu_side_small is button:
    background None
    hover_background pu_flat(PU["soft"], 1.0, 14)
    padding (20, 12, 20, 12)
    xfill True
style pu_side_small_text is pu_text:
    size 19
    color "#80838D"
    hover_color "#1C1D22"

screen pu_side(active):
    frame:
        at (pu_fade_in() if silk_motion_on() else silk_still)
        xpos 56 ypos 56 xsize 330 ysize 968
        padding (22, 40, 22, 30)
        background pu_glass(34)
        vbox:
            spacing 6
            vbox:
                xpos 16 spacing 6
                text "퇴근 후, 우리" style "pu_text" size 26 bold True
                text "AFTER WORK, US" style "pu_text" size 14 color PU["mute"] kerning 2.8
            null height 28
            if not main_menu:
                textbutton "저장" id "gx_tab_save" style "pu_side_button" action ShowMenu("save") selected (active == "save")
            textbutton "불러오기" id "gx_tab_load" style "pu_side_button" action ShowMenu("load") selected (active == "load")
            if not main_menu:
                textbutton "대화 기록" id "gx_tab_history" style "pu_side_button" action ShowMenu("history") selected (active == "history")
            textbutton "설정" id "gx_tab_prefs" style "pu_side_button" action ShowMenu("preferences") selected (active == "preferences")
            if not main_menu:
                textbutton "우리의 기록" id "gx_tab_records" style "pu_side_button" action ShowMenu("progression_hub") selected (active == "progression_hub")
        vbox:
            yalign 1.0 spacing 2
            textbutton ("‹  돌아가기" if main_menu else "‹  게임으로 돌아가기") id "pu_back" style "pu_side_small" action Return() alt "돌아가기"
            if not main_menu:
                textbutton "처음 화면" id "pu_main_menu" style "pu_side_small" action MainMenu(confirm=True)

screen pu_heading(title):
    text title style "pu_text" size 54 bold True color "#FFFFFF" outlines [(0, "#0000004D", 0, 2)]

# ── 저장·불러오기 ───────────────────────────────────────────
# 칸 이름과 id(file_slot_*, file_page_*)는 예전과 같아 이전 저장도 그대로 보인다.
define config.thumbnail_width = 576
define config.thumbnail_height = 324
define SILK_FILE_PAGES = 6
define SILK_FILE_COLS = 3
define SILK_FILE_ROWS = 2
define PU_CARD = (466, 400)

init 8 python:
    def silk_save_name():
        # 저장 칸에 보일 한 줄: '장 제목 · 장소'
        st = renpy.store
        chapter = getattr(st, "chapter", "") or ""
        place = (getattr(st, "location", "") or "").rpartition("·")[2].strip()
        st.save_name = " · ".join(x for x in (chapter, place) if x)

    config.start_interact_callbacks.append(silk_save_name)

style pu_seg_button is button:
    background None
    hover_background pu_flat("#FFFFFF", 0.25, 14)
    selected_background pu_flat("#FFFFFF", 1.0, 14)
    selected_hover_background pu_flat("#FFFFFF", 1.0, 14)
    padding (20, 9, 20, 10)
style pu_seg_button_text is pu_text:
    size 18
    bold True
    color "#F0F1F4"
    selected_color "#1C1D22"
style pu_page_button is button:
    background pu_flat("#FAFAFC", 0.18, 23)
    hover_background pu_flat("#FAFAFC", 0.4, 23)
    selected_background pu_flat("#FFFFFF", 1.0, 23)
    selected_hover_background pu_flat("#FFFFFF", 1.0, 23)
    xysize (46, 46)
    padding (0, 0)
style pu_page_button_text is pu_text:
    size 18
    bold True
    color "#FFFFFF"
    selected_color "#1C1D22"
    xalign 0.5 yalign 0.5
style pu_card_button is button:
    background pu_glass(28, 0.93)
    hover_background gx_soft(PU["glass"], 0.96, PU["y"], 4.0, r=28, shadow=True, pad=(20, 14, 20, 28))
    insensitive_background pu_glass(28, 0.93)
    padding (0, 0)
    xysize PU_CARD
style pu_card_empty_button is button:
    background pu_flat("#FAFAFC", 0.10, 28, "#FFFFFF", 0.35, 2, "9 7")
    hover_background pu_flat("#FAFAFC", 0.18, 28, PU["y"], 1.0, 3, "9 7")
    insensitive_background pu_flat("#FAFAFC", 0.10, 28, "#FFFFFF", 0.35, 2, "9 7")
    padding (0, 0)
    xysize PU_CARD

screen file_slots(mode):
    $ page = FileCurrentPage()
    if (page in ("auto", "quick") and mode == "save") or (page not in ("auto", "quick") and not (page.isdigit() and 1 <= int(page) <= SILK_FILE_PAGES)):
        $ page = "1"
    use pu_backdrop
    use pu_side(mode)
    fixed:
        xpos 420 ypos 56 xysize (1444, 968)
        # 머리: 제목, (불러오기면) 전체·자동·빠른 저장 구분, 오른쪽에 쪽 번호
        hbox:
            ypos 4 spacing 24
            use pu_heading("저장" if mode == "save" else "불러오기")
            if mode == "load":
                frame:
                    yalign 0.75 padding (5, 5)
                    background pu_flat("#FAFAFC", 0.2, 18)
                    hbox:
                        spacing 4
                        textbutton "전체" style "pu_seg_button" action FilePage("1" if page in ("auto", "quick") else page) selected (page not in ("auto", "quick")) id "file_page_all"
                        textbutton "자동 저장" style "pu_seg_button" action FilePage("auto") selected (page == "auto") id "file_page_auto"
                        textbutton "빠른 저장" style "pu_seg_button" action FilePage("quick") selected (page == "quick") id "file_page_quick"
        if page not in ("auto", "quick"):
            hbox:
                xalign 1.0 ypos 22 spacing 10
                for p in range(1, SILK_FILE_PAGES + 1):
                    textbutton str(p) action FilePage(str(p)) selected (page == str(p)) style "pu_page_button" id ("file_page_%d" % p)
        grid SILK_FILE_COLS SILK_FILE_ROWS:
            ypos 112 xspacing 22 yspacing 22
            for i in range(1, SILK_FILE_COLS * SILK_FILE_ROWS + 1):
                $ slot = str(i)
                $ pg = page
                $ filled = FileLoadable(slot, page=pg)
                button:
                    at (silk_slot_in(i) if silk_motion_on() else silk_still)
                    style ("pu_card_button" if filled else "pu_card_empty_button")
                    id ("file_slot_%s_%s" % (pg, slot))
                    action (FileSave(slot, confirm=True, page=pg) if mode == "save" else FileLoad(slot, confirm=True, page=pg))
                    sensitive (mode == "save" or filled)
                    alt ("%s쪽 %s칸" % (pg, slot))
                    fixed:
                        xysize PU_CARD
                        if filled:
                            $ save_line = FileSaveName(slot, empty="", page=pg)
                            $ who = FileJson(slot, "aw_focus", empty=None, missing=None, page=pg) or pu_guess_focus(save_line)
                            $ face = pu_face(who, 42, 13) if who else None
                            $ head, place = pu_split_save(save_line)
                            hbox:
                                xpos 18 ypos 18 spacing 12
                                if face:
                                    add face yalign 0.5
                                if who:
                                    add pu_flat(pu_person_color(who), 1.0, 5, size=(10, 10)) yalign 0.5
                                text (pu_person_name(who) if who else ("자동 저장" if pg == "auto" else ("빠른 저장" if pg == "quick" else "%s쪽 %s칸" % (pg, slot)))) style "pu_text" size 18 bold True yalign 0.5
                            text FileTime(slot, page=pg, format="%m.%d %H:%M", empty="") style "pu_text" size 15 color PU["mute"] xanchor 1.0 xpos 448 ypos 30
                            add AlphaMask(Transform(FileScreenshot(slot, page=pg), xysize=(430, 242)), pu_flat("#FFFFFF", 1.0, 16, size=(430, 242))) xpos 18 ypos 74
                            text (head if len(head) <= 24 else head[:23] + "…") style "pu_text" size 21 bold True xpos 18 ypos 330
                            text place style "pu_text" size 16 color PU["mute"] xpos 18 ypos 362
                            frame:
                                xanchor 1.0 xpos 448 ypos 344 padding (18, 10, 18, 10)
                                background None
                                hover_background pu_flat(PU["y"], 1.0, 14)
                                text ("여기에 저장" if mode == "save" else "이어 보기") style "pu_text" size 17 bold True color "#00000000" hover_color PU["yd"]
                        else:
                            text "비어 있음" style "pu_text" size 22 bold True color "#FFFFFFBF" hover_color "#FFFFFF" align (0.5, 0.5)
                            if mode == "save":
                                text "여기에 저장" style "pu_text" size 17 color "#00000000" hover_color PU["y"] xalign 0.5 ypos 230

screen save():
    tag menu
    use file_slots("save")
screen load():
    tag menu
    use file_slots("load")

# ── 설정: 휴대폰 설정 앱처럼 묶은 카드 ─────────────────────────
style pu_bar is bar:
    ysize 28
    left_bar Fixed(Transform(pu_flat("#1C1D22", 1.0, 4), ysize=8, yalign=0.5))
    right_bar Fixed(Transform(pu_flat("#E2E3E8", 1.0, 4), ysize=8, yalign=0.5))
    thumb gx_soft("#FFFFFF", 1.0, None, 1.5, r=14, shadow=True, pad=(8, 6, 8, 12))
    thumb_offset 14
    left_gutter 0
    right_gutter 0
style pu_toggle_button is button:
    background silk("ptoggle", False)
    selected_background silk("ptoggle", True)
    xysize (66, 38)
    padding (0, 0)
style pu_mini_seg_button is button:
    background None
    hover_background pu_flat("#FFFFFF", 0.6, 12)
    selected_background gx_soft("#FFFFFF", 1.0, None, 1.5, r=12, shadow=False)
    padding (20, 9, 20, 10)
style pu_mini_seg_button_text is pu_text:
    size 18
    bold True
    color "#5A5D66"
    selected_color "#1C1D22"

screen pu_group(title):
    frame:
        xfill True padding (28, 10, 28, 10)
        background pu_glass(28, 0.93)
        vbox:
            xfill True
            text title style "pu_text" size 16 bold True color PU["mute"] kerning 1.3 ypos 6
            null height 10
            transclude

screen pu_row(label, note=None, first=False):
    vbox:
        xfill True
        if not first:
            add Solid(PU["line"]) ysize 1
        hbox:
            xfill True ysize (96 if note else 76)
            vbox:
                yalign 0.5 spacing 4 xmaximum 360
                text label style "pu_text" size 23 bold True
                if note:
                    text note style "pu_text" size 16 color PU["mute"] line_spacing 2
            hbox:
                xalign 1.0 yalign 0.5 spacing 14
                transclude

screen pu_toggle(label, action, on):
    button:
        style "pu_toggle_button"
        action action
        selected on
        alt label
        yalign 0.5

screen pu_slider(value, shown=None):
    bar value value xsize 300 style "pu_bar" yalign 0.5
    text (shown or "") style "pu_text" size 18 bold True color PU["mute"] xsize 64 text_align 1.0 yalign 0.5

screen preferences():
    tag menu
    use pu_backdrop
    use pu_side("preferences")
    fixed:
        xpos 420 ypos 56 xysize (1444, 968)
        hbox:
            ypos 4
            use pu_heading("설정")
        textbutton "캐릭터 움직임  ›" id "motion_settings" style "pu_mini_seg_button" background pu_glass(22, .96) text_size 24 xalign 1.0 ypos 10 padding (32, 14) action ShowMenu("rig_preferences")
        hbox:
            ypos 112 spacing 22
            vbox:
                xsize 711 spacing 22
                use pu_group("화면"):
                    use pu_row("화면 모드", "F11 키로도 바꿀 수 있어요.", True):
                        frame:
                            padding (5, 5)
                            background pu_flat(PU["soft"], 1.0, 16)
                            hbox:
                                spacing 4
                                textbutton "창모드" style "pu_mini_seg_button" action Preference("display", "window")
                                textbutton "전체화면" style "pu_mini_seg_button" action Preference("display", "fullscreen")
                    use pu_row("야간 대화창", "대화와 지문을 짙은 남색 바탕으로 읽습니다."):
                        use pu_toggle("야간 대화창", ToggleField(persistent, "gx_night_reading", True, False), bool(persistent.gx_night_reading))
                use pu_group("글자"):
                    use pu_row("글자 표시 속도", None, True):
                        use pu_slider(Preference("text speed"), ("즉시" if preferences.text_cps == 0 else str(int(preferences.text_cps))))
                    use pu_row("자동 진행 대기 시간"):
                        use pu_slider(Preference("auto-forward time"), str(int(preferences.afm_time)))
                    if preferences.text_cps == 0:
                        $ speed_action = SetField(preferences, "text_cps", persistent.gx_read_speed or 40)
                    else:
                        $ speed_action = [SetField(persistent, "gx_read_speed", preferences.text_cps), Preference("text speed", 0)]
                    use pu_row("글자 즉시 표시", "대사를 한 번에 보여 줍니다."):
                        use pu_toggle("글자 즉시 표시", speed_action, preferences.text_cps == 0)
                    use pu_row("읽은 대사만 스킵", "처음 보는 대사에서는 스킵이 멈춥니다."):
                        use pu_toggle("읽은 대사만 스킵", Preference("skip", "toggle"), not preferences.skip_unseen)
            vbox:
                xsize 711 spacing 22
                use pu_group("소리"):
                    if config.has_music:
                        use pu_row("배경 음악", None, True):
                            use pu_slider(Preference("music volume"), str(int(round(preferences.get_volume("music") * 100))))
                    if config.has_sound:
                        use pu_row("효과음"):
                            use pu_slider(Preference("sound volume"), str(int(round(preferences.get_volume("sfx") * 100))))
                    if config.has_voice:
                        use pu_row("음성"):
                            use pu_slider(Preference("voice volume"), str(int(round(preferences.get_volume("voice") * 100))))
                    use pu_row("전체 소리 끄기"):
                        use pu_toggle("전체 소리 끄기", Preference("all mute", "toggle"), preferences.get_mute("music") and preferences.get_mute("sfx"))
                use pu_group("연출"):
                    use pu_row("화면 움직임 효과", "장 제목 카드, 버튼 움직임, 하트 같은 연출", True):
                        use pu_toggle("화면 움직임 효과", ToggleField(persistent, "silk_motion", True, False), silk_motion_on())
                    use pu_row("메신저 입력 중 연출", "상대가 입력하는 동안 잠깐 기다립니다."):
                        use pu_toggle("메신저 입력 중 연출", ToggleField(persistent, "phone_typing_enabled"), bool(persistent.phone_typing_enabled))
                text "호감도는 함께 겪은 관계의 진전을 보여 줍니다. 취향에 정답은 없고, 선택에 따라 반응과 기억이 달라집니다.":
                    style "pu_text" size 19 color "#FFFFFFCC" line_spacing 6 outlines [(0, "#00000080", 0, 1)]

# ── 대화 기록: 메신저 대화창 ────────────────────────────────
style pu_close_button is button:
    background None
    hover_background pu_flat(PU["soft"], 1.0, 22)
    xysize (48, 48)
    padding (0, 0)
style pu_close_button_text is pu_text:
    size 34
    color "#80838D"
    hover_color "#1C1D22"
    xalign 0.5 yalign 0.5

screen history():
    tag menu
    use pu_backdrop(scene=True)
    frame:
        at (pu_fade_in() if silk_motion_on() else silk_still)
        xpos 410 ypos 56 xsize 1100 ysize 968
        padding (0, 34, 0, 0)
        background pu_glass(34, 0.95)
        vbox:
            fixed:
                xsize 1100 ysize 52
                hbox:
                    xpos 42 spacing 16
                    text "대화 기록" style "pu_text" size 34 bold True yalign 1.0
                    text (getattr(store, "chapter", "") or "") style "pu_text" size 17 color PU["mute"] yalign 0.85
                textbutton "×" id "history_close" style "pu_close_button" action Return() alt "돌아가기" xanchor 1.0 xpos 1068 yalign 0.5
            null height 18
            add Solid(PU["line"]) ysize 1
            viewport:
                id "history_viewport"
                xsize 1100 ysize 860
                mousewheel True draggable True arrowkeys True
                scrollbars "vertical"
                vscrollbar_xsize 6
                vscrollbar_base_bar Null()
                vscrollbar_thumb pu_flat("#D6D8DF", 1.0, 3)
                vscrollbar_unscrollable "hide"
                yinitial 1.0
                vbox:
                    xsize 1084 spacing 14
                    null height 10
                    for entry in _history_list:
                        $ who = entry.who
                        $ what = entry.what
                        $ key = silk_speaker_key(who)
                        if not who or what.startswith("『"):
                            text what style "pu_text" size 20 color PU["narr"] line_spacing 6 xalign 0.5 text_align 0.5 xmaximum 820 substitute False
                        elif key == "도현":
                            frame:
                                xalign 1.0 xoffset -42 xmaximum 640 padding (18, 13, 18, 13)
                                background silk("pbubble", PU["y"], True)
                                text what style "pu_text" size 21 color PU["yd"] line_spacing 6 substitute False
                        else:
                            $ face = pu_face(key, 52, 17)
                            hbox:
                                xpos 42 spacing 12
                                if face:
                                    add face
                                else:
                                    null width 52
                                vbox:
                                    spacing 4
                                    text key style "pu_text" size 15 bold True color "#60636D"
                                    frame:
                                        xmaximum 640 padding (18, 13, 18, 13)
                                        background silk("pbubble", PU["bubble"], False)
                                        text what style "pu_text" size 21 line_spacing 6 substitute False
                    null height 30

# ── 확인창 ─────────────────────────────────────────────────
style pu_alert_no is button:
    background pu_flat(PU["soft"], 1.0, 16)
    hover_background pu_flat("#E2E3E8", 1.0, 16)
    xsize 264 ysize 62
style pu_alert_no_text is pu_text:
    size 21
    bold True
    xalign 0.5 yalign 0.5
style pu_alert_yes is button:
    background pu_flat(PU["ink"], 1.0, 16)
    hover_background pu_flat("#383B45", 1.0, 16)
    xsize 264 ysize 62
style pu_alert_yes_text is pu_text:
    size 21
    bold True
    color "#FFFFFF"
    xalign 0.5 yalign 0.5

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    $ head, _, rest = message.partition("\n")
    add Solid("#0A0C148C")
    frame:
        at (pu_fade_in() if silk_motion_on() else silk_still)
        xalign 0.5 yalign 0.5 xsize 620 padding (40, 42, 40, 30)
        background pu_glass(34, 0.97)
        vbox:
            xfill True spacing 14
            text head style "pu_text" size 32 bold True xalign 0.5 text_align 0.5
            if rest.strip():
                text rest.strip() style "pu_text" size 21 color "#5E616B" xalign 0.5 text_align 0.5 line_spacing 6
            null height 16
            hbox:
                xalign 0.5 spacing 12
                textbutton "취소" style "pu_alert_no" action no_action id "confirm_no"
                textbutton "확인" style "pu_alert_yes" action yes_action id "confirm_yes"
    key "game_menu" action no_action

# ── 저장 알림(토스트) ──────────────────────────────────────
transform pu_toast_in:
    on show:
        alpha 0.0 yoffset -16
        easein 0.22 alpha 1.0 yoffset 0
    on hide:
        easeout 0.3 alpha 0.0 yoffset -10

screen notify(message):
    zorder 150
    style_prefix "notify"
    frame:
        at pu_toast_in
        xalign 0.5 ypos 44 padding (16, 14, 24, 14)
        background pu_glass(24, 0.95)
        hbox:
            spacing 14
            add silk("pcheck", size=(40, 40)) yalign 0.5
            text message style "pu_text" size 20 bold True yalign 0.5
            if not main_menu and getattr(store, "chapter", ""):
                text store.chapter style "pu_text" size 16 color PU["mute"] yalign 0.5
    timer 3.25 action Hide("notify")

init -2 python:
    _preview_rigs = {}
    def _rig_preview(who):
        # Don't change the expression or spring state of the current scene.
        key = "office_pose02" if who == "yujin" else "office_pose01"
        if who not in _preview_rigs:
            _preview_rigs[who] = LiveRig(who, key)
        return _preview_rigs[who]

screen rig_preferences():
    tag menu
    default person = "seoyun"
    use pu_backdrop
    use pu_side("preferences")
    fixed:
        xpos 420 ypos 56 xysize (1444, 968)
        use pu_heading("캐릭터 움직임")
        textbutton "일반 설정으로" id "motion_back" style "pu_mini_seg_button" background pu_glass(22, .96) text_size 24 padding (32, 14) xalign 1.0 ypos 12 action ShowMenu("preferences")
        hbox:
            ypos 112 spacing 22
            frame:
                xysize (711, 856)
                background pu_glass(28, .96)
                padding (24, 24)
                fixed:
                    viewport:
                        ypos 90 xysize (663, 718)
                        draggable False
                        mousewheel False
                        fixed:
                            xysize (663, 718)
                            add Transform(_rig_preview(person), zoom=.74, mesh=True) xpos -438 ypos -35
                    hbox:
                        xalign .5 spacing 12
                        for who, name in (("seoyun","한서윤"), ("jihyun","백지현"), ("ria","강리아"), ("yujin","차유진")):
                            textbutton name style "pu_mini_seg_button" id ("preview_" + who) text_size 23 text_selected_color "#FFFFFF" text_selected_hover_color "#FFFFFF" background (pu_flat(PU["ink"],1.,16) if person == who else pu_flat(PU["soft"],1.,16)) selected (person == who) action SetScreenVariable("person", who)
            vbox:
                xsize 711 spacing 22
                use pu_group("움직임 강도"):
                    for field, title, note, limit in (("rig_motion", "고개와 몸짓", "고개 기울기와 상체 움직임", 150), ("rig_breath", "호흡", "숨을 쉴 때의 움직임", 150), ("rig_hair", "머리카락", "앞머리와 머리끝의 흔들림", 150), ("rig_bust", "바스트 모핑", "옷과 자세에 따른 추가 움직임", 200)):
                        use pu_row(title, note, field == "rig_motion"):
                            use pu_slider(FieldValue(persistent, field, range=limit, step=1), str(int(getattr(persistent, field))) + "%")
                frame:
                    xfill True padding (28, 25)
                    background pu_glass(28, .93)
                    vbox:
                        spacing 17
                        text "설정은 네 캐릭터의 모든 의상에 적용됩니다." style "pu_text" size 22 bold True
                        text "100%가 기본값입니다. 0%로 낮추면 해당 움직임이 꺼집니다. 눈 깜빡임과 대사에 따른 입 모양은 유지됩니다." style "pu_text" size 20 color PU["mute"] line_spacing 7
                        hbox:
                            spacing 18
                            textbutton "모두 끄기" id "motion_off" background pu_flat(PU["soft"],1.,14) style "pu_mini_seg_button" action [SetField(persistent, f, 0) for f in ("rig_motion", "rig_breath", "rig_hair", "rig_bust")]
                            textbutton "기본값 복원" id "motion_reset" background pu_flat(PU["y"],1.,14) style "pu_mini_seg_button" action [SetField(persistent, f, 100) for f in ("rig_motion", "rig_breath", "rig_hair", "rig_bust")]


