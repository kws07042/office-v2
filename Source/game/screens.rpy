define prototype_font = FontGroup().add("DejaVuSans.ttf", 0x0000, 0x04ff).add("DejaVuSans.ttf", 0x2000, 0x206f).add("SourceHanSansLite.ttf", 0x0500, 0x1fff).add("SourceHanSansLite.ttf", 0x2070, 0xffff)

# 화면 모양은 실크와 립스틱(E안)을 따른다. 그리기 도구와 색은 silk_ui.rpy에 있다.
style default:
    font prototype_font
    size 39
    color "#2B2F38"
style button:
    padding (33, 18, 39, 26)
    background silk_surface("button")
    hover_background silk_surface("hover")
    selected_background silk_surface("selected")
    insensitive_background silk_surface("soft")
style button_text:
    color "#2B2F38"
    hover_color "#C2416A"
    selected_color "#FFFDFB"
    insensitive_color "#A3959B"
style choice_button is button:
    padding (33, 18, 39, 26)
    xfill True
    yminimum 78
style choice_button_text is button_text:
    size 30
    xalign 0.5
    text_align 0.5
style cream_quick_button is button:
    background None
    hover_background None
    selected_background None
    insensitive_background None
    padding (14, 8)
style cream_quick_button_text is button_text:
    size 23
    color "#6E4553"
    hover_color "#3B0B22"
    selected_color "#3B0B22"
style event_text is default:
    color "#eef0f5"
style event_button is button:
    background Solid("#303a53")
    hover_background Solid("#4c5676")
    selected_background Solid("#4c5676")
    insensitive_background Solid("#252c40")
style event_button_text is button_text:
    color "#eef0f5"
    hover_color "#fff3d9"
    selected_color "#fff3d9"

# 선택지(3개 이하, 짧은 줄)가 뜨는 동안 히로인이 오른쪽으로 비켜서고(0.3초), 선택지는 왼쪽 가운데에 선다.
# 무대(cream_stage)는 오버레이라 선택지 화면보다 먼저 평가되므로, 그릴 때마다 선택지가 떠 있는지 본다.
init python:
    import time as _gx_time
    GX_STAGE_ASIDE_X = 460
    GX_STAGE_ASIDE_SECS = 0.3
    GX_CHOICE_CENTER_X = 740
    GX_CHOICE_WIDTH = 900
    _gx_aside = {"from": 0.0, "to": 0.0, "t0": 0.0}

    def gx_choice_aside():
        sc = renpy.get_screen("choice")
        if not sc:
            return False
        items = sc.scope.get("items") or ()
        if sc.scope.get("pc") or not (0 < len(items) <= 3):
            return False
        return not office_ui_long_choices(items)

    def _gx_aside_now(now):
        a = _gx_aside
        span = GX_STAGE_ASIDE_SECS if silk_motion_on() else 0.0
        k = 1.0 if span <= 0 else min(1.0, max(0.0, (now - a["t0"]) / span))
        k = k * k * (3 - 2 * k)
        return a["from"] + (a["to"] - a["from"]) * k, k >= 1.0

    def gx_stage_aside_fn(trans, st, at):
        now = _gx_time.time()
        target = float(GX_STAGE_ASIDE_X if gx_choice_aside() else 0)
        if target != _gx_aside["to"]:
            x, _done = _gx_aside_now(now)
            _gx_aside.update({"from": x, "to": target, "t0": now})
        x, done = _gx_aside_now(now)
        trans.xoffset = int(round(x))
        return 0 if not done else 0.1

    gx_stage_aside = Transform(function=gx_stage_aside_fn)

screen cream_stage():
    zorder -100
    if not main_menu and not event_cut_active:
        if art_stage_has_picture():
            add "art stage"
        else:
            add ("gui/cream/stage_" + cream_stage_mode() + ".svg") xysize (1920, 1080)
        if art_cg_path():
            pass
        elif heroine_sprite_visible():
            add "heroine stage sprite" xalign 0.5 ypos SPRITE_YPOS at [(silk_bust_idle if silk_motion_on() else silk_still), gx_stage_aside]
        elif cream_ria_visible():
            add "ria ui bust" xalign 0.5 ypos 42 at [(silk_bust_idle if silk_motion_on() else silk_still), gx_stage_aside]
        elif cream_yujin_visible():
            add "yujin ui bust" xalign 0.5 ypos 75 at [(silk_bust_idle if silk_motion_on() else silk_still), gx_stage_aside]

screen cream_heart(fraction):
    fixed:
        xsize 30 ysize 30
        add silk("heart", False, size=(30, 30))
        if fraction > 0:
            add Crop((0, 0, max(1, int(30 * min(1.0, fraction))), 30), silk("heart", True, size=(30, 30)))

transform silk_heart_pulse:
    zoom 1.0
    easein 0.12 zoom 1.22
    easeout_bounce 0.5 zoom 1.0

screen silk_big_heart(value, tier="normal"):
    # 큰 하트 하나가 아래부터 차오른다(0~100). 테두리는 신뢰: 금색(높음) / 보통 / 흐린 점선(낮음).
    $ heart_h = 69
    $ filled = int(heart_h * max(0, min(100, value)) / 100.0)
    $ flash = renpy.get_screen("bond_flash")
    fixed:
        xysize (78, 72)
        at ((bond_shake if (flash and flash.scope.get("kind") == "drop") else (silk_heart_pulse if ((renpy.get_screen("silk_heart_burst") or flash) and silk_motion_on()) else silk_still)) if silk_motion_on() else silk_still)
        add silk("bigheart", "back", size=(78, 72))
        if filled > 0:
            add Crop((0, heart_h - filled, 78, filled), silk("bigheart", "fill", size=(78, 72))) ypos (heart_h - filled)
        add silk("bigheart", ("line_gold" if tier == "gold" else ("line_low" if tier == "low" else "line")), size=(78, 72))
        text str(value) font "fonts/Jua-Regular.ttf" size 26 color ("#FFFDFB" if value >= 45 else "#3B0B22") xalign 0.5 ypos 20 outlines []

