# Save-local messaging. No network, persistent unlocks, or real-time penalties.
default phone_threads = {"ria": [], "jihyun": [], "yujin": [], "seoyun": []}
default phone_read_ids = []
default phone_photo_opened = []
default phone_photo_previews = []
default phone_context = None
default phone_active_contact = "ria"
default persistent.phone_typing_enabled = True

init python:
    def phone_follow_adjustment():
        # 내용 높이(range)가 바뀔 때마다 값을 끝으로 맞춘다. 직접 위로 올려 읽는 동안에는
        # 새 메시지가 오기 전까지 그 자리를 유지한다.
        return ui.adjustment(ranged=lambda adj: adj.change(adj.range))

    PHONE_CONTACTS = [("ria", "강리아", "R"), ("jihyun", "백지현", "J"), ("yujin", "차유진", "Y"), ("seoyun", "한서윤", "S")]
    PHONE_MEDIA = {"ria_r08_breakfast": {"path": "images/messages/ria/r08_breakfast.png", "title": "일요일 아침 식탁", "caption": "리아가 보낸 아침 식탁 사진"}}

    def phone_add(mid, sender, text, media=None, contact="ria"):
        rows = renpy.store.phone_threads.get(contact, [])
        if any(row["id"] == mid for row in rows):
            return
        row = {"id": mid, "sender": sender, "text": text, "media": media, "moment": renpy.store.location.split(" · ")[0]}
        renpy.store.phone_threads = dict(renpy.store.phone_threads, **{contact: rows + [row]})
        phone_mark_read(contact)

    def phone_mark_read(contact):
        ids = [row["id"] for row in renpy.store.phone_threads.get(contact, []) if row["sender"] != "dohyun"]
        renpy.store.phone_read_ids = list(dict.fromkeys(renpy.store.phone_read_ids + ids))

    def phone_media_ready(media):
        return media in PHONE_MEDIA and renpy.loadable(PHONE_MEDIA[media]["path"])

    def phone_note_photo(media):
        attr = "phone_photo_opened" if phone_media_ready(media) else "phone_photo_previews"
        setattr(renpy.store, attr, list(dict.fromkeys(getattr(renpy.store, attr) + [media])))

    def phone_names(contact):
        return dict((key, name) for key, name, initial in PHONE_CONTACTS).get(contact, contact)

    def phone_unread(contact):
        return sum(row["sender"] != "dohyun" and row["id"] not in renpy.store.phone_read_ids for row in renpy.store.phone_threads.get(contact, []))

# Presentation helpers for the window-themed messenger.
init -5 python:
    def phone_surface(kind):
        aliases = {"panel": "paper", "soft": "soft", "peer": "peer", "mine": "mine",
                   "selected": "selected", "button": "paper", "hover": "choice_hover"}
        return office_ui_surface(aliases[kind], radius=6)

    def phone_status_time(moment):
        if "퇴근 직후" in moment:
            return "오후 6:04"
        if any(word in moment for word in ("아침", "오전")):
            return "오전 9:41"
        if any(word in moment for word in ("저녁", "밤", "퇴근")):
            return "오후 7:24"
        return "오후 2:16"

style phone_text is default:
    font "fonts/Pretendard-Regular.otf"
    color "#27252c"
    outlines []
style phone_button is button:
    background phone_surface("button")
    hover_background phone_surface("hover")
    selected_background phone_surface("selected")
    padding (23, 15)
    keyboard_focus True
style phone_button_text is phone_text:
    size 27
    hover_color "#69424b"
    line_spacing 6
screen office_phone(replies=None, waiting=False):
    modal not cream_menu_open()
    zorder 40
    if not cream_menu_open():
        use office_phone_contents(replies, waiting, False)
    # 자동 검사에서는 '입력 중' 화면이 저절로 닫히지 않게 한다. 검사가 화면을 확인하는 사이에
    # 닫히면 다음 단계가 어긋난다. 검사는 '바로 보기' 버튼으로 넘긴다.
    if waiting and not cream_menu_open() and not renpy.is_in_test():
        timer 0.9 action Return("next")

