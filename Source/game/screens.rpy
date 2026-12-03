define prototype_font = FontGroup().add("DejaVuSans.ttf", 0x0000, 0x04ff).add("DejaVuSans.ttf", 0x2000, 0x206f).add("SourceHanSansLite.ttf", 0x0500, 0x1fff).add("SourceHanSansLite.ttf", 0x2070, 0xffff)

# 화면 모양은 실크와 립스틱(E안)을 따른다. 그리기 도구와 색은 silk_ui.rpy에 있다.
style default:
    font prototype_font
    size 39
    color "#3B0B22"
style button:
    padding (33, 18, 39, 26)
    background silk_surface("button")
    hover_background silk_surface("hover")
    selected_background silk_surface("selected")
    insensitive_background silk_surface("soft")
style button_text:
    color "#3B0B22"
    hover_color "#FFFDFB"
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
            add "heroine stage sprite" xalign 0.5 ypos SPRITE_YPOS at (silk_bust_idle if silk_motion_on() else silk_still)
        elif cream_ria_visible():
            add "ria ui bust" xalign 0.5 ypos 42 at (silk_bust_idle if silk_motion_on() else silk_still)
        elif cream_yujin_visible():
            add "yujin ui bust" xalign 0.5 ypos 75 at (silk_bust_idle if silk_motion_on() else silk_still)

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