init python:
    def gx_hud_parts(location):
        """'토요일 오후 · 비가 내리는 동네 카페' -> ('토요일 오후', '비가 내리는 동네 카페')."""
        text = location or ""
        if " · " in text:
            when, place = text.split(" · ", 1)
            return when, place
        return "", text

screen story_header():
    zorder 10
    if not main_menu and not event_cut_active and not cream_menu_open():
        $ chapter_code, chapter_title = silk_chapter_parts(chapter)
        $ hud_when, hud_place = gx_hud_parts(location)
        # 왼쪽 위 HUD(hud_bar_blank.png): 분홍 알약에 장 번호, 달력 옆에 때, 핀 옆에 장소. 글자 길이만큼 늘어난다.
        vbox:
            at (silk_header_in(-60) if silk_motion_on() else silk_still)
            xpos 24 ypos 24 spacing 0
            frame:
                padding (0, 0)
                # 원본 HUD는 테두리만 있는 투명한 띠라, 글자가 그림 위에서도 읽히도록 반투명 판을 깐다.
                background Transform(silk("flat", "#1E222BB3", 26), ysize=50, yoffset=12)
                hbox:
                    spacing 0
                    fixed:
                        xysize (172, 75)
                        add gx_hud_left
                        text (chapter_code or "TODAY") xpos 67 xanchor 0.5 ypos 33 yanchor 0.5 font "fonts/Jua-Regular.ttf" size (26 if len(chapter_code or "TODAY") <= 5 else 20) color "#FFFFFF" outlines []
                    if hud_when:
                        frame:
                            ysize 75 padding (0, 0, 18, 0)
                            background gx_hud_stretch
                            text hud_when ypos 33 yanchor 0.5 size 23 color "#FFFFFF" outlines [] xmaximum 260
                    add gx_hud_pin
                    frame:
                        ysize 75 padding (0, 0, 22, 0)
                        background gx_hud_stretch
                        text hud_place ypos 33 yanchor 0.5 size 23 color "#FFFFFF" outlines [] xmaximum 520
                    add gx_hud_right
            if chapter_title:
                text chapter_title xpos 26 font silk_title_font(chapter_title) size 26 color "#FFFFFF" outlines [(3, "#1E0C1688", 0, 2)] xmaximum 760
        # 오른쪽 위: 히로인 이름·관계 + 호감도 막대(affinity_bar.png).
        $ focus = active_route if active_route in affinity else (cream_focus if cream_focus in affinity else "ria")
        $ person_name = {"ria":"강리아", "jihyun":"백지현", "yujin":"차유진", "seoyun":"한서윤"}[focus]
        $ flash = renpy.get_screen("bond_flash")
        frame:
            at (silk_header_in(60) if silk_motion_on() else silk_still)
            xanchor 1.0 xpos 1773 ypos 34 xsize 312
            padding (20, 10, 14, 6)
            # 목업 스타일: 아이보리 판 + 웜그레이 가는 선 + 부드러운 그림자. 하트 게이지 그림은 예전 것을 그대로 쓴다.
            background gx_soft(GX_IVORY, 0.94, GX_WARM_LINE, 1.5, r=24, pad=(12, 8, 12, 18))
            vbox:
                spacing 0
                hbox:
                    spacing 12
                    add silk("flat", gx_speaker_bar(person_name), 3) xysize (6, 30) yalign 0.5
                    text person_name font "fonts/Jua-Regular.ttf" size 28 color "#2B2F38" yalign 0.5
                    text relation_stage(focus) size 19 color ("#8A8F9A" if bond_trust_tier(focus) == "low" else "#C2416A") yalign 0.5 xmaximum 150
                fixed:
                    xysize (278, 50)
                    at ((bond_shake if (flash and flash.scope.get("kind") == "drop") else (silk_heart_pulse if ((renpy.get_screen("silk_heart_burst") or flash) and silk_motion_on()) else silk_still)) if silk_motion_on() else silk_still)
                    add gx_affinity(bond_mind(focus)) zoom 0.9 xpos -6 ypos -6
                    text str(bond_mind(focus)) font "fonts/Jua-Regular.ttf" size 22 color "#2B2F38" xanchor 1.0 xpos 278 yalign 0.5 outlines []
        if cream_preview_active:
            use cream_preview_controls

init python:
    DOC_OFFICE_WORDS = ("회사", "사무", "회의", "피칭", "클라이언트", "탕비", "옥상", "복도", "계단", "GY", "팝업", "현장", "작업 공간", "공용")

    def dialogue_doc_stamp():
        place = getattr(renpy.store, "location", "") or ""
        return "내부 메모" if any(w in place for w in DOC_OFFICE_WORDS) else "개인 메모"

default dialogue_cg_mode = False
default dialogue_cg_location = None

init python:
    def dialogue_cg_begin():
        renpy.store.dialogue_cg_mode = True
        renpy.store.dialogue_cg_location = getattr(renpy.store, "location", None)

    def dialogue_cg_check():
        # 친밀 장면이 끝나 장소가 바뀌면 평소 대화창으로 돌아간다.
        st = renpy.store
        if st.dialogue_cg_mode and getattr(st, "location", None) != st.dialogue_cg_location:
            st.dialogue_cg_mode = False

    config.start_interact_callbacks.append(dialogue_cg_check)

