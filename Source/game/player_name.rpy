# 주인공 이름: 새 게임을 시작하면 GY브랜딩 사원증에 이름을 써넣는다(한 칸, 최대 8자, 글자 종류 제한 없음, 성 포함 가능, 비우면 넘어가지 않음).
# 쓴 그대로 사원증과 대사에 쓴다(예: "공옥순" → "공옥순 씨"). 부를 때(아/야)만 성을 뗀다(예: "옥순아").
# 대본은 기본 이름 '도현'으로 쓰여 있고, 화면에 글자가 나가기 직전(config.replace_text)에
# '도현'과 바로 뒤의 조사를 입력한 이름에 맞게 바꾼다. 받침에 따라 이/가, 은/는, 을/를, 아/야, 과/와, 으로/로, 이었/였을 고른다.
# 이름이 '도현'이면 아무것도 바꾸지 않는다(기존 저장 파일과 검사는 그대로).

default mc_name = "도현"
default mc_name_input = ""
default mc_card_message = ""
default mc_card_date = None

init -10 python:
    import re as _mc_re

    MC_DEFAULT = "도현"
    MC_MAX_LEN = 8
    _MC_PATTERN = _mc_re.compile(r"도현(이었|으로|이(?=[^가-힣]|$)|은(?=[^가-힣]|$)|을(?=[^가-힣]|$)|과(?=[^가-힣]|$)|아(?=[^가-힣]|$))?")

    # 한글이 아닌 글자로 끝나면(영어·숫자 등) 받침이 있는 것으로 보고 이/은/을/아를 쓴다.
    def _mc_last_sound(word):
        ch = (word or MC_DEFAULT).rstrip()[-1]
        return ch if "가" <= ch <= "힣" else "안"

    def mc_has_batchim(word):
        ch = _mc_last_sound(word)
        return (ord(ch) - 0xAC00) % 28 != 0

    def mc_last_is_rieul(word):
        ch = _mc_last_sound(word)
        return (ord(ch) - 0xAC00) % 28 == 8

    def mc_with_josa(name, josa):
        b = mc_has_batchim(name)
        if not josa:
            return name
        if josa == "이었":
            return name + ("이었" if b else "였")
        if josa == "으로":
            return name + ("으로" if b and not mc_last_is_rieul(name) else "로")
        pairs = {"이": ("이", "가"), "은": ("은", "는"), "을": ("을", "를"), "과": ("과", "와"), "아": ("아", "야")}
        a, c = pairs[josa]
        return name + (a if b else c)

    # 부르는 말(아/야)에 쓸 이름: 한글 세 글자면 첫 글자를 성으로 보고 뗀다. 두 글자 성(남궁·제갈 등)은 네 글자일 때 뗀다.
    _MC_SURNAME2 = ("남궁", "황보", "제갈", "선우", "독고", "사공", "서문", "동방", "어금", "망절")
    def mc_given_name(name):
        if not all("가" <= ch <= "힣" for ch in name):
            return name
        if len(name) == 3:
            return name[1:]
        if len(name) == 4 and name[:2] in _MC_SURNAME2:
            return name[2:]
        return name

    def mc_apply(text):
        name = getattr(renpy.store, "mc_name", MC_DEFAULT) or MC_DEFAULT
        if name == MC_DEFAULT or "도현" not in text:
            return text
        given = mc_given_name(name)
        return _MC_PATTERN.sub(lambda m: mc_with_josa(given if m.group(1) == "아" else name, m.group(1)), text)

    _mc_prev_replace = config.replace_text
    def _mc_replace_text(text):
        if _mc_prev_replace is not None:
            text = _mc_prev_replace(text)
        return mc_apply(text)
    config.replace_text = _mc_replace_text

    def mc_card_today():
        """사원증 발급일: 플레이어가 새 게임을 시작한 날(컴퓨터 날짜). 한 번 정하면 저장 파일에 남는다."""
        if not renpy.store.mc_card_date:
            import datetime
            renpy.store.mc_card_date = datetime.date.today().strftime("%Y-%m-%d")
        return renpy.store.mc_card_date

    def mc_card_number():
        y, m, d = mc_card_today().split("-")
        return "GY-%s-%s%s" % (y, m, d)

    def mc_valid(name):
        # 글자 종류는 가리지 않고 길이만 본다(한글·영어·숫자 모두 가능).
        return 1 <= len(name) <= MC_MAX_LEN

    def mc_confirm():
        name = (renpy.store.mc_name_input or "").strip()
        if not name:
            renpy.store.mc_card_message = "이름을 적어야 사원증을 받을 수 있어요."
            renpy.restart_interaction()
            return None
        if not mc_valid(name):
            renpy.store.mc_card_message = "이름은 %d자까지 쓸 수 있어요." % MC_MAX_LEN
            renpy.restart_interaction()
            return None
        renpy.store.mc_name = name
        renpy.store.mc_card_message = ""
        return True