screen story_header():
    zorder 10
    if not main_menu and not event_cut_active and not cream_menu_open():
        $ chapter_code, chapter_title = silk_chapter_parts(chapter)
        # 왼쪽 위: 어두운 띠 위에 장 번호(필기체)와 장 제목·장소.
        fixed:
            at (silk_header_in(-60) if silk_motion_on() else silk_still)
            xpos 0 ypos 33 xysize (840, 138)
            add "gui/window/chapter_band.png" xysize (840, 138)
            hbox:
                xpos 54 yalign 0.5 spacing 21
                if chapter_code:
                    text chapter_code font "fonts/Pretendard-Regular.otf" size 45 kerning 2.25 color "#FFFFFF" outlines [(2, "#1E0C1655", 0, 2)] yalign 0.5
                    add Solid("#FFFFFF99") xysize (2, 60) yalign 0.5
                vbox:
                    spacing 3 yalign 0.5
                    text chapter_title font silk_title_font(chapter_title) size 32 color "#FFFFFF" outlines [(2, "#1E0C1655", 0, 2)] xmaximum 570
                    text location size 20 color "#F3E7EA" outlines [(2, "#1E0C1655", 0, 2)] xmaximum 570 kerning 0.75
        # 오른쪽 위: 반투명 알약 안에 마음 하트·이름·관계.
        $ focus = active_route if active_route in affinity else (cream_focus if cream_focus in affinity else "ria")
        $ person_name = {"ria":"강리아", "jihyun":"백지현", "yujin":"차유진", "seoyun":"한서윤"}[focus]
        frame:
            at (silk_header_in(60) if silk_motion_on() else silk_still)
            xanchor 1.0 xpos 1773 ypos 39 xsize 321
            padding (18, 11, 33, 14)
            background silk("flat", "#2A142099", 30)
            hbox:
                spacing 17
                use silk_big_heart(bond_mind(focus), bond_trust_tier(focus))
                vbox:
                    spacing 3 yalign 0.5
                    text person_name font "fonts/Jua-Regular.ttf" size 30 color "#FFFFFF"
                    text relation_stage(focus) size 20 color ("#B8A9AF" if bond_trust_tier(focus) == "low" else "#E9C98E")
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
        textbutton "창 숨기기 · H" action HideInterface() background None hover_background None xanchor 1.0 xpos 1875 ypos 156 text_size 23 text_color "#E8C99A" text_hover_color "#FFFDFB" text_outlines [(2, "#14080E66", 0, 0)]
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
        # 대화 화면(시안 B): 화면 아래 어두운 그라데이션 + 회사 서류 소품(종이 이름표·클립·메모 도장).
        add "gui/window/dialogue_scrim.png" xpos 0 ypos 690 xysize (1920, 390) at (silk_panel_in if silk_motion_on() else silk_still)
        if who:
            hbox:
                at (silk_tag_in if silk_motion_on() else silk_still)
                xpos 207 ypos 792 spacing 24
                # 종이 이름표: 왼쪽에 히로인 색 띠
                fixed:
                    fit_first True
                    frame:
                        padding (69, 9, 33, 12)
                        background silk("flat", "#FFF8F2", 5)
                        hbox:
                            spacing 15
                            text who:
                                id "who"
                                font silk_title_font(who)
                                size 36
                                color "#2A1420"
                                outlines []
                                yalign 1.0
                            if silk_english(who):
                                text silk_english(who) font "fonts/PlayfairDisplay-Italic.ttf" size 23 color "#8E1C3D" outlines [] yalign 0.8
                    add Solid(silk_name_tag_color(who)) xysize (18, 1.0)
                # 금색 테두리 메모 도장(회사 장면 "내부 메모", 그 밖에는 "개인 메모")
                frame:
                    yalign 0.6 padding (14, 3, 14, 5)
                    background silk("outline", "#E9C98E", 3)
                    at Transform(rotate=-4, rotate_pad=False)
                    text dialogue_doc_stamp() size 18 color "#E9C98E" outlines []
            add "gui/window/paperclip.svg" xpos 218 ypos 762 xysize (33, 93) at Transform(rotate=-12, rotate_pad=False)
        window:
            at (silk_panel_in if silk_motion_on() else silk_still)
            id "window"
            xpos 225 ypos 876 xsize 1470 ysize 150
            padding (0, 0, 0, 0)
            background None
            foreground None
            text what:
                id "what"
                font "fonts/Pretendard-Regular.otf"
                size 38
                color "#FFF8F2"
                outlines [(2, "#1E0C1688", 0, 2)]
                xmaximum 1440
                line_spacing 9
                language "korean-with-spaces"
                substitute use_substitution
        # 아래 금색 줄과 회사 표기
        add "gui/window/name_line.png" xpos 225 ypos 1032 xysize (1080, 2) matrixcolor TintMatrix("#E9C98E") alpha 0.65
        text "GY브랜딩 · 연말 피칭 TF" xpos 225 ypos 1046 size 18 color "#FFF8F273" kerning 2.1 outlines []
        if advance:
            add silk("next", "#E9C98E", size=(21, 14)) xpos 1710 ypos 996 at (silk_next_bob if silk_motion_on() else silk_still)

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
        action ([Function(silk_pick, i, n, intimate), item.action] if n else item.action)
        alt item.caption
        # 번호(01·02·03) + 본문. 꼬리표는 줄 오른쪽 끝(글상자 폭 602 기준)에 맞춘다.
        hbox:
            spacing 18
            text ("%02d" % (i + 1)) style "silk_choice_num" yalign 0.5 min_width 60
            text choice_text style "silk_choice_text" language "korean-with-spaces" xmaximum (567 if choice_chip else (1440 if wide else 807)) min_width (567 if choice_chip else 0)
            if choice_sub:
                text choice_sub style "silk_choice_sub" yalign 0.5 xmaximum (1440 - 29 * len(choice_text))
            if choice_chip:
                frame:
                    background None padding (0, 0) xsize 240 yalign 0.5
                    frame:
                        at (silk_chip_glow if silk_motion_on() else silk_still)
                        xalign 1.0
                        padding (20, 8)
                        background silk("flat", "#B3123F", 14)
                        text choice_chip font "fonts/Pretendard-Regular.otf" size 18 color "#FFFDFB" outlines []

screen office_choice_list(items):
    vbox:
        xsize 990 spacing 18
        for i, item in enumerate(items):
            use silk_choice_item(item, i)