# 대화창 — 평소(F): 웜그레이 업무 서류 반투명 판 + 와인 이름표 + 클립.
#          친밀 장면(H): 판 없이 아래쪽 어두운 그라데이션 위에 짧은 대사만.
screen cream_dialogue_panel(who, what, use_substitution=True, advance=True):
    if dialogue_cg_mode or event_cut_active:
        add "gui/window/cg_scrim.png" xpos 0 ypos 795 xysize (1920, 285)
        # 친밀 장면 미니바: 사진 찍기 · 창 숨기기 · 기록함
        use gx_cg_minibar
        window:
            id "window"
            xpos 0 ypos 900 xsize 1920 ysize 165
            padding (156, 0, 156, 0)
            background None
            foreground None
            vbox:
                spacing 6
                if who:
                    text who id "who" font silk_title_font(who) size 29 color "#E8C99A" outlines []
                text what:
                    id "what"
                    font "fonts/Pretendard-Regular.otf"
                    size 36
                    color "#FBEFE6"
                    outlines [(3, "#14080E99", 0, 2)]
                    xmaximum 1590
                    line_spacing 9
                    language "korean-with-spaces"
                    substitute use_substitution
        if advance:
            add silk("next", "#E8C99A", size=(21, 14)) xpos 1764 ypos 969 at (silk_next_bob if silk_motion_on() else silk_still)
    else:
        # 대화창(A 묶음 v2 gui_dialogue_box 9조각): 흰 판 + 왼쪽 위 어두운 이름표 + 히로인 색 세로 막대.
        $ bx, by, bw, bh = GX_DLG_BOX
        add (gx_dialogue_frame if who else gx_dialogue_frame_plain) xpos bx ypos by xysize (bw, bh) at (silk_panel_in if silk_motion_on() else silk_still)
        if who:
            fixed:
                at (silk_tag_in if silk_motion_on() else silk_still)
                xpos (bx + 30) ypos (by - 34) xysize (317, 64)
                add gx_name_plate xysize (317, 64)
                add silk("flat", gx_speaker_bar(who), 3) xpos 24 ypos 14 xysize (7, 36)
                hbox:
                    xpos 48 yalign 0.5 spacing 12
                    text who:
                        id "who"
                        font silk_title_font(who)
                        size gx_name_size(who)
                        color "#FFFFFF"
                        outlines []
                        yalign 0.5
                    if silk_english(who):
                        text silk_english(who) font "fonts/PlayfairDisplay-Italic.ttf" size 19 color "#B9BDC6" outlines [] yalign 0.6
        window:
            at (silk_panel_in if silk_motion_on() else silk_still)
            id "window"
            xpos (bx + 72) ypos (by + 54) xsize (bw - 150) ysize 136
            padding (0, 0, 0, 0)
            background None
            foreground None
            text what:
                id "what"
                font "fonts/Pretendard-Regular.otf"
                size 34
                color "#2B2F38"
                outlines []
                xmaximum (bw - 150)
                line_spacing 8
                language "korean-with-spaces"
                substitute use_substitution
        # 판 오른쪽 아래 조작 버튼 다섯 개(아이콘은 코드로 그린다).
        for alt_label, dx, kind in GX_DLG_CONTROLS:
            button:
                xanchor 0.5 yanchor 0.5
                xpos int(bx + bw + dx) ypos int(by + bh + GX_DLG_CONTROL_DY)
                xysize GX_DLG_CONTROL_SIZE padding (0, 0)
                background None
                foreground gx_dialogue_control_icon(kind, "#BFC2CA")
                hover_background Transform(silk("flat", "#F7D9DF", 10), alpha=0.75)
                selected_background Transform(silk("flat", "#F7D9DF", 10), alpha=0.5)
                idle_foreground gx_dialogue_control_icon(kind, "#6F7480")
                hover_foreground gx_dialogue_control_icon(kind, "#C2416A")
                selected_foreground gx_dialogue_control_icon(kind, "#C2416A")
                action gx_dialogue_control(kind)
                alt alt_label
        if advance:
            add silk("next", GX_ROSE, size=(24, 16)) xanchor 0.5 xpos int(bx + bw - 38) ypos int(by + bh - 104) at (silk_next_bob if silk_motion_on() else silk_still)

screen say(who, what):
    use cream_dialogue_panel(who, what)

screen silk_choice_item(item, i=0, n=0, intimate=False, wide=False):
    $ choice_text, choice_chip = silk_choice_parts(item.caption)
    $ choice_sub = None
    if wide and not choice_chip and " — " in choice_text:
        $ choice_text, choice_sub = choice_text.split(" — ", 1)
    button:
        at ((silk_choice_in(i), silk_choice_hover) if silk_motion_on() else (silk_still,))
        style "silk_choice_button"
        # 친밀한 장면으로 이어지는 줄은 하트가 그려진 진분홍 알약(choice_intimate). 하트 뒤에서 글을 시작한다.
        background (gx_choice_intimate if choice_chip else gx_choice_idle)
        hover_background (gx_choice_intimate_hover if choice_chip else gx_choice_hover)
        selected_background (gx_choice_intimate_hover if choice_chip else gx_choice_hover)
        left_padding (100 if choice_chip else 66)
        action ([Function(silk_pick, i, n, intimate), item.action] if n else item.action)
        alt item.caption
        # 번호(01·02·03) + 본문. 꼬리표는 줄 오른쪽 끝(글상자 폭 602 기준)에 맞춘다.
        hbox:
            spacing 18
            text ("%02d" % (i + 1)) style ("silk_choice_num_on_pink" if choice_chip else "silk_choice_num") yalign 0.5 min_width 60
            text choice_text style ("silk_choice_text_on_pink" if choice_chip else "silk_choice_text") language "korean-with-spaces" xmaximum (400 if choice_chip else (1420 if wide else 690)) min_width (400 if choice_chip else 0)
            if choice_sub:
                text choice_sub style "silk_choice_sub" yalign 0.5 xmaximum (1420 - 29 * len(choice_text))
            if choice_chip:
                frame:
                    background None padding (0, 0) xsize 230 yalign 0.5
                    frame:
                        at (silk_chip_glow if silk_motion_on() else silk_still)
                        xalign 1.0
                        padding (18, 7)
                        background silk("flat", "#FFE6EA", 14)
                        text choice_chip font "fonts/Pretendard-Regular.otf" size 18 color "#C2416A" outlines []