screen office_phone_archive():
    modal not cream_menu_open()
    zorder 40
    key "game_menu" action Hide("office_phone_archive")
    if not cream_menu_open():
        use office_phone_contents(None, False, True)

# ── 메신저 화면 (실크 테마) ─────────────────────────────────────
# 버튼 id와 동작은 예전과 같다. 모양만 바꿨다.
transform phone_dot(delay=0.0):
    yoffset 0 alpha 0.45
    pause delay
    block:
        ease 0.22 yoffset -8 alpha 1.0
        ease 0.22 yoffset 0 alpha 0.45
        pause 0.5
        repeat

style phone_chip_button is button:
    background None
    hover_background silk("flat", "#F3E7EA", 14)
    selected_background silk("flat", "#F3E7EA", 14)
    padding (9, 6, 12, 6)
    keyboard_focus True
style phone_send_button is button:
    background silk("pill", "#B3123F", "#3B0B22", "#3B0B22", None, 3, 4)
    hover_background silk("pill", "#3B0B22", "#3B0B22", "#B3123F", None, 3, 4)
    padding (30, 14, 36, 21)
    keyboard_focus True
style phone_send_button_text is phone_text:
    size 24
    color "#FFFDFB"
    font "fonts/Jua-Regular.ttf"
style phone_reply_button is button:
    background silk("pill", "#FFFDFB", "#3B0B22", "#3B0B22", 18, 3, 4)
    hover_background silk("pill", "#3B0B22", "#3B0B22", "#B3123F", 18, 3, 4)
    xfill True
    yminimum 66
    padding (24, 14, 30, 21)
    keyboard_focus True
style phone_reply_button_text is phone_text:
    size 24
    color "#3B0B22"
    hover_color "#FFFDFB"
    text_align 0.0
    xalign 0.0
    line_spacing 5
style phone_side_button is silk_small_button
style phone_side_button_text is silk_small_button_text

