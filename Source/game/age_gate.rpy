# 19세 이상 이용 확인.
# 성적 표현이 들어간 작품이므로 실행할 때마다 타이틀 전에 한 번 묻는다.
# 이 화면은 이용 안내일 뿐이며, 국내 정식 배포에 필요한 등급 분류를 대신하지 않는다.
# 자동 회귀 시험은 타이틀부터 시작하므로 시험 실행 중에는 건너뛴다.

style age_gate_yes is button:
    background gx_soft(PU["y"], 1.0, None, 1.5, r=26, shadow=True, pad=(16, 10, 16, 22))
    hover_background gx_soft("#F2D900", 1.0, None, 1.5, r=26, shadow=True, pad=(16, 10, 16, 22))
    padding (30, 22, 30, 22)
    xsize 300
style age_gate_yes_text is pu_text:
    size 24
    bold True
    color PU["yd"]
    xalign 0.5
style age_gate_no is button:
    background pu_flat("#FAFAFC", 0.16, 26, "#FFFFFF", 0.30, 1.5)
    hover_background pu_flat("#FAFAFC", 0.30, 26, "#FFFFFF", 0.55, 1.5)
    padding (30, 22, 30, 22)
    xsize 300
style age_gate_no_text is pu_text:
    size 24
    bold True
    color "#FFFFFF"
    xalign 0.5

screen age_gate():
    modal True
    zorder 200
    default refused = False
    if renpy.loadable("images/cg/title_keyvisual.jpg"):
        add "images/cg/title_keyvisual.jpg" xysize (1920, 1080)
    else:
        add "silk ground"
    add Solid("#0B0C10D9")

    vbox:
        xalign 0.5 yalign 0.5 spacing 36 xsize 900
        hbox:
            xalign 0.5 spacing 22
            frame:
                xysize (96, 96) yalign 0.5
                background pu_flat("#E5484D", 1.0, 48)
                text "19" style "pu_text" size 44 bold True color "#FFFFFF" xalign 0.5 yalign 0.5
            vbox:
                yalign 0.5 spacing 6
                text "19세 이상 이용 가능" style "pu_text" size 52 bold True color "#FFFFFF"
                text "청소년 이용 불가 · 성적 표현 포함" style "pu_text" size 24 color "#E8E9EE"
        text "이 게임에는 성인 사이의 성적인 장면과 음주 장면이 포함되어 있습니다. 등장인물은 모두 성인이며, 모든 인물과 회사, 사건은 지어낸 것입니다.":
            style "pu_text" size 24 color "#D9DAE0" xalign 0.5 text_align 0.5 line_spacing 8
        if refused:
            text "19세 미만은 이용할 수 없습니다." style "pu_text" size 26 bold True color "#FF8A8D" xalign 0.5
        else:
            text "만 19세 이상입니까?" style "pu_text" size 30 bold True color "#FFFFFF" xalign 0.5
        hbox:
            xalign 0.5 spacing 24
            textbutton "네, 19세 이상입니다" id "age_gate_yes" style "age_gate_yes" action [Hide("age_gate"), Return(True)] default_focus True
            if renpy.variant("web"):
                textbutton "아니요" id "age_gate_no" style "age_gate_no" action SetScreenVariable("refused", True)
            else:
                textbutton "아니요 (종료)" id "age_gate_no" style "age_gate_no" action Quit(confirm=False)

label splashscreen:
    if not renpy.is_in_test():
        call screen age_gate
    return