screen office_choice_list(items):
    vbox:
        xsize 990 spacing 18
        for i, item in enumerate(items):
            use silk_choice_item(item, i)

screen choice(items, pc=False):
    zorder 30
    # 선택지가 뜨면 무대를 살짝 어둡게 한다(PC 메신저는 자체 어둡게).
    # 목업 스타일: 히로인이 오른쪽으로 비켜서므로(gx_choice_aside) 아주 옅게만 깐다.
    if not pc:
        add Solid("#180A12") alpha (0.2 if gx_choice_aside() else 0.42)
    if pc:
        use pc_messenger_choice(items)
    elif len(items) <= 3:
        if _history_list:
            use cream_dialogue_panel(_history_list[-1].who, _history_list[-1].what, False, False)
        if office_ui_long_choices(items):
            viewport:
                xalign 0.5 ypos 183 xsize 1008 ysize 501
                mousewheel True draggable True arrowkeys True
                scrollbars "vertical"
                vscrollbar_xsize 9 vscrollbar_base_bar Solid("#E1D7CF") vscrollbar_thumb Solid("#B3123F") vscrollbar_unscrollable "hide"
                use office_choice_list(items)
        else:
            vbox:
                xanchor 0.5 xpos GX_CHOICE_CENTER_X yanchor 1.0 ypos (669 if silk_has_intimate(items) else 714) xsize GX_CHOICE_WIDTH spacing 16
                for i, item in enumerate(items):
                    use silk_choice_item(item, i, len(items), silk_has_intimate(items))
        if silk_has_intimate(items):
            frame:
                xanchor 0.5 xpos (GX_CHOICE_CENTER_X if not office_ui_long_choices(items) else 960) ypos 678
                padding (21, 6)
                background silk("flat", "#FBF7F2E6", 12)
                text "친밀한 장면을 미루는 선택에는 정답이 없어요." size 20 color "#5A4E52"
    else:
        frame:
            xpos 99 ypos 144 xsize 1722 ysize 642 padding (36, 33, 42, 41)
            background silk_surface("panel")
            viewport:
                mousewheel True draggable True arrowkeys True
                scrollbars "vertical"
                vscrollbar_xsize 9 vscrollbar_base_bar Solid("#E1D7CF") vscrollbar_thumb Solid("#B3123F") vscrollbar_unscrollable "hide"
                vbox:
                    xsize 1605 spacing 14
                    for i, item in enumerate(items):
                        use silk_choice_item(item, i, wide=True)

screen silk_title_item(label, caption, target, item_id=None, focus_first=False, i=0):
    button:
        at ((silk_menu_in(i), silk_title_hover) if silk_motion_on() else (silk_still,))
        style "silk_title_button"
        action target
        alt label
        id item_id
        default_focus focus_first
        hbox:
            spacing 21
            add Solid("#E9C98E") xysize (27, 3) yalign 0.55 at silk_title_mark
            text label style "silk_title_text" yalign 1.0
            text caption style "silk_title_caption" yalign 0.8

# 키 비주얼이 없을 때 쓰는 예전 타이틀(상업용 디자인판). 기본 타이틀은 desktop_title.rpy의 회사 PC 바탕화면.
screen main_menu_silk():
    add "silk ground"
    $ title_art = renpy.loadable("images/cg/title_keyvisual.jpg")
    if title_art:
        add "images/cg/title_keyvisual.jpg" xysize (1920, 1080)
        add "gui/window/title_shade.png" xysize (1920, 1080)
    else:
        add silk("band", size=(1920, 876)) at (silk_band_in if silk_motion_on() else silk_still)
    if silk_motion_on():
        add "silk title dots"
    # 로고: gui/custom/title_logo.png
    add Transform(gx("title_logo"), zoom=0.56):
        at ((silk_logo_in, silk_logo_float) if silk_motion_on() else (silk_still,))
        xpos 96 ypos 72
    # 세로 메뉴: 한글 + 영문 캡션, 고른 항목만 금색 막대.
    vbox:
        xpos 135 ypos 525 spacing 0
        use silk_title_item("처음부터 읽기", "New Game", [SetVariable("cream_preview_active", False), SetVariable("cream_preview_mode", None), Start()], "start_button", True, 0)
        use silk_title_item("이어 읽기", "Continue", ShowMenu("load"), None, False, 1)
        use silk_title_item("우리의 기록", "Album", ShowMenu("progression_hub"), None, False, 2)
        use silk_title_item("회상 갤러리", "Gallery", ShowMenu("gallery"), "gallery_button", False, 3)
        use silk_title_item("미니게임", "Mini Games", ShowMenu("minigame_hub"), "minigame_button", False, 4)
        if spring_story_unlocked():
            use silk_title_item("숨은 이야기 · 이듬해 봄", "Secret", Start("spring_story"), "spring_story_button", False, 5)
        use silk_title_item("설정", "Config", ShowMenu("preferences"), None, False, 6)
        if not renpy.variant("web"):
            use silk_title_item("종료", "Exit", Quit(confirm=False), None, False, 7)
    text ("VER " + config.version.split("-")[0]) xpos 135 ypos 1035 size 18 color "#FFF8F280" kerning 1.8
    hbox:
        xanchor 1.0 xpos 1869 ypos 1020 spacing 9
        textbutton "크레딧" id "credits_button" action ShowMenu("silk_credits") style "silk_title_small"
    # 개발 중 확인용 진입점. 배포판(개발자 모드 꺼짐)에서는 보이지 않는다.
    default show_preview_links = False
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