# 자동 검사는 버튼의 현재 위치를 누른다. 휴대폰이 올라오는 도중에 누르면 가상 마우스가 아래쪽
# 빠른 메뉴 위에 남아 이후 Enter가 대사로 가지 않으므로, 검사 중에는 올라오는 연출을 끈다.
screen office_phone_contents(replies, waiting, archive):
    # 새 메시지로 대화 내용이 길어지면 자동으로 맨 아래(최신 대화)로 내려간다.
    default phone_messages_adj = phone_follow_adjustment()
    default selected = phone_active_contact
    if not archive and not replies:
        key "dismiss" action Return("next")
    style_prefix "phone"
    $ choosing_reply = bool(replies and selected == phone_active_contact and not archive and not waiting)
    $ message_height = 438 if choosing_reply else (615 if archive else 597)
    $ contact_rows = phone_threads.get(selected, [])
    $ chat_top = 225
    $ below = chat_top + message_height
    add Solid("#1B0F16b8")

    frame:
        at (silk_phone_rise if (silk_motion_on() and silk_phone_fresh_now and not archive and not renpy.is_in_test()) else silk_still)
        xalign 0.5 yalign 0.5 xsize 606 ysize 1026 padding (14, 14)
        background silk("flat", "#1B0F16", 38)
        frame:
            xsize 579 ysize 999 padding (0, 0)
            background silk("flat", "#FFFDFB", 30)
            # 상태 표시줄
            text phone_status_time(location) xpos 36 ypos 20 size 21 color "#3B0B22"
            add "gui/window/phone_status.svg" xpos 435 ypos 21 xysize (111, 23)
            add silk("flat", "#1B0F16", 6) xalign 0.5 ypos 18 xysize (96, 24)
            # 대화 상대
            use window_phone_avatar(66, 27, 63, selected)
            text phone_names(selected) xpos 108 ypos 65 size 32 font "fonts/Jua-Regular.ttf" color "#3B0B22"
            text ("지난 대화" if archive else ("입력 중…" if (waiting and selected == phone_active_contact) else "대화 중")) xpos 110 ypos 105 size 18 color ("#B3123F" if (waiting and not archive) else "#8A6B76")
            if archive:
                textbutton "닫기" id "phone_archive_close" xanchor 1.0 xpos 552 ypos 69 action Hide("office_phone_archive") style "phone_side_button"
            # 대화방 바꾸기
            hbox:
                xpos 21 ypos 150 spacing 3
                for contact, name, initial in PHONE_CONTACTS:
                    button:
                        id ("phone_contact_" + contact)
                        style "phone_chip_button"
                        xsize 132
                        selected (selected == contact)
                        action [SetLocalVariable("selected", contact), Function(phone_mark_read, contact)]
                        alt name
                        hbox:
                            spacing 8 xalign 0.5
                            use window_phone_avatar(33, 0, 0, contact)
                            text name size 20 yalign 0.5 color ("#3B0B22" if selected == contact else "#8A6B76")
                            if phone_unread(contact):
                                add silk("flat", "#B3123F", 4) xysize (11, 11) yalign 0.2
            add Solid("#E9DEE1") xpos 0 ypos (chat_top - 1) xysize (579, 2)
            # 대화 내용
            add Solid("#DFE8EE") xpos 0 ypos chat_top xsize 579 ysize message_height
            viewport:
                id "phone_messages"
                xpos 24 ypos (chat_top + 15) xsize 519 ysize (message_height - 30)
                mousewheel True draggable True
                yadjustment phone_messages_adj
                vbox:
                    xsize 519 spacing 15
                    if not contact_rows:
                        null height 90
                        text "아직 주고받은 메시지가 없어요." size 23 color "#5E7482" xalign 0.5
                    $ previous_moment = None
                    for row_index, row in enumerate(contact_rows):
                        $ moment = row.get("moment", "이전 대화")
                        if moment != previous_moment:
                            frame:
                                xalign 0.5 padding (18, 5)
                                background silk("flat", "#C9D6DE", 11)
                                text moment size 18 color "#4A5F6C" xmaximum 390 text_align 0.5
                        $ previous_moment = moment
                        $ mine = row["sender"] in ("dohyun", "ria_shared")
                        hbox:
                            at ((silk_bubble_pop if (row_index == len(contact_rows) - 1 and not archive and silk_motion_on()) else silk_still))
                            xalign (1.0 if mine else 0.0)
                            spacing 11
                            if not mine:
                                use window_phone_avatar(45, 0, 0, selected)
                            vbox:
                                spacing 5
                                if not mine or row["sender"] == "ria_shared":
                                    text ("리아 · 함께 보낸 메시지" if mine else phone_names(selected)) size 18 color "#5E7482" xalign (1.0 if mine else 0.0)
                                frame:
                                    xmaximum 393 padding (20, 14, 20, 15)
                                    background silk("flat", ("#FFE25A" if mine else "#FFFFFF"), 16)
                                    vbox:
                                        spacing 9
                                        text row["text"] substitute False size 24 xmaximum 354 line_spacing 6 color "#2A2025"
                                        if row.get("media"):
                                            $ media = row["media"]
                                            button:
                                                id ("phone_photo_" + media)
                                                padding (12, 9)
                                                background silk("flat", "#F3E7EA", 10)
                                                hover_background silk("flat", "#E9D3D9", 10)
                                                action [Function(phone_note_photo, media), Show("office_phone_photo", media=media)]
                                                if phone_media_ready(media):
                                                    add Transform(PHONE_MEDIA[media]["path"], xysize=(312, 174), fit="contain")
                                                else:
                                                    text "사진 준비 중 · 눌러서 확대" size 20 color "#B3123F"
                    if waiting and selected == phone_active_contact and not archive:
                        hbox:
                            spacing 11
                            use window_phone_avatar(45, 0, 0, selected)
                            frame:
                                padding (21, 20)
                                background silk("flat", "#FFFFFF", 16)
                                hbox:
                                    spacing 8
                                    for d in range(3):
                                        add silk("flat", "#8A6B76", 4) xysize (12, 12) at (phone_dot(0.15 * d) if silk_motion_on() else silk_still)
            vbar value YScrollValue("phone_messages") style "office_scrollbar" xpos 558 ypos (chat_top + 15) ysize (message_height - 30)
            add Solid("#E9DEE1") xpos 0 ypos below xysize (579, 2)

            # 아래쪽: 답장 / 다음 / 안내
            if archive:
                $ photos = [row["media"] for row in contact_rows if row.get("media")]
                text "이 회차에서 받은 메시지만 표시합니다." xpos 33 ypos (below + 24) size 20 color "#8A6B76"
                if photos:
                    textbutton "최근 사진 다시 보기":
                        id "phone_archive_photo"
                        xpos 30 ypos (below + 66) style "phone_side_button"
                        action [Function(phone_note_photo, photos[-1]), Show("office_phone_photo", media=photos[-1])]
            elif selected != phone_active_contact:
                text (phone_names(phone_active_contact) + " 대화가 기다리고 있어요.") xpos 33 ypos (below + 24) size 21 xmaximum 510 color "#8A6B76"
                textbutton "진행 중인 대화로 돌아가기" xpos 30 ypos (below + 66) action SetLocalVariable("selected", phone_active_contact) style "phone_send_button"
            elif waiting:
                frame:
                    xpos 27 ypos (below + 33) xsize 348 ysize 63 padding (24, 0)
                    background silk("flat", "#F3ECEE", 21)
                    text (phone_names(phone_active_contact) + " 님이 입력 중…") size 21 color "#8A6B76" yalign 0.5
                textbutton "바로 보기" id "phone_next" xanchor 1.0 xpos 555 ypos (below + 30) action Return("next") style "phone_send_button"
            elif replies:
                text "답장 고르기" xpos 33 ypos (below + 15) size 20 color "#B3123F" font "fonts/Jua-Regular.ttf"
                viewport:
                    id "phone_replies"
                    xpos 27 ypos (below + 51) xsize 519 ysize 255
                    mousewheel True draggable True arrowkeys True
                    vbox:
                        xsize 516 spacing 9
                        for value, caption in replies:
                            textbutton caption:
                                id ("phone_reply_" + value)
                                action Return(value)
                                style "phone_reply_button"
                vbar value YScrollValue("phone_replies") style "office_scrollbar" xpos 558 ypos (below + 51) ysize 255
            else:
                frame:
                    xpos 27 ypos (below + 33) xsize 348 ysize 63 padding (24, 0)
                    background silk("flat", "#F3ECEE", 21)
                    text "눌러서 다음 메시지" size 21 color "#A3959B" yalign 0.5
                textbutton "다음 ▸" id "phone_next" xanchor 1.0 xpos 555 ypos (below + 30) action Return("next") style "phone_send_button"
            add silk("flat", "#1B0F16", 2) xalign 0.5 ypos 977 xysize (165, 6)

    vbox:
        xpos 1293 ypos 705 spacing 12
        if not archive:
            textbutton "되돌리기" action Rollback() style "phone_side_button"
        textbutton "저장" action ShowMenu("save") style "phone_side_button"
        textbutton "불러오기" action ShowMenu("load") style "phone_side_button"
        textbutton "설정" action ShowMenu("preferences") style "phone_side_button"

