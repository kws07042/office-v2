# 실크 UI 움직임 3차: 장소 전환, 엔딩 카드, 크레딧, 선택 피드백, 갤러리 반짝임.
# 모두 '화면 움직임 효과' 설정을 따른다(크레딧 화면 자체는 설정과 무관하게 볼 수 있다).

default silk_last_location = None
default silk_last_ending = ""

init -7 python:
    SILK_ENDINGS = {
        "ria_good": ("강리아", "같이 쉬는 사람"),
        "jihyun_good": ("백지현", "책임을 나누는 사람"),
        "yujin_good": ("차유진", "제 이름으로, 우리 마음으로"),
        "seoyun_good": ("한서윤", "함께 고르는 다음"),
        "colleague": ("동료 결말", "좋은 동료로, 우리"),
        "ria_relationship_closed": ("강리아", "서로의 자리로"),
        "jihyun_relationship_closed": ("백지현", "서로의 자리로"),
        "yujin_relationship_closed": ("차유진", "서로의 자리로"),
        "seoyun_relationship_closed": ("한서윤", "서로의 자리로"),
    }
    SILK_QUIET_PLACES = ("메시지", "연락", "각자의")

init 7 python:
    def silk_scene_check():
        st = renpy.store
        if st.main_menu or getattr(st, "event_cut_active", False):
            return
        place = getattr(st, "location", "") or ""
        ending = getattr(st, "ending", "") or ""
        motion = silk_cards_on() and not renpy.is_skipping()
        # 좋은 결말의 엔딩 카드는 크리스마스 장면(X01)이 끝난 뒤에 띄운다.
        route = ending[:-5] if ending.endswith("_good") else ""
        mem = getattr(st, "memory", {}) or {}
        waiting_xmas = bool(route) and not mem.get(route + "_x01_done")
        if ending != st.silk_last_ending and not waiting_xmas and not (ending in SILK_ENDINGS and silk_overlay_busy()):
            st.silk_last_ending = ending
            if ending in SILK_ENDINGS:
                silk_sfx("ending")
            if motion and ending in SILK_ENDINGS:
                who, title = SILK_ENDINGS[ending]
                renpy.show_screen("silk_ending_card", who=who, title=title, good=ending.endswith("_good"), true_end=(mem.get(route + "_x01") == "night"), normal_end=(mem.get(route + "_x01") == "evening"), _tag="silk_ending_card")
        if place != st.silk_last_location:
            first = st.silk_last_location is None
            st.silk_last_location = place
            if motion and not first and not any(w in place for w in SILK_QUIET_PLACES) and not renpy.get_screen("silk_chapter_card") and not silk_overlay_busy():
                renpy.show_screen("silk_location_sweep", _tag="silk_location_sweep")

    config.start_interact_callbacks.append(silk_scene_check)

    def silk_pick():
        if not silk_motion_on():
            return
        # 줄바꿈·스크롤이 있어도 선택한 버튼의 실제 위치에 맞춘다.
        rect = renpy.focus_coordinates()
        if None not in rect and rect[2] > 0 and rect[3] > 0:
            renpy.show_screen("silk_pick_flash", rect=tuple(map(int, rect)), _tag="silk_pick_flash")

# ── 장소 전환: 무대 위로 얇은 실크 커튼이 스친다 ──────────────────
transform silk_sweep:
    xoffset -2250 alpha 0.0
    linear 0.08 alpha 1.0
    ease 0.55 xoffset 2250
    linear 0.05 alpha 0.0

screen silk_location_sweep():
    zorder 34
    timer 0.75 action Hide("silk_location_sweep")
    add Solid("#B3123F33") xsize 780 ysize 765 at silk_sweep
    add Solid("#FFFDFB55") xsize 135 ysize 765 xpos 705 at silk_sweep

# ── 선택한 줄이 한 번 반짝인다 ─────────────────────────────────
transform silk_pick_glow:
    alpha 0.0
    easein 0.06 alpha 0.35
    easeout 0.22 alpha 0.0

screen silk_pick_flash(rect):
    zorder 31
    timer 0.29 action Hide("silk_pick_flash")
    add silk("flat", "#FFFDFB", 20) pos (rect[0], rect[1]) xysize (rect[2], rect[3]) at silk_pick_glow

# ── 엔딩 카드 ─────────────────────────────────────────────────
transform silk_end_veil:
    alpha 0.0
    easein 0.5 alpha 1.0
    pause 4.2
    easeout 0.6 alpha 0.0