# 빠른 메뉴 한 칸: gui/custom/icon_*.png. 글자 대신 아이콘을 보이고, 이름은 alt와 말풍선(tooltip)으로 둔다.
screen silk_quick_item(label, icon, target, ring=False, size=44):
    button:
        at ((silk_quick_hover, silk_phone_ring) if (ring and silk_motion_on()) else ((silk_quick_hover if silk_motion_on() else silk_still),))
        style "silk_quick_button"
        xysize (size + 6, size + 6)
        action target
        alt label
        tooltip label
        add gx_icon(GX_QUICK_ICON[icon], size) align (0.5, 0.5)

screen silk_quick_tip(xright, ytop):
    $ tip = GetTooltip("quick_menu")
    if tip:
        frame:
            xanchor 1.0 xpos xright ypos ytop
            padding (14, 4, 14, 6)
            background silk("flat", "#2A2F3AE6", 12)
            text tip size 20 color "#FFFFFF" outlines []

screen quick_menu():
    zorder 100
    if not main_menu and not cream_menu_open() and not pc_choice_open() and not renpy.get_screen("office_phone") and not renpy.get_screen("office_phone_archive"):
        if not event_cut_active and not dialogue_cg_mode:
            # 아이콘이 작고 흐려 알아보기 어려워서 44px → 52px로 키우고 바탕을 더 짙게 깐다.
            frame:
                xanchor 1.0 xpos 1764 ypos 1026
                padding (14, 1, 14, 1)
                # 목업 스타일: 대화창과 같은 아이보리 판 + 가는 선(그림자 없이).
                background gx_soft(GX_IVORY, 0.9, GX_WARM_LINE, 1.5, r=28, shadow=False)
                hbox:
                    spacing 6
                    use silk_quick_item("되돌리기", "rollback", Rollback(), size=52)
                    use silk_quick_item("기록", "history", ShowMenu("history"), size=52)
                    use silk_quick_item("자동", "auto", Preference("auto-forward", "toggle"), size=52)
                    use silk_quick_item("스킵", "skip", Skip(), size=52)
                    use silk_quick_item("저장", "save", ShowMenu("save"), size=52)
                    use silk_quick_item("불러오기", "load", ShowMenu("load"), size=52)
                    use silk_quick_item("퀵저장", "qsave", QuickSave(), size=52)
                    use silk_quick_item("퀵로드", "qload", QuickLoad(confirm=True), size=52)
                    use silk_quick_item("기록함", "album", ShowMenu("progression_hub"), size=52)
                    use silk_quick_item("설정", "prefs", ShowMenu("preferences"), size=52)
                    use silk_quick_item("메뉴", "menu", MainMenu(confirm=True), size=52)
            use silk_quick_tip(1764, 974)
            # 휴대폰(메신저): icon_phone_unread. 읽지 않은 메시지가 없으면 빨간 점을 감춘 판을 쓴다.
            button:
                id "phone_open_button"
                at ((silk_quick_hover, silk_phone_ring) if (silk_phone_has_unread() and silk_motion_on()) else ((silk_quick_hover if silk_motion_on() else silk_still),))
                xanchor 1.0 xpos 1880 ypos 38 xysize (92, 92) padding (0, 0)
                background None
                hover_background None
                action Show("office_phone_archive")
                alt "메신저"
                add Transform((gx("icon_phone_unread") if silk_phone_has_unread() else gx_phone_icon_read), xysize=(92, 92), fit="contain") align (0.5, 0.5)
        else:
            frame:
                xpos 1060 ypos 140
                padding (14, 3, 14, 3)
                background silk("flat", "#2A2F3AAA", 26)
                hbox:
                    spacing 2
                    use silk_quick_item("되돌리기", "rollback", Rollback(), size=40)
                    use silk_quick_item("기록", "history", ShowMenu("history"), size=40)
                    use silk_quick_item("저장", "save", ShowMenu("save"), size=40)
                    use silk_quick_item("불러오기", "load", ShowMenu("load"), size=40)
                    use silk_quick_item("설정", "prefs", ShowMenu("preferences"), size=40)
            use silk_quick_tip(1660, 206)

screen cream_preview_controls():
    hbox:
        xpos 48 ypos 168 spacing 9
        textbutton "낮" id "preview_day" action Jump("cream_preview_day") style "silk_small_button"
        textbutton "밤" id "preview_night" action Jump("cream_preview_night") style "silk_small_button"
        textbutton "선택지" id "preview_choices" action Jump("cream_preview_choices") style "silk_small_button"
        textbutton "처음" id "preview_exit" action MainMenu(confirm=False) style "silk_small_button"

init python:
    config.overlay_screens.append("cream_stage")
    config.overlay_screens.append("story_header")
    config.overlay_screens.append("quick_menu")

screen silk_menu_title(title, caption):
    hbox:
        spacing 18
        text title font "fonts/Jua-Regular.ttf" size 60 color "#2B2F38" yalign 1.0
        text caption font "fonts/PlayfairDisplay-Italic.ttf" size 30 color "#8A8F9A" yalign 0.8

# 메뉴 뒤에는 직전 게임 화면을 흐리게 깐다. 타이틀에서 열면 실크 바탕.
screen silk_menu_backdrop():
    if main_menu:
        add "silk ground"
    else:
        add Solid("#E7DFD8")
        add Transform(FileCurrentScreenshot(), xysize=(1920, 1080), fit="cover", blur=15)
        add Solid("#3B0B2259")