screen choice(items, pc=False):
    zorder 30
    # 선택지가 뜨면 무대를 살짝 어둡게 해 줄이 인물 그림과 겹쳐도 또렷하게 읽히게 한다(PC 메신저는 자체 어둡게).
    if not pc:
        add Solid("#180A12") alpha 0.42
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
                xalign 0.5 yanchor 1.0 ypos (669 if silk_has_intimate(items) else 714) xsize 990 spacing 18
                for i, item in enumerate(items):
                    use silk_choice_item(item, i, len(items), silk_has_intimate(items))
        if silk_has_intimate(items):
            frame:
                xalign 0.5 ypos 678
                padding (21, 6)
                background silk("flat", "#FFFDFB", 12)
                text "친밀한 장면을 미루는 선택에는 정답이 없어요." size 20 color "#4A2A36"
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
    # 로고: 영문 필기체 한 줄 + 큰 한글 두 줄 + 부제.
    vbox:
        at ((silk_logo_in, silk_logo_float) if silk_motion_on() else (silk_still,))
        xpos 129 ypos 105 spacing 0
        text "After Work, With You" font "fonts/PlayfairDisplay-Italic.ttf" size 36 color "#E9C98E" xpos 6
        text "퇴근 후{color=#F2C14E},{/color}\n우리":
            font "fonts/Jua-Regular.ttf"
            size 144
            line_spacing -12
            kerning -3
            color "#FFF8F2"
            outlines [(0, "#00000000", 0, 0)]
        text "오후 여섯 시 이후의 이야기" font "fonts/GowunDodum-Regular.ttf" size 24 color "#FFF8F2D8" kerning 2.4 xpos 6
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

screen silk_quick_item(label, icon, target, ring=False):
    button:
        at ((silk_quick_hover, silk_phone_ring) if (ring and silk_motion_on()) else ((silk_quick_hover if silk_motion_on() else silk_still),))
        style "silk_quick_button"
        action target
        alt label
        text label style "silk_quick_text"

screen quick_menu():
    zorder 100
    if not main_menu and not cream_menu_open() and not pc_choice_open() and not renpy.get_screen("office_phone") and not renpy.get_screen("office_phone_archive"):
        if not event_cut_active and not dialogue_cg_mode:
            hbox:
                xanchor 1.0 xpos 1866 ypos 1032 spacing 3
                use silk_quick_item("되돌리기", "rollback", Rollback())
                use silk_quick_item("기록", "history", ShowMenu("history"))
                use silk_quick_item("자동", "auto", Preference("auto-forward", "toggle"))
                use silk_quick_item("스킵", "skip", Skip())
                use silk_quick_item("저장", "save", ShowMenu("save"))
                use silk_quick_item("불러오기", "load", ShowMenu("load"))
                use silk_quick_item("퀵저장", "qsave", QuickSave())
                use silk_quick_item("퀵로드", "qload", QuickLoad(confirm=True))
                use silk_quick_item("기록함", "album", ShowMenu("progression_hub"))
                use silk_quick_item("설정", "prefs", ShowMenu("preferences"))
                use silk_quick_item("메뉴", "menu", MainMenu(confirm=True))
            button:
                id "phone_open_button"
                at ((silk_quick_hover, silk_phone_ring) if (silk_phone_has_unread() and silk_motion_on()) else ((silk_quick_hover if silk_motion_on() else silk_still),))
                xanchor 1.0 xpos 1872 ypos 47 xysize (84, 86) padding (0, 0)
                background silk("pill", "#FFFDFB", "#3B0B22", "#3B0B22", None)
                hover_background silk("pill", "#3B0B22", "#3B0B22", "#B3123F", None)
                action Show("office_phone_archive")
                alt "메신저"
                add silk("icon", "phone", "#3B0B22", size=(36, 36)) xpos 21 ypos 20
                if silk_phone_has_unread():
                    add silk("flat", "#B3123F", 7) xysize (21, 21) xpos 57 ypos 0
        else:
            frame:
                xpos 1125 ypos 27
                padding (18, 3, 24, 3)
                background silk("flat", "#2A1420AA", 22)
                hbox:
                    spacing 0
                    use silk_quick_item("되돌리기", "rollback", Rollback())
                    use silk_quick_item("기록", "history", ShowMenu("history"))
                    use silk_quick_item("저장", "save", ShowMenu("save"))
                    use silk_quick_item("불러오기", "load", ShowMenu("load"))
                    use silk_quick_item("설정", "prefs", ShowMenu("preferences"))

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
        text title font "fonts/Jua-Regular.ttf" size 60 color "#3B0B22" yalign 1.0
        text caption font "fonts/PlayfairDisplay-Italic.ttf" size 30 color "#B3123F" yalign 0.8