style mc_card_text is default:
    font "fonts/Pretendard-Regular.otf"
    color "#2B2226"
    outlines []

init -9 python:
    def silk_b_cardtop(w, h):
        return ('<defs><linearGradient id="t" x1="0" y1="0" x2="1" y2="1">'
                '<stop offset="0" stop-color="#C8173F"/><stop offset="1" stop-color="#6E1A63"/></linearGradient></defs>'
                '<path d="M18 0 H%d A18 18 0 0 1 %d 18 V%d H0 V18 A18 18 0 0 1 18 0 Z" fill="url(#t)"/>'
                '<path d="M0 %d C %d %d, %d %d, %d %d V%d H0 Z" fill="#FFFFFF" fill-opacity="0.10"/>' %
                (w - 18, w, h, h * 0.62, w * 0.35, h * 0.40, w * 0.7, h * 0.95, w, h * 0.55, h))

    def silk_b_glow(w, h, color):
        return ('<defs><radialGradient id="g"><stop offset="0" stop-color="%s" stop-opacity="0.35"/>'
                '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient></defs>'
                '<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="url(#g)"/>' % (color, color, w / 2, h / 2, w / 2, h / 2))

    def silk_b_bust(w, h, color):
        # 위는 둥글고 양옆은 바닥까지 곧게 내려오는 어깨 모양
        r = min(w * 0.42, h)
        return ('<path d="M0 %d V%s A%s %s 0 0 1 %s 0 H%s A%s %s 0 0 1 %d %s V%d Z" fill="%s"/>' %
                (h, r, r, r, r, w - r, r, r, w, r, h, color))

    MC_BARCODE = [3, 1, 2, 1, 1, 3, 1, 2, 2, 1, 3, 1, 1, 2, 1, 1, 3, 2, 1, 1, 2, 3, 1, 1, 2, 1, 3, 1, 2, 1, 1, 2]