# 설정 슬라이더: C 묶음 gui_slider_track·gui_slider_knob(채운 쪽은 분홍).
style silk_pref_bar is bar:
    ysize 39
    left_bar Fixed(Transform(gx_slider_fill, ysize=24, yalign=0.5))
    right_bar Fixed(Transform(gx_slider_track, ysize=24, yalign=0.5))
    thumb gx_slider_thumb
    thumb_offset 23
    left_gutter 20
    right_gutter 20
style silk_tab_button is button:
    background None
    hover_background gx_pill_hover
    selected_background gx_filter_on
    xsize 285 ysize 78 padding (33, 0, 33, 8)
style silk_tab_button_text is default:
    font "fonts/Jua-Regular.ttf"
    size 32
    color "#2B2F38"
    hover_color "#C2416A"
    selected_color "#FFFDFB"
    yalign 0.5
    outlines []
# 켜기·끄기 스위치: C 묶음 gui_toggle_on·gui_toggle_off(켜면 손잡이가 오른쪽, 분홍).
style silk_switch_button is button:
    background Transform(gx_toggle_off, zoom=GX_TOGGLE_ZOOM)
    selected_background Transform(gx_toggle_on, zoom=GX_TOGGLE_ZOOM)
    xysize (90, 53) padding (0, 0)

screen silk_pref_slider(label, value, speaker=False):
    vbox:
        spacing 12
        text label size 29 color "#3B0B22"
        hbox:
            spacing 10
            if speaker:
                add Transform(gx_slider_low, zoom=1.3) yalign 0.5
            bar value value xsize (850 if speaker else 930) style "silk_pref_bar" yalign 0.5
            if speaker:
                add Transform(gx_slider_high, zoom=1.3) yalign 0.5

screen silk_pref_switch(label, note, action, on):
    hbox:
        xsize 930
        vbox:
            spacing 5 xsize 810
            text label size 29 color "#3B0B22"
            if note:
                text note size 21 color "#6E4553"
        button:
            style "silk_switch_button"
            yalign 0.5
            action action
            selected on
            alt label

screen preferences():
    tag menu
    default tab = "screen"
    use silk_menu_backdrop
    frame:
        at (silk_menu_panel if silk_motion_on() else silk_still)
        xalign 0.5 yalign 0.5 xsize 1569 ysize 909 padding (0, 0, 9, 11)
        background silk_surface("panel")
        hbox:
            frame:
                xsize 369 ysize 894 padding (39, 45, 33, 39)
                background silk("flat", "#F4EFEA", 22)
                vbox:
                    spacing 12
                    use silk_menu_title("설정", "Config")
                    null height 21
                    for key, label in (("screen", "화면"), ("text", "글자"), ("sound", "소리"), ("motion", "연출")):
                        textbutton label action SetScreenVariable("tab", key) selected (tab == key) style "silk_tab_button" id ("pref_tab_" + key)
                vbox:
                    yalign 1.0 spacing 12
                    textbutton "돌아가기" action Return() style "silk_small_button"
                    if not main_menu:
                        textbutton "처음 화면" action MainMenu(confirm=True) style "silk_small_button"
            add Solid("#E3DAD2") xsize 2 ysize 894
            frame:
                xsize 1185 ysize 894 padding (84, 69, 75, 60)
                background None
                vbox:
                    spacing 42
                    if tab == "screen":
                        text "화면 모드" size 29 color "#3B0B22"
                        hbox:
                            spacing 15
                            textbutton "창모드" action Preference("display", "window") text_size 29
                            textbutton "전체화면" action Preference("display", "fullscreen") text_size 29
                        text "전체화면은 F11 키로도 바꿀 수 있어요." size 21 color "#6E4553"
                    elif tab == "text":
                        use silk_pref_slider("글자 표시 속도", Preference("text speed"))
                        use silk_pref_slider("자동 진행 대기 시간", Preference("auto-forward time"))
                        use silk_pref_switch("글자 즉시 표시", "대사를 한 번에 보여 줍니다.", Preference("text speed", 0), preferences.text_cps == 0)
                        use silk_pref_switch("읽은 대사만 스킵", "처음 보는 대사에서는 스킵이 멈춥니다.", Preference("skip", "toggle"), not preferences.skip_unseen)
                    elif tab == "sound":
                        if config.has_music:
                            use silk_pref_slider("배경 음악", Preference("music volume"), speaker=True)
                        if config.has_sound:
                            use silk_pref_slider("효과음", Preference("sound volume"), speaker=True)
                        if config.has_voice:
                            use silk_pref_slider("음성", Preference("voice volume"), speaker=True)
                        use silk_pref_switch("전체 소리 끄기", None, Preference("all mute", "toggle"), preferences.get_mute("music") and preferences.get_mute("sfx"))
                    else:
                        use silk_pref_switch("화면 움직임 효과", "장 제목 카드, 버튼 움직임, 하트 같은 연출", ToggleField(persistent, "silk_motion", True, False), silk_motion_on())
                        use silk_pref_switch("메신저 입력 중 연출", "상대가 입력하는 동안 잠깐 기다립니다.", ToggleField(persistent, "phone_typing_enabled"), bool(persistent.phone_typing_enabled))
                        text "호감도는 함께 겪은 관계의 진전을 보여 줍니다.\n취향에 정답은 없고, 선택에 따라 반응과 기억이 달라집니다." size 23 color "#6E4553" line_spacing 6 xmaximum 930

# 저장·불러오기: 장면 썸네일이 보이는 3×2 카드, 쪽 넘김, 자동·퀵 저장 칸.
# 1쪽의 칸 이름은 예전과 같은 "1"~"6"이라 이전 저장도 그대로 보인다.

define config.thumbnail_width = 576
define config.thumbnail_height = 324
define SILK_FILE_PAGES = 6
define SILK_FILE_COLS = 3
define SILK_FILE_ROWS = 2

