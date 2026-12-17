# Visual tokens for the 1920 × 1080 Ren'Py canvas initialized in options.rpy (2026-12-03: 1280 × 720에서 1.5배).
define badge_ink = "#352b2b"
define badge_accent = "#69424b"
define badge_paper = "#f0ebe2"
define badge_rail = "#e5dcd1"
define badge_rule = "#E3DAD2"
define badge_muted = "#625252"
define badge_focus = "#e9d8d5"
define badge_font = "fonts/Pretendard-Regular.otf"

style badge_text is default:
    font badge_font
    size 30
    color badge_ink
style badge_button is button:
    background None
    hover_background gx_pill_hover
    selected_background gx_menutab_on
    selected_hover_background gx_menutab_on
    insensitive_background None
    padding (18, 14)
    yminimum 63
    keyboard_focus True
style badge_button_text is badge_text:
    size 27
    hover_color badge_accent
    selected_color badge_accent
    insensitive_color "#766663"
style badge_primary_button is badge_button:
    background gx_filter_on
    hover_background gx_soft("#C94A61", 1.0, None, 1.5, r=40, shadow=False)
style badge_primary_button_text is badge_button_text:
    color "#ffffff"
    hover_color "#ffffff"
# 거르개 알약(목업 05): 흰 알약 + 가는 선, 고른 것은 장미색 면 + 흰 글자.
style badge_tab_button is badge_button:
    background gx_pill
    hover_background gx_pill_hover
    selected_background gx_filter_on
    selected_hover_background gx_filter_on
    padding (27, 12, 27, 15)
    yminimum 63
style badge_tab_button_text is badge_button_text:
    hover_color "#C2416A"
    selected_color "#FFFFFF"
    selected_hover_color "#FFFFFF"
style badge_segment_button is badge_button:
    background Solid(badge_rail)
    selected_background Solid(badge_accent)
    selected_hover_background Solid("#4c3039")
    padding (17, 12)
    yminimum 57
style badge_segment_button_text is badge_button_text:
    size 26
    selected_color "#ffffff"
    selected_hover_color "#ffffff"
style badge_scroll is vscrollbar:
    xsize 8
    base_bar Solid("#EFE8E2")
    thumb Solid("#D98896")
    unscrollable "hide"
style badge_slider is bar:
    xsize 323
    ysize 33
    left_bar Solid(badge_accent, ysize=5)
    right_bar Solid("#b8a6a1", ysize=5)
    thumb Solid(badge_accent, xysize=(11, 27))
    hover_thumb Solid("#4c3039", xysize=(14, 30))
    thumb_align 0.5
    thumb_offset 5
    bar_resizing True

screen badge_shell(active, heading, subtitle=""):
    # 목업 05: 아이보리 바탕 + 위쪽 밝은 띠(아래 가는 선). 왼쪽 단(제목·목록)과 오른쪽 단을 세로 선으로 나눈다.
    add Solid("#F6F1EC")
    add Solid("#FBF7F2") xysize (600, 1080)
    add Solid("#FBF7F2") xysize (1920, 132)
    add Solid("#E3DAD2") ypos 130 xysize (1920, 2)
    add Solid("#E3DAD2") xpos 598 ypos 132 xysize (2, 948)
    hbox:
        xpos 60 ypos 38
        use gx_back_button(Return())
    hbox:
        xalign 0.94 ypos 38 spacing 10
        textbutton "설정" action ShowMenu("preferences") selected active == "preferences" style "afterwork_page_tab"
        textbutton "우리의 기록" action ShowMenu("progression_hub") selected active == "progression_hub" style "afterwork_page_tab"
        if not main_menu:
            textbutton "대화 기록" action ShowMenu("history") selected active == "history" style "afterwork_page_tab"
        textbutton "저장·불러오기":
            action ShowMenu("load" if main_menu else "save")
            selected active in ("save", "load")
            style "afterwork_page_tab"
    vbox:
        xpos 60 ypos 180 spacing 6
        at (silk_header_in(-60) if silk_motion_on() else silk_still)
        text heading size 62 font silk_title_font(heading) color "#2B2F38"
        if subtitle:
            text subtitle font "fonts/Pretendard-Regular.otf" size 17 kerning 1.2 color "#8A8F9A"

screen badge_setting_row(label):
    fixed:
        xysize (1179, 92)
        add Solid(badge_rule) ypos 90 xysize (1179, 2)
        text label style "badge_text" yalign 0.5
        hbox:
            xalign 1.0 yalign 0.5 spacing 9
            transclude

style afterwork_title_button is button:
    xsize 342
    yminimum 77
    padding (18, 15)
    background Solid("#46383b")
    hover_background Solid("#e7d6c6")
    insensitive_background None
    keyboard_focus True
style afterwork_title_button_text is button_text:
    size 33
    color "#f5ede2"
    hover_color "#302428"
    insensitive_color "#b3a2a3"
style afterwork_title_link is button:
    xsize 342
    yminimum 54
    padding (18, 11)
    background None
    hover_background Solid("#46383b")
    keyboard_focus True
style afterwork_title_link_text is button_text:
    size 27
    color "#dfd1c8"
    hover_color "#ffffff"

# 위쪽 탭 줄(목업 05): 글자만, 고른 탭은 연분홍 알약 + 장미색 글자.
style afterwork_page_tab is badge_button:
    background None
    hover_background gx_pill_hover
    selected_background gx_menutab_on
    selected_hover_background gx_menutab_on
    padding (26, 10, 26, 12)
    yminimum 56
style afterwork_page_tab_text is badge_button_text:
    font "fonts/Pretendard-Regular.otf"
    size 25
    color "#3B3F48"
    hover_color "#C2416A"
    selected_color "#C2416A"
    selected_hover_color "#C2416A"