# 메뉴 뒤에는 직전 게임 화면을 흐리게 깐다. 타이틀에서 열면 실크 바탕.
screen silk_menu_backdrop():
    if main_menu:
        add "silk ground"
    else:
        add Solid("#E7DFD8")
        add Transform(FileCurrentScreenshot(), xysize=(1920, 1080), fit="cover", blur=15)
        add Solid("#3B0B2259")

style silk_pref_bar is bar:
    ysize 39
    left_bar Fixed(Transform(silk("flat", "#B3123F", 4), ysize=12, yalign=0.5))
    right_bar Fixed(Transform(silk("flat", "#E1D7CF", 4), ysize=12, yalign=0.5))
    thumb silk("pill", "#FFFDFB", "#3B0B22", "#3B0B22", None, 2, 3, size=(39, 41))
    thumb_offset 20
    left_gutter 20
    right_gutter 20
style silk_tab_button is button:
    background None
    hover_background silk("flat", "#EADFE2", 24)
    selected_background silk("pill", "#B3123F", "#3B0B22", "#3B0B22", None, 3, 4)
    xsize 285 ysize 78 padding (33, 0, 33, 8)
style silk_tab_button_text is default:
    font "fonts/Jua-Regular.ttf"
    size 32
    color "#3B0B22"
    selected_color "#FFFDFB"
    yalign 0.5
    outlines []
style silk_switch_button is button:
    background silk("pill", "#FFFDFB", "#3B0B22", None, None, 0, 0)
    selected_background silk("pill", "#B3123F", "#3B0B22", None, None, 0, 0)
    xysize (90, 48) padding (0, 0)

screen silk_pref_slider(label, value):
    vbox:
        spacing 12
        text label size 29 color "#3B0B22"
        bar value value xsize 930 style "silk_pref_bar"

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
            add silk("pill", ("#FFFDFB" if on else "#E1D7CF"), "#3B0B22", None, None, 0, 0, size=(36, 36)) xpos (48 if on else 6) ypos 6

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
                background silk("flat", "#F6F2EE", 22)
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
            add Solid("#3B0B22") xsize 3 ysize 894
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
                            use silk_pref_slider("배경 음악", Preference("music volume"))
                        if config.has_sound:
                            use silk_pref_slider("효과음", Preference("sound volume"))
                        if config.has_voice:
                            use silk_pref_slider("음성", Preference("voice volume"))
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

style silk_slot_button is button:
    background silk_surface("card")
    hover_background silk_surface("card_on")
    # 빈 칸도 저장된 칸과 같은 네모 카드 모양(테두리만 옅게).
    insensitive_background silk_surface("card_empty")
    padding (17, 17, 20, 23)
    xysize (438, 345)
style silk_page_button is silk_small_button:
    selected_background silk_surface("selected")
    xminimum 69
style silk_page_button_text is silk_small_button_text:
    selected_color "#FFFDFB"
    xalign 0.5