init 8 python:
    def silk_save_name():
        # 저장 칸에 보일 한 줄: '장 제목 · 장소'
        st = renpy.store
        chapter = getattr(st, "chapter", "") or ""
        place = (getattr(st, "location", "") or "").rpartition("·")[2].strip()
        st.save_name = " · ".join(x for x in (chapter, place) if x)

    config.start_interact_callbacks.append(silk_save_name)

transform silk_slot_in(i=0):
    on show:
        alpha 0.0 yoffset 15
        pause (0.04 * i)
        easein 0.24 alpha 1.0 yoffset 0

# 저장 칸: C 묶음 gui_save_card + 화면 칸 SVG(450×286). 화면 칸에 썸네일, 오른쪽에 번호·쪽·시간·장소, 아래에 저장 이름.
# 저장·불러오기(목업 04_save_load_menu): 아이보리 판 + 가로형 흰 카드(왼쪽 장면 사진, 오른쪽 정보).
# 빈 칸은 점선 테두리에 "+ 빈 칸". 칸·쪽 버튼 id(file_slot_*, file_page_*)와 동작은 그대로 둔다.
style silk_slot_button is button:
    background gx_slot_card
    hover_background gx_slot_card_hover
    insensitive_background Transform(gx_slot_card, alpha=0.6)
    padding (0, 0, 0, 0)
    xysize GX_SLOT_SIZE
style gx_slot_empty_button is silk_slot_button:
    background gx_slot_empty
    hover_background gx_slot_empty_hover
    insensitive_background gx_slot_empty
style silk_page_button is button:
    background gx_pill
    hover_background gx_pill_hover
    selected_background gx_pill_on
    selected_hover_background gx_pill_on
    padding (14, 6, 14, 8)
    xminimum 52 yminimum 52
style silk_page_button_text is button_text:
    font "fonts/Pretendard-Regular.otf"
    size 22
    color "#3B3F48"
    hover_color "#C2416A"
    selected_color "#FFFFFF"
    xalign 0.5 yalign 0.5
    outlines []
style gx_menutab_button is button:
    background None
    hover_background gx_pill_hover
    selected_background gx_menutab_on
    selected_hover_background gx_menutab_on
    padding (22, 8, 22, 10)
style gx_menutab_button_text is button_text:
    font "fonts/Pretendard-Regular.otf"
    size 22
    color "#3B3F48"
    hover_color "#C2416A"
    selected_color "#C2416A"
    outlines []
style gx_back_button is button:
    background gx_pill
    hover_background gx_pill_hover
    padding (54, 10, 26, 12)
style gx_back_button_text is button_text:
    font "fonts/Pretendard-Regular.otf"
    size 22
    color "#3B3F48"
    hover_color "#C2416A"
    outlines []

# 메뉴 화면 오른쪽 위 탭 줄: 저장 · 불러오기 · 설정 · 대화 기록 · 우리의 기록. 타이틀에서 열면 불러오기·설정만.
screen gx_menu_tabs(active):
    frame:
        xalign 1.0 yalign 0.0
        padding (6, 6)
        background gx_tabbar
        hbox:
            spacing 4
            if not main_menu:
                textbutton "저장" action ShowMenu("save") selected (active == "save") style "gx_menutab_button" id "gx_tab_save"
            textbutton "불러오기" action ShowMenu("load") selected (active == "load") style "gx_menutab_button" id "gx_tab_load"
            textbutton "설정" action ShowMenu("preferences") selected (active == "preferences") style "gx_menutab_button" id "gx_tab_prefs"
            if not main_menu:
                textbutton "대화 기록" action ShowMenu("history") selected (active == "history") style "gx_menutab_button" id "gx_tab_history"
                textbutton "우리의 기록" action ShowMenu("progression_hub") selected (active == "progression_hub") style "gx_menutab_button" id "gx_tab_records"

screen gx_back_button(action):
    textbutton "돌아가기":
        style "gx_back_button"
        action action
        foreground Transform(silk("icon", "rollback", "#3B3F48", size=(22, 22)), xpos=22, yalign=0.5)
        hover_foreground Transform(silk("icon", "rollback", "#C2416A", size=(22, 22)), xpos=22, yalign=0.5)