screen window_phone_avatar(diameter, left=0, top=0, contact=None):
    # 승인된 프로필 그림이 생기기 전까지는 인물 색 동그라미에 이름 첫 글자.
    $ avatar_name = phone_names(contact) if contact else ""
    fixed:
        xpos left ypos top
        xysize (diameter, diameter)
        add silk("flat", (silk_tag_color(avatar_name) if contact else "#C1CFDB"), diameter // 2) xysize (diameter, diameter)
        if contact:
            text avatar_name[1:2] font "fonts/Jua-Regular.ttf" size int(diameter * 0.5) color "#FFFDFB" xalign 0.5 yalign 0.5 outlines []

screen office_phone_photo(media):
    style_prefix "phone"
    modal True
    zorder 150
    key "game_menu" action Hide("office_phone_photo")
    add Solid("#292326ed")
    frame:
        xalign 0.5 yalign 0.5 xsize 1320 ysize 906 padding (42, 36)
        background Solid("#f0ebe2")
        vbox:
            spacing 21
            text PHONE_MEDIA[media]["title"] size 36 color "#69424b"
            fixed:
                xsize 1236 ysize 663
                if phone_media_ready(media):
                    add Transform(PHONE_MEDIA[media]["path"], xysize=(1236, 663), fit="contain") xalign 0.5 yalign 0.5
                else:
                    add Solid("#e5dcd1")
                    vbox:
                        xalign 0.5 yalign 0.5 spacing 24
                        text "사진 준비 중" size 51 xalign 0.5 color "#69424b"
                        text "실제 이미지가 들어오면 이 자리에서 확대됩니다." size 32 color "#62545c"
                        text "빈 자리는 사진 감상 완료로 기록하지 않습니다." size 26 color "#62545c"
            textbutton "대화로 돌아가기" id "phone_photo_close" action Hide("office_phone_photo") text_size 30 xalign 0.5

label phone_deliver(mid, sender, body, media=None, important=False, contact="ria"):
    $ phone_active_contact = contact
    if important and persistent.phone_typing_enabled and not getattr(_preferences, "reduced_motion", False) and not renpy.is_skipping():
        call screen office_phone(waiting=True)
    $ phone_add(mid, sender, body, media, contact)
    $ silk_sfx("phone")
    $ silk_phone_fresh_now = silk_phone_fresh()
    call screen office_phone
    $ silk_phone_mark()
    return

label ria_r08_phone_conversation:
    $ progression_enter("ria_r08_phone_conversation")
    $ progression_checkpoint("ria_r08_phone_conversation")
    $ phone_context = "r08_start"
    if memory.get("ria_r07_intimacy") != "shared":
        call phone_deliver("r08_morning_1", "ria", ri("일어났어? 난 빵 먹는 중~ 아직 이불 속이지?", "일어나셨어요? 저는 빵 먹는 중이에요~ 아직 쉬고 계시죠?"))
        call phone_deliver("r08_morning_2", "dohyun", ri("나도 이제 아침 먹으려고. 어제 차 잘 마셨어.", "저도 이제 아침 먹으려고요. 어제 차 잘 마셨어요."))
        call phone_deliver("r08_morning_3", "ria", ri("응! 아침 먹다가 네 생각 나서 먼저 보냈어~", "네! 아침 먹다가 도현 씨 생각 나서 먼저 연락했어요~"))
    if memory.get("ria_r07_intimacy") == "shared":
        call phone_deliver("r08_photo", "ria", ri("아침 사진 이제야 보내네~ 잘 구운 쪽 줬으니까 다음엔 네가 골라 줘!", "아침 사진 이제야 보내네요~ 잘 구운 쪽 드렸으니까 다음엔 도현 씨가 골라 주세요!"), media="ria_r08_breakfast")
    else:
        call phone_deliver("r08_photo", "ria", ri("오늘의 추천 코스 인증~ 빵은 내가 골랐어!", "오늘의 추천 코스 인증~ 빵은 제가 골랐어요!"), media="ria_r08_breakfast")
    call phone_deliver("r08_laundry_route", "ria", ri("지도에 그 세탁소 저장했어. 다음엔 길 알면서도 같이 걷자고 할게~", "지도에 그 세탁소 저장했어요. 다음엔 길 알면서도 같이 걷자고 할게요~"))
    call phone_deliver("r08_question", "ria", ri("오늘 뭐 해? 나는 빨래 돌리고 나면 특별한 일 없어.", "오늘 뭐 하세요? 저는 빨래 돌리고 나면 특별한 일 없어요."))
    $ phone_context = "r08_reply"
    $ progression_enter("ria_r08_phone_conversation.choice01")
    $ progression_checkpoint("ria_r08_phone_conversation.choice01")
    call screen office_phone(replies=[("miss", "보고 싶다고 짧게 답한다."), ("evening", "오늘 할 일을 나누고 저녁 연락을 제안한다."), ("small_memory", "어제 좋았던 작은 순간을 하나 골라 보낸다.")])
    $ remember("ria_r08_reply", _return)
    $ phone_context = "r08_response"
    if memory["ria_r08_reply"] == "miss":
        call phone_deliver("r08_reply", "dohyun", ri("기록 정리 중인데, 벌써 보고 싶네.", "기록 정리 중인데, 벌써 보고 싶네요."))
        call phone_deliver("r08_answer", "ria", ri("잠깐만, 방금 그거 세 번 읽었어. 네가 이렇게 나오면 나 뭐라고 보내?", "잠깐만요, 방금 그거 세 번 읽었어요. 이렇게 나오시면 저 뭐라고 보내요?"), important=True)
        call phone_deliver("r08_followup", "dohyun", ri("답은 나중에 해도 돼. 그냥 말하고 싶었어.", "답은 나중에 하셔도 돼요. 그냥 말하고 싶었어요."))
        call phone_deliver("r08_answer_2", "ria", ri("응. 나도 보고 싶어. 이건 지금 답할래 :)", "네. 저도 보고 싶어요. 이건 지금 답할래요 :)"), important=True)
    elif memory["ria_r08_reply"] == "evening":
        call phone_deliver("r08_reply", "dohyun", ri("기록 좀 정리하려고. 저녁에 끝나면 얘기할래?", "기록 좀 정리하려고요. 저녁에 끝나면 얘기하실래요?"))
        call phone_deliver("r08_answer", "ria", ri("좋아. 난 밀린 빨래부터 치울게. 이것도 꽤 큰일이거든~", "좋아요. 저는 밀린 빨래부터 치울게요. 이것도 꽤 큰일이거든요~"))
        call phone_deliver("r08_followup", "dohyun", ri("빨리 끝난 사람이 전화하기. 빨래 다 개야 끝난 거다?", "빨리 끝난 사람이 전화해요. 빨래 다 개셔야 끝난 거예요."))
        call phone_deliver("r08_answer_2", "ria", ri("치사해. 그럼 넌 책상까지 치워야 끝이야~ 이따 전화해!", "치사해요. 그럼 도현 씨도 책상까지 치우셔야 돼요~ 이따 전화해요!"), important=True)
    else:
        $ remember("choice_third_r08_reply")
        call phone_deliver("r08_reply", "dohyun", ri("어제 나란히 앉아 있던 거 생각났어. 별말 안 해도 좋더라.", "어제 나란히 앉아 있던 거 생각났어요. 별말 안 해도 좋더라고요."))
        call phone_deliver("r08_answer", "ria", ri("나도! 사실 조용해질 때 무슨 얘기할지 찾고 있었는데~", "저도요! 사실 조용해질 때 무슨 얘기할지 찾고 있었는데요~"))
        call phone_deliver("r08_followup", "dohyun", ri("나도 컵만 봤어. 눈 마주치면 무슨 말 할지 까먹을 것 같아서.", "저도 컵만 봤어요. 눈 마주치면 무슨 말 할지 까먹을 것 같아서요."))
        call phone_deliver("r08_answer_2", "ria", ri("좋아 :) 다음엔 조용해져도 할 말 찾느라 컵만 만지작거리진 않을게~", "좋아요 :) 다음엔 조용해져도 할 말 찾느라 컵만 만지작거리진 않을게요~"), important=True)
    if memory.get("ria_o01_status") == "completed":
        call phone_deliver("r08_lunch", "ria", ri("참, 오늘 점심은 나도 국수! 지난번 네 거 보고 생각났어.", "참, 오늘 점심은 저도 국수요! 지난번 드시는 거 보고 생각났어요."))
        call phone_deliver("r08_lunch_reply", "dohyun", ri("국수 먹을 줄은 몰랐네. 맛있게 먹어.", "국수 드실 줄은 몰랐네요. 맛있게 드세요."))
    else:
        call phone_deliver("r08_lunch", "ria", ri("점심은 국수 먹으려고. 너도 끼니는 챙겨!", "점심은 국수 먹으려고요. 도현 씨도 끼니는 챙기세요!"))
    $ phone_context = None
    $ progression_note_ending()
    return

label office_phone_preview:
    $ cream_preview_active = False
    $ active_route = "ria"
    $ dating = True
    $ speech_informal = True
    $ affinity = {"ria":58, "jihyun":0, "yujin":0, "seoyun":0}
    $ memory = {"ria_r07_intimacy":"deferred"}
    call ria_r08
    "메신저 확인을 마쳤습니다. 아래 ‘메신저’에서 이 회차의 대화를 다시 볼 수 있습니다."
    menu:
        "처음 화면으로":
            return

label ria_disclosure_phone:
    call phone_deliver("ria_disclosure_1", "ria_shared", ri("언니, 나 도현이랑 사귀어. 우리 둘이 같이 알려 주고 싶어서 보냈어! 다른 사람들한테는 아직 말하지 말아 줘~", "언니, 나 도현 씨랑 사귀어. 우리 둘이 같이 알려 주고 싶어서 보냈어! 다른 사람들한테는 아직 말하지 말아 줘~"), contact="seoyun")
    call phone_deliver("ria_disclosure_2", "seoyun", "어머 둘이 드디어 말해 주네~ 축하해!!\n다른 사람들한텐 너희가 얘기할 때까지 비밀로 할게", contact="seoyun", important=True)
    call phone_deliver("ria_disclosure_3", "seoyun", "리아야 데이트 일정까지 캠페인처럼 빡빡하게 짜진 말고 ㅋㅋ\n도현 씨도 즐거운 저녁 보내요 :)", contact="seoyun")
    call phone_deliver("ria_disclosure_4", "dohyun", "감사합니다 서윤 씨 ㅎㅎ 오늘은 저녁만 같이 만들려고요", contact="seoyun")
    $ phone_active_contact = "ria"
    return
label jihyun_r08_interactive_phone:
    $ phone_active_contact = "jihyun"
    call phone_deliver("jh_r08_extra_q", "jihyun", "잠깐, 하나만 더. 내일 회사에서 마주치면 표정 어떡할 거야?", contact="jihyun", important=True)
    if renpy.is_in_test():
        $ _jh_reply = "tease"
    else:
        call screen office_phone(replies=[("tease", "팀장님 말고 지현 씨라고 실수할지도요."), ("secret", "쿨한 척 지나가고 몰래 톡 보낼게요."), ("honest", "솔직히 웃음 참기 힘들 것 같아요.")])
        $ _jh_reply = _return
    if _jh_reply == "tease":
        $ award_once("jh_r08_phone_bonus", "jihyun", 2)
        call phone_deliver("jh_r08_extra_a1", "dohyun", "팀장님 말고 '지현 씨'라고 실수할지도 몰라요.", contact="jihyun")
        call phone_deliver("jh_r08_extra_b1", "jihyun", "야, 진짜 그러면 커피 심부름 한 달이야.\n…근데 살짝 궁금하긴 하네. 내일 봐.", contact="jihyun", important=True)
    elif _jh_reply == "secret":
        $ award_once("jh_r08_phone_bonus", "jihyun", 1)
        call phone_deliver("jh_r08_extra_a2", "dohyun", "최대한 쿨한 척 지나갈게요. 대신 GY톡은 몰래 보낼 거고요.", contact="jihyun")
        call phone_deliver("jh_r08_extra_b2", "jihyun", "좋아. 대신 업무 톡인 척 위장 제대로 해. 나도 답장 빨리할게.", contact="jihyun", important=True)
    else:
        $ award_once("jh_r08_phone_bonus", "jihyun", 2)
        call phone_deliver("jh_r08_extra_a3", "dohyun", "솔직히 눈 마주치면 웃음 참기 힘들 것 같아요.", contact="jihyun")
        call phone_deliver("jh_r08_extra_b3", "jihyun", "…나도 사실 아까부터 그 걱정 했어. 일단 눈 마주치면 바로 피해. 잘 자.", contact="jihyun", important=True)
    return

label yujin_r08_interactive_phone:
    $ phone_active_contact = "yujin"
    call phone_deliver("yj_r08_extra_q", "yujin", "저… 약속 정하고 나서도 계속 휴대폰만 보게 되네요. 도현 씨도 그러세요?", contact="yujin", important=True)
    if renpy.is_in_test():
        $ _yj_reply = "direct"
    else:
        call screen office_phone(replies=[("direct", "유진 씨 답장 기다리느라 아무것도 못 했어요."), ("bold", "약속까지 너무 먼데, 내일 점심에 5분만 볼래요?"), ("sweet", "저도 달력에 벌써 별표 쳐 뒀어요.")])
        $ _yj_reply = _return
    if _yj_reply == "direct":
        $ award_once("yj_r08_phone_bonus", "yujin", 2)
        call phone_deliver("yj_r08_extra_a1", "dohyun", "지금 유진 씨 답장 기다리느라 아무것도 못 했어요.", contact="yujin")
        call phone_deliver("yj_r08_extra_b1", "yujin", "헉… 그런 말 갑자기 하시면 얼굴 빨개져서 답장 못 쳐요…\n그래도 진짜 좋아요 :)", contact="yujin", important=True)
    elif _yj_reply == "bold":
        $ award_once("yj_r08_phone_bonus", "yujin", 2)
        call phone_deliver("yj_r08_extra_a2", "dohyun", "약속까지 너무 먼데요. 내일 점심때 잠깐 얼굴만 볼래요?", contact="yujin")
        call phone_deliver("yj_r08_extra_b2", "yujin", "내일 점심이요?! 좋아요… 대신 다들 모르게 계단참에서 5분만요!", contact="yujin", important=True)
    else:
        $ award_once("yj_r08_phone_bonus", "yujin", 1)
        call phone_deliver("yj_r08_extra_a3", "dohyun", "저도 달력에 벌써 별표 크게 쳐 뒀어요.", contact="yujin")
        call phone_deliver("yj_r08_extra_b3", "yujin", "제 별표랑 똑같네요 :) 그럼 그날까지 별표 보면서 버틸게요.", contact="yujin", important=True)
    return

label seoyun_r08_interactive_phone:
    $ phone_active_contact = "seoyun"
    call phone_deliver("sy_r08_extra_q", "seoyun", "근데 도현 씨, 오늘 내가 너무 얼버무렸나? 혹시 삐진 건 아니지?", contact="seoyun", important=True)
    if renpy.is_in_test():
        $ _sy_reply = "tease"
    else:
        call screen office_phone(replies=[("tease", "조금 삐졌어요. 수요일에 제대로 풀어 주세요."), ("pierce", "숨기는 게 있을 때 웃는 거, 이제 좀 보여요."), ("call", "안 삐졌어요. 그냥 목소리 듣고 싶어서요.")])
        $ _sy_reply = _return
    if _sy_reply == "tease":
        $ award_once("sy_r08_phone_bonus", "seoyun", 2)
        call phone_deliver("sy_r08_extra_a1", "dohyun", "조금 삐졌어요. 수요일에 제대로 풀어 주세요.", contact="seoyun")
        call phone_deliver("sy_r08_extra_b1", "seoyun", "어머, 이도현이 삐졌다고 직접 말하네?\n좋아, 수요일에 아주 톡톡히 풀어 줄게~", contact="seoyun", important=True)
    elif _sy_reply == "pierce":
        $ award_once("sy_r08_phone_bonus", "seoyun", 2)
        call phone_deliver("sy_r08_extra_a2", "dohyun", "서윤 씨가 숨기는 게 있을 때 웃는 거, 이제 좀 보여요.", contact="seoyun")
        call phone_deliver("sy_r08_extra_b2", "seoyun", "…너 진짜 눈치 너무 빨라졌다. 밤에 그런 직구 던지는 거 반칙이야.", contact="seoyun", important=True)
    else:
        $ award_once("sy_r08_phone_bonus", "seoyun", 1)
        call phone_deliver("sy_r08_extra_a3", "dohyun", "안 삐졌어요. 그냥 잠들기 전에 목소리 듣고 싶어서요.", contact="seoyun")
        call phone_deliver("sy_r08_extra_b3", "seoyun", "그래? 그럼 딱 5분만 전화할래? 지금 걸게, 받아~", contact="seoyun", important=True)
    return