screen file_slots(mode):
    $ page = FileCurrentPage()
    if (page in ("auto", "quick") and mode == "save") or (page not in ("auto", "quick") and not (page.isdigit() and 1 <= int(page) <= SILK_FILE_PAGES)):
        $ page = "1"
    use silk_menu_backdrop
    frame:
        at (silk_menu_panel if silk_motion_on() else silk_still)
        xalign 0.5 yalign 0.5 xsize 1515 ysize 990 padding (54, 39, 60, 45)
        background silk_surface("panel")
        vbox:
            spacing 18
            hbox:
                spacing 27
                use silk_menu_title(("저장" if mode == "save" else "불러오기"), ("Save" if mode == "save" else "Load"))
                text ("저장할 칸을 고르세요. 선택과 기억이 함께 저장됩니다." if mode == "save" else "이어서 읽을 장면을 고르세요.") size 26 color "#6E4553" yalign 0.75
            hbox:
                spacing 9
                for p in range(1, SILK_FILE_PAGES + 1):
                    textbutton str(p) action FilePage(str(p)) selected (page == str(p)) style "silk_page_button" id ("file_page_%d" % p)
                null width 21
                if mode == "load":
                    textbutton "자동" action FilePage("auto") selected (page == "auto") style "silk_page_button" id "file_page_auto"
                    textbutton "퀵" action FilePage("quick") selected (page == "quick") style "silk_page_button" id "file_page_quick"
            grid SILK_FILE_COLS SILK_FILE_ROWS:
                spacing 21
                for i in range(1, SILK_FILE_COLS * SILK_FILE_ROWS + 1):
                    $ slot = str(i)
                    $ pg = page
                    $ filled = FileLoadable(slot, page=pg)
                    button:
                        at (silk_slot_in(i) if silk_motion_on() else silk_still)
                        style "silk_slot_button"
                        id ("file_slot_%s_%s" % (pg, slot))
                        action (FileSave(slot, confirm=True, page=pg) if mode == "save" else FileLoad(slot, confirm=True, page=pg))
                        sensitive (mode == "save" or filled)
                        alt ("%s쪽 %s칸" % (pg, slot))
                        vbox:
                            spacing 9
                            fixed:
                                xysize (405, 228)
                                add Solid("#E7DFD8")
                                if filled:
                                    add FileScreenshot(slot, page=pg) xysize (405, 228) fit "contain" xalign 0.5 yalign 0.5
                                else:
                                    text "비어 있음" size 26 color "#A3959B" xalign 0.5 yalign 0.5
                            hbox:
                                spacing 12
                                text (("자동 " if page == "auto" else ("퀵 " if page == "quick" else "")) + slot) font "fonts/Jua-Regular.ttf" size 27 color "#B3123F"
                                text FileTime(slot, page=pg, format="%m월 %d일 %H:%M", empty="") size 21 color "#6E4553" yalign 0.8
                            $ save_line = FileSaveName(slot, empty="", page=pg)
                            text (save_line if len(save_line) <= 24 else save_line[:23] + "…") size 21 color "#3B0B22" xmaximum 405
        hbox:
            yalign 1.0 xalign 1.0 spacing 15
            textbutton "돌아가기" action Return() style "silk_small_button"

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
                vscrollbar_xsize 18
                vscrollbar_base_bar Solid("#E1D7CF")
                vscrollbar_thumb Solid("#B3123F")
                yinitial 1.0
                vbox:
                    xsize 1605 spacing 21
                    for entry in _history_list:
                        if entry.who:
                            text entry.who size 29 color cream_speaker_color(entry.who, history=True)
                        text entry.what size 36 substitute False language "korean-with-spaces"
            textbutton "돌아가기" action Return()

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    add Solid("#1B0F1499")
    frame:
        xalign 0.5 yalign 0.5 xsize 1206 padding (53, 45, 59, 53)
        background silk_surface("panel")
        vbox:
            spacing 36
            text message size 39
            hbox:
                spacing 38
                textbutton "예" action yes_action
                textbutton "아니요" action no_action

translate None strings:
    old "Are you sure?"
    new "계속할까요?"
    old "Are you sure you want to overwrite your save?"
    new "이 저장 슬롯을 덮어쓸까요?"
    old "Loading will lose unsaved progress.\nAre you sure you want to do this?"
    new "저장하지 않은 진행은 사라집니다. 불러올까요?"
    old "Are you sure you want to return to the main menu?\nThis will lose unsaved progress."
    new "저장하지 않은 진행을 마치고 처음 화면으로 돌아갈까요?"