screen file_slots(mode):
    $ page = FileCurrentPage()
    if (page in ("auto", "quick") and mode == "save") or (page not in ("auto", "quick") and not (page.isdigit() and 1 <= int(page) <= SILK_FILE_PAGES)):
        $ page = "1"
    use silk_menu_backdrop
    fixed:
        at (silk_menu_panel if silk_motion_on() else silk_still)
        xalign 0.5 yalign 0.5 xysize (1728, 900)
        add gx_menu_panel
        frame:
            background None
            xfill True yfill True padding (58, 40, 58, 36)
            # 머리: 제목 + 안내(왼쪽), 탭 줄(오른쪽)
            fixed:
                ysize 110
                vbox:
                    spacing 4
                    hbox:
                        spacing 14
                        text ("저장" if mode == "save" else "불러오기") font "fonts/Jua-Regular.ttf" size 56 color "#2B2F38" yalign 1.0
                        text ("Save" if mode == "save" else "Load") font "fonts/PlayfairDisplay-Italic.ttf" size 32 color "#8A8F9A" yalign 0.85
                    text ("저장할 칸을 고르세요. 선택과 기억이 함께 저장됩니다." if mode == "save" else "이어서 읽을 장면을 고르세요.") size 22 color "#6F7480"
                use gx_menu_tabs(mode)
            add Solid("#E6DDD5") ypos 124 ysize 2
            # 쪽 버튼: (불러오기면) 자동 · 퀵 | 1~6
            hbox:
                ypos 150 spacing 10
                if mode == "load":
                    textbutton "자동" action FilePage("auto") selected (page == "auto") style "silk_page_button" id "file_page_auto"
                    textbutton "퀵" action FilePage("quick") selected (page == "quick") style "silk_page_button" id "file_page_quick"
                    add Solid("#DCD2C9") xysize (2, 36) yalign 0.5
                for p in range(1, SILK_FILE_PAGES + 1):
                    textbutton str(p) action FilePage(str(p)) selected (page == str(p)) style "silk_page_button" id ("file_page_%d" % p)
            grid SILK_FILE_COLS SILK_FILE_ROWS:
                ypos 232 xspacing 26 yspacing 26
                for i in range(1, SILK_FILE_COLS * SILK_FILE_ROWS + 1):
                    $ slot = str(i)
                    $ pg = page
                    $ filled = FileLoadable(slot, page=pg)
                    button:
                        at (silk_slot_in(i) if silk_motion_on() else silk_still)
                        style ("silk_slot_button" if filled else "gx_slot_empty_button")
                        id ("file_slot_%s_%s" % (pg, slot))
                        action (FileSave(slot, confirm=True, page=pg) if mode == "save" else FileLoad(slot, confirm=True, page=pg))
                        sensitive (mode == "save" or filled)
                        alt ("%s쪽 %s칸" % (pg, slot))
                        $ save_line = FileSaveName(slot, empty="", page=pg)
                        $ save_place = save_line.rpartition(" · ")[2] if save_line else ""
                        $ save_head = save_line.rpartition(" · ")[0] if " · " in save_line else ""
                        fixed:
                            xysize GX_SLOT_SIZE
                            text ("%02d" % int(slot)) xanchor 1.0 xpos 494 ypos 14 font "fonts/PlayfairDisplay-Italic.ttf" size 38 color ("#C2416A" if filled else "#C9BFB7")
                            if filled:
                                # 장면 사진은 화면 비율(16:9) 그대로 줄인다.
                                add Solid("#E3DAD2") xpos 21 ypos 31 xysize (274, 155)
                                add FileScreenshot(slot, page=pg) xpos 22 ypos 32 xysize (272, 153)
                                text ("자동 저장" if page == "auto" else ("퀵 저장" if page == "quick" else "%s쪽" % pg)) xpos 314 ypos 62 size 18 color "#2B2F38"
                                text FileTime(slot, page=pg, format="%m월 %d일 %H:%M", empty="") xpos 314 ypos 90 size 19 color "#5A5F6B"
                                text ((save_place or save_line) if len(save_place or save_line) <= 8 else (save_place or save_line)[:7] + "…") xpos 314 ypos 120 size 23 color "#2B2F38"
                                text (save_head if len(save_head) <= 12 else save_head[:11] + "…") xpos 314 ypos 156 size 16 color "#7A808C" xmaximum 190
                            else:
                                text "+" xalign 0.5 ypos 54 size 48 color "#B9AFA7"
                                text "빈 칸" xalign 0.5 ypos 118 size 22 color "#8A8F9A"
            add Solid("#E6DDD5") ypos 734 ysize 2
            hbox:
                xalign 1.0 yalign 1.0
                use gx_back_button(Return())

screen save():
    tag menu
    use file_slots("save")
screen load():
    tag menu
    use file_slots("load")

screen history():
    tag menu
    use silk_menu_backdrop
    frame:
        at (silk_menu_panel if silk_motion_on() else silk_still)
        xpos 72 ypos 39 xsize 1782 ysize 1005 padding (45, 33, 51, 41)
        background silk_surface("panel")
        vbox:
            spacing 23
            use silk_menu_title("대화 기록", "Log")
            viewport:
                id "history_viewport"
                xsize 1686 ysize 735
                mousewheel True draggable True
                scrollbars "vertical"
                vscrollbar_xsize 8
                vscrollbar_base_bar Solid("#EFE8E2")
                vscrollbar_thumb Solid("#D98896")
                yinitial 1.0
                vbox:
                    xsize 1605 spacing 21
                    for entry in _history_list:
                        if entry.who:
                            text entry.who size 29 color cream_speaker_color(entry.who, history=True)
                        text entry.what size 36 substitute False language "korean-with-spaces"
            textbutton "돌아가기" action Return()

# 확인 팝업: C 묶음 gui_confirm_modal 틀과 버튼(예: 어두운 판, 아니요: 외곽선).
style gx_modal_yes_button is button:
    background gx_modal_yes
    hover_background gx_modal_yes_hover
    padding (48, 14, 48, 18)
    xminimum 270
style gx_modal_yes_button_text is button_text:
    size 32
    color "#FFFFFF"
    hover_color "#FFFFFF"
    xalign 0.5
style gx_modal_no_button is button:
    background gx_modal_no
    hover_background gx_modal_no_hover
    padding (48, 14, 48, 18)
    xminimum 270
style gx_modal_no_button_text is button_text:
    size 32
    color "#2B2F38"
    hover_color "#8E1C3D"
    xalign 0.5

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    add Solid("#1B0F1499")
    frame:
        xalign 0.5 yalign 0.5 xsize 1020 padding (78, 66, 78, 66)
        background gx_modal_frame
        vbox:
            xfill True
            spacing 48
            text message size 36 color "#2B2F38" xalign 0.5 text_align 0.5 xmaximum 860
            hbox:
                xalign 0.5 spacing 30
                textbutton "예" action yes_action style "gx_modal_yes_button"
                textbutton "아니요" action no_action style "gx_modal_no_button"

translate None strings:
    old "Are you sure?"
    new "계속할까요?"
    old "Are you sure you want to overwrite your save?"
    new "이 저장 슬롯을 덮어쓸까요?"
    old "Loading will lose unsaved progress.\nAre you sure you want to do this?"
    new "저장하지 않은 진행은 사라집니다. 불러올까요?"
    old "Are you sure you want to return to the main menu?\nThis will lose unsaved progress."
    new "저장하지 않은 진행을 마치고 처음 화면으로 돌아갈까요?"