transform silk_end_word:
    alpha 0.0 zoom 1.25
    pause 0.35
    easein 0.7 alpha 1.0 zoom 1.0
    pause 3.4
    easeout 0.6 alpha 0.0

transform silk_end_line(delay=0.0):
    alpha 0.0 yoffset 24
    pause (0.9 + delay)
    easein 0.5 alpha 1.0 yoffset 0
    pause (2.7 - delay)
    easeout 0.6 alpha 0.0

transform silk_end_rule:
    xzoom 0.0 alpha 1.0
    pause 0.8
    easein 0.6 xzoom 1.0
    pause 3.0
    easeout 0.6 alpha 0.0

screen silk_ending_card(who, title, good, true_end=False, normal_end=False):
    zorder 36
    timer 5.4 action Hide("silk_ending_card")
    add Solid("#3B0B22d9") at silk_end_veil
    if good:
        add "silk title hearts" at silk_end_veil
    text ("True End" if true_end else ("Normal End" if normal_end else ("The End" if good else "Another Day"))) font "fonts/PlayfairDisplay-Italic.ttf" size 138 color "#FFFDFB" xalign 0.5 ypos 285 at silk_end_word
    add Solid("#B3123F") xysize (540, 5) xalign 0.5 ypos 474 at silk_end_rule
    text who font "fonts/Jua-Regular.ttf" size 45 color "#F3E7EA" xalign 0.5 ypos 507 at silk_end_line(0.0)
    text title font silk_title_font(title) size 66 color "#FFFDFB" xalign 0.5 ypos 576 at silk_end_line(0.2)

# ── 크레딧 ────────────────────────────────────────────────────
define silk_credits_rows = [
    ("title", "퇴근 후, 우리"),
    ("sub", "After Work, With You"),
    ("gap", ""),
    ("head", "기획 · 시나리오"),
    ("name", "퇴근 후, 우리 제작팀"),
    ("gap", ""),
    ("head", "캐릭터 · 원화"),
    ("name", "퇴근 후, 우리 제작팀"),
    ("gap", ""),
    ("head", "UI · 연출 · 프로그래밍"),
    ("name", "퇴근 후, 우리 제작팀"),
    ("gap", ""),
    ("head", "엔진"),
    ("name", "Ren'Py Visual Novel Engine"),
    ("gap", ""),
    ("head", "글꼴"),
    ("name", "Pretendard · Gowun Dodum · Jua · Playfair Display (SIL OFL 1.1)"),
    ("gap", ""),
    ("gap", ""),
    ("head", "강리아 · 백지현 · 차유진 · 한서윤"),
    ("name", "그리고 퇴근길을 함께해 준 당신에게"),
    ("gap", ""),
    ("sub", "Thank you for playing"),
]

transform silk_credits_roll:
    yoffset 1140
    linear 26.0 yoffset -1650

screen silk_credits():
    tag menu
    modal True
    add "silk ground"
    add "silk title dots"
    key "game_menu" action Return()
    key "dismiss" action Return()
    vbox:
        xalign 0.5 spacing 21
        at silk_credits_roll
        for kind, value in silk_credits_rows:
            if kind == "title":
                text value font "fonts/Jua-Regular.ttf" size 96 color "#3B0B22" xalign 0.5
            elif kind == "sub":
                text value font "fonts/PlayfairDisplay-Italic.ttf" size 42 color "#B3123F" xalign 0.5
            elif kind == "head":
                text value font "fonts/Jua-Regular.ttf" size 33 color "#B3123F" xalign 0.5
            elif kind == "name":
                text value size 36 color "#3B0B22" xalign 0.5
            else:
                null height 36
    timer 27.5 action Return()
    textbutton "닫기" action Return() style "silk_small_button" xanchor 1.0 xpos 1872 ypos 36

# ── 갤러리 ────────────────────────────────────────────────────
transform silk_tile_in(i=0):
    alpha 0.0 yoffset 18
    pause (0.05 * i)
    easein 0.3 alpha 1.0 yoffset 0

transform silk_tile_spark(i=0):
    alpha 0.0 zoom 0.4
    pause (0.6 + 0.37 * (i % 5))
    block:
        easein 0.25 alpha 1.0 zoom 1.0
        easeout 0.35 alpha 0.0 zoom 0.6
        pause 2.4
        repeat