screen employee_card():
    modal True
    zorder 120
    $ ready = bool((mc_name_input or "").strip())
    add Solid("#17111C")
    add silk("glow", "#B3123F", size=(1350, 1050)) xalign 0.5 yalign 0.55
    text "첫 출근" font "fonts/Jua-Regular.ttf" size 45 color "#F4ECEF" xpos 96 ypos 84
    text "오늘부터 쓸 사원증에 이름을 적어 주세요." style "mc_card_text" size 26 color "#CDBFC6" xpos 96 ypos 150

    # 목걸이 줄과 금속 클립
    add Solid("#22325F") xysize (39, 96) xalign 0.5 ypos 0
    add silk("glass", "#C9CED8", 1.0, 5, "#8A909C") xysize (60, 36) xalign 0.5 ypos 87

    fixed:
        xalign 0.5 ypos 138 xysize (576, 888)
        # 그림자와 카드 몸체
        add silk("glass", "#000000", 0.35, 20) xysize (576, 888) xpos 9 ypos 15
        add silk("glass", "#FBFAF7", 1.0, 20) xysize (576, 888)
        add silk("cardtop", size=(576, 225))
        add silk("flat", "#17111C", 6) xysize (96, 18) xalign 0.5 ypos 24
        vbox:
            xalign 0.5 ypos 60 spacing 0
            text "GY브랜딩" font "fonts/Jua-Regular.ttf" size 45 color "#FFFFFF" xalign 0.5
            text "G Y   B R A N D I N G" style "mc_card_text" size 17 color "#F6D9E1" xalign 0.5
        # 사진: 가운데, 띠 위에 걸쳐 놓는다
        frame:
            xalign 0.5 ypos 156 xysize (294, 360) padding (11, 11)
            background silk("glass", "#FFFFFF", 1.0, 10, "#D9D2D6")
            fixed:
                add Solid("#DCE2EC")
                add silk("flat", "#AEB8C8", 50) xysize (138, 138) xalign 0.5 ypos 57
                add silk("bust", "#AEB8C8") xysize (225, 135) xalign 0.5 ypos 204
        # 이름
        text "NAME" style "mc_card_text" size 17 color "#A0969C" xalign 0.5 ypos 543
        frame:
            id "mc_name_field"
            xalign 0.5 ypos 570 xysize (450, 87) padding (18, 6)
            background None
            input:
                id "mc_name_input_box"
                value VariableInputValue("mc_name_input")
                length MC_MAX_LEN
                font "fonts/GowunDodum-Regular.ttf" size 57 color "#1E1820"
                xalign 0.5 yalign 0.5
                # 기본 커서는 글꼴의 줄 높이 맨 위에서 시작해 글자보다 높게 보인다. 글자 높이에 맞춘 커서를 쓴다.
                caret Transform(Solid("#B3123F"), xysize=(3, 48), yoffset=15)
            if not mc_name_input:
                text "이름 입력" font "fonts/GowunDodum-Regular.ttf" size 45 color "#CFC7CC" xalign 0.5 yalign 0.5
        add Solid(("#B3123F" if ready else "#D9D2D6")) xysize (360, 3) xalign 0.5 ypos 660
        text "기획팀  ·  연말 피칭 TF" style "mc_card_text" size 23 color "#6E6470" xalign 0.5 ypos 684
        # 아래 띠: 사번, 홀로그램, 바코드
        add silk("glass", "#F0ECEE", 1.0, 20) xysize (576, 144) ypos 744
        add Solid("#F0ECEE") xysize (576, 60) ypos 744
        add silk("flat", "#B3123F", 0) xysize (576, 6) ypos 744
        vbox:
            xpos 39 ypos 774 spacing 3
            text "EMPLOYEE NO." style "mc_card_text" size 15 color "#A0969C"
            text mc_card_number() style "mc_card_text" size 23 color "#3A3036"
            text ("발급 " + mc_card_today()) style "mc_card_text" size 17 color "#8A8086"
        add silk("glass", "#E2C46A", 1.0, 4, "#B8963A") xysize (51, 39) xpos 279 ypos 786
        hbox:
            xpos 357 ypos 780 spacing 3
            for wbar in MC_BARCODE:
                add Solid("#2B2226") xysize (max(1, int(round(wbar * LAYOUT_SCALE))), 66)

    text mc_card_message style "mc_card_text" size 24 color "#FF8FA8" xpos 1824 xanchor 1.0 ypos 834 text_align 1.0 xmaximum 495
    textbutton "사원증 받기":
        id "mc_card_confirm"
        xpos 1824 xanchor 1.0 ypos 996 yanchor 1.0
        padding (51, 21)
        background silk("glass", ("#B3123F" if ready else "#4A3E46"), 1.0, 10)
        hover_background silk("glass", ("#8E0E32" if ready else "#4A3E46"), 1.0, 10)
        text_style "mc_card_text" text_color ("#FFFFFF" if ready else "#9A8E95") text_size 32
        action Function(_mc_try_confirm)
    key "K_RETURN" action Function(_mc_try_confirm)
    key "K_KP_ENTER" action Function(_mc_try_confirm)

init -10 python:
    def _mc_try_confirm():
        if mc_confirm():
            return True
        return None

label player_name_card:
    $ mc_name_input = ""
    $ mc_card_date = None
    $ mc_card_today()
    $ mc_card_message = ""
    if renpy.is_in_test() and not getattr(store, "mc_card_in_test", False):
        return
    call screen employee_card
    return
