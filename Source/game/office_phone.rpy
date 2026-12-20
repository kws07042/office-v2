# Save-local messaging. No network, persistent unlocks, or real-time penalties.
default phone_threads = {"ria": [], "jihyun": [], "yujin": [], "seoyun": []}
default phone_read_ids = []
default phone_photo_opened = []
default phone_photo_previews = []
default phone_context = None
default phone_active_contact = "ria"
default persistent.phone_typing_enabled = True

init python:
    def phone_subtitle(who, archive, typing):
        if archive:
            return "지난 대화"
        if typing:
            return "입력 중…"
        st = renpy.store
        if st.active_route != who or not st.dating:
            return "대화 중"
        if st.memory.get(who + "_o01_status") == "completed":
            return {"ria": "점심 메뉴 맞히기 2차전!",
                    "jihyun": "오늘 비 예보 확인했어?",
                    "yujin": "벤치 옆자리, 맡아 뒀어요",
                    "seoyun": "그 페이지는 접어 뒀어"}.get(who, "대화 중")
        return {"ria": "퇴근하면 불러 줘~", "jihyun": "급한 일 아니어도 돼",
                "yujin": "오늘 본 색, 그리는 중", "seoyun": "한 줄 더 기다리는 중"}.get(who, "대화 중")

    def phone_typing_delay(who):
        return {"ria": 0.55, "jihyun": 0.75, "yujin": 1.15, "seoyun": 0.95}.get(who, 0.9)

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
    background gx_pill
    hover_background gx_pill_hover
    selected_background gx_menutab_on
    padding (26, 12, 26, 14)
    keyboard_focus True
style phone_button_text is phone_text:
    size 25
    color "#2B2F38"
    hover_color "#C2416A"
    line_spacing 6
screen office_phone(replies=None, waiting=False):
    modal not cream_menu_open()
    zorder 40
    if not cream_menu_open():
        use office_phone_contents(replies, waiting, False)
    # 자동 검사에서는 '입력 중' 화면이 저절로 닫히지 않게 한다. 검사가 화면을 확인하는 사이에
    # 닫히면 다음 단계가 어긋난다. 검사는 '바로 보기' 버튼으로 넘긴다.
    if waiting and not cream_menu_open() and not renpy.is_in_test():
        timer phone_typing_delay(phone_active_contact) action Return("next")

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
    hover_background silk("flat", "#F6EEF0", 14)
    selected_background silk("flat", "#FCE4E8", 14)
    padding (9, 6, 12, 6)
    keyboard_focus True
# 목업 03: 행동 버튼은 장미색 알약, 답장은 흰 알약 + 가는 선(고르면 연분홍 + 장미색 테두리), 글은 가운데.
style phone_send_button is button:
    background gx_filter_on
    hover_background gx_soft("#C94A61", 1.0, None, 1.5, r=40, shadow=False)
    padding (30, 14, 30, 16)
    keyboard_focus True
style phone_send_button_text is phone_text:
    font "fonts/Jua-Regular.ttf"
    size 24
    color "#FFFFFF"
style phone_reply_button is button:
    background gx_soft("#FFFFFF", 0.98, "#DCD2C9", 1.5, r=20, shadow=False)
    hover_background gx_soft("#283246", 1.0, "#F5B7A3", 2.5, r=20, shadow=False)
    xfill True
    yminimum 62
    padding (24, 14, 24, 16)
    keyboard_focus True
style phone_reply_button_text is phone_text:
    size 23
    color "#2B2F38"
    hover_color "#FFFFFF"
    hover_underline True
    text_align 0.5
    xalign 0.5
    line_spacing 5
# 휴대폰 옆 버튼(목업 03): 동그란 아이보리 아이콘 + 흰 글자.
style phone_side_button is button:
    background None
    hover_background None
    padding (78, 14, 10, 14)
    yminimum 64
style phone_side_button_text is phone_text:
    size 25
    color "#FFFFFF"
    hover_color "#FFE3E8"
    outlines [(2, "#1B0F1666", 0, 1)]
    yalign 0.5
style phone_archive_button is phone_reply_button:
    xfill False
    yminimum 0
    padding (22, 8, 22, 10)
style phone_archive_button_text is phone_reply_button_text:
    size 20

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
    add Solid("#1B0F168C")

    frame:
        at (silk_phone_rise if (silk_motion_on() and silk_phone_fresh_now and not archive and not renpy.is_in_test()) else silk_still)
        # 휴대폰 테두리: C 묶음 gui_phone_frame(custom_gui.rpy의 gx_phone_frame).
        xalign 0.5 yalign 0.5 xsize 623 ysize 1043 padding (22, 22)
        background gx_phone_frame
        frame:
            xsize 579 ysize 999 padding (0, 0)
            background silk("flat", "#FBF7F2", 30)
            # 상태 표시줄
            text phone_status_time(location) xpos 36 ypos 20 size 21 color "#2B2F38"
            add "gui/window/phone_status.svg" xpos 435 ypos 21 xysize (111, 23)
            add silk("flat", "#1B0F16", 6) xalign 0.5 ypos 18 xysize (96, 24)
            # 대화 상대
            use window_phone_avatar(66, 27, 63, selected)
            text phone_names(selected) xpos 108 ypos 63 size 32 font "fonts/Jua-Regular.ttf" color "#2B2F38"
            add silk("flat", ("#E46A7B" if (waiting and not archive) else "#B7A8D6"), 5, size=(10, 10)) xpos 111 ypos 111
            text phone_subtitle(selected, archive, waiting and selected == phone_active_contact) xpos 128 ypos 102 size 20 color ("#C2416A" if (waiting and not archive) else "#626977")
            if archive:
                textbutton "닫기" id "phone_archive_close" xanchor 1.0 xpos 552 ypos 69 action Hide("office_phone_archive") style "phone_archive_button"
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
                            text name size 20 yalign 0.5 color ("#C2416A" if selected == contact else "#6F7480")
                            if phone_unread(contact):
                                add silk("flat", GX_ROSE, 4) xysize (11, 11) yalign 0.2
            add Solid("#E6DED6") xpos 0 ypos (chat_top - 1) xysize (579, 2)
            # 대화 내용(목업 03: 옅은 회청색 바탕)
            add Solid("#DDE3EC") xpos 0 ypos chat_top xsize 579 ysize message_height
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
                                background silk("flat", "#C9D1DD", 11)
                                text moment size 18 color "#4E5A6A" xmaximum 390 text_align 0.5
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
                                    text ("리아 · 함께 보낸 메시지" if mine else phone_names(selected)) size 18 color "#4E5A6A" xalign (1.0 if mine else 0.0)
                                frame:
                                    xmaximum 393 padding (20, 13, 20, 14)
                                    background silk("flat", ("#FFE36E" if mine else "#FFFFFF"), 18)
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
                                                    hbox:
                                                        spacing 10 yalign 0.5
                                                        add silk("icon", "album", "#A53858", size=(24, 24)) yalign 0.5
                                                        vbox:
                                                            spacing 2
                                                            text PHONE_MEDIA[media]["title"] size 20 color "#2B2F38"
                                                            text "첨부 사진 · 눌러서 보기" size 17 color "#915168"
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
            vbar value YScrollValue("phone_messages") style "phone_scrollbar" xpos 560 ypos (chat_top + 15) ysize (message_height - 30)
            # 아래 판: 윗모서리가 둥근 아이보리 판이 대화 영역 끝을 살짝 덮는다.
            add gx_soft("#FBF7F2", 1.0, "#E6DED6", 1.5, r=24, shadow=False) xpos 0 ypos (below - 12) xysize (579, 999 - below + 12)

            # 아래쪽: 답장 / 다음 / 안내
            if archive:
                $ photos = [row["media"] for row in contact_rows if row.get("media")]
                text "이 회차에서 받은 메시지만 표시합니다." xpos 33 ypos (below + 24) size 20 color "#626977"
                if photos:
                    textbutton "최근 사진 다시 보기":
                        id "phone_archive_photo"
                        xpos 30 ypos (below + 66) style "phone_archive_button"
                        action [Function(phone_note_photo, photos[-1]), Show("office_phone_photo", media=photos[-1])]
            elif selected != phone_active_contact:
                text (phone_names(phone_active_contact) + " 대화가 기다리고 있어요.") xpos 33 ypos (below + 24) size 21 xmaximum 510 color "#626977"
                textbutton "진행 중인 대화로 돌아가기" xpos 30 ypos (below + 66) action SetLocalVariable("selected", phone_active_contact) style "phone_send_button"
            elif waiting:
                frame:
                    xpos 27 ypos (below + 33) xsize 348 ysize 63 padding (24, 0)
                    background gx_soft("#FFFFFF", 0.98, "#E3DAD2", 1.5, r=40, shadow=False)
                    text (phone_names(phone_active_contact) + " 님이 입력 중…") size 21 color "#626977" yalign 0.5
                textbutton "바로 보기" id "phone_next" xanchor 1.0 xpos 555 ypos (below + 30) action Return("next") style "phone_send_button"
            elif replies:
                hbox:
                    xalign 0.5 ypos (below + 12) spacing 10
                    text "·:" size 18 color "#E3A6B1" yalign 0.5
                    text "답장 고르기" size 20 color "#6F7480" yalign 0.5
                    text ":·" size 18 color "#E3A6B1" yalign 0.5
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
                vbar value YScrollValue("phone_replies") style "phone_scrollbar" xpos 560 ypos (below + 51) ysize 255
            else:
                frame:
                    xpos 27 ypos (below + 33) xsize 348 ysize 63 padding (24, 0)
                    background gx_soft("#FFFFFF", 0.98, "#E3DAD2", 1.5, r=40, shadow=False)
                    text "눌러서 다음 메시지" size 21 color "#626977" yalign 0.5
                # 글꼴에 ▸ 글자가 없어 네모로 나오므로, 화살표는 코드로 그린 아이콘을 오른쪽에 붙인다.
                textbutton "다음" id "phone_next" xanchor 1.0 xpos 555 ypos (below + 30) action Return("next") style "phone_send_button" right_padding 54 foreground Transform(silk("icon", "skip", "#FFFFFF", size=(20, 20)), xpos=1.0, xanchor=1.0, xoffset=-26, yalign=0.5) alt "다음 메시지"
            add silk("flat", "#2B2F38", 2) xalign 0.5 ypos 977 xysize (165, 6)

    vbox:
        xpos 1293 ypos 640 spacing 14
        if not archive:
            use phone_side_item("되돌리기", "rollback", Rollback())
        use phone_side_item("저장", "save", ShowMenu("save"))
        use phone_side_item("불러오기", "load", ShowMenu("load"))
        use phone_side_item("설정", "prefs", ShowMenu("preferences"))

screen phone_side_item(label, icon, action):
    textbutton label:
        style "phone_side_button"
        action action
        foreground Fixed(gx_soft("#FBF7F2", 0.92, "#E3DAD2", 1.5, r=32, shadow=False), Transform(silk("icon", icon, "#4A4F5A", size=(28, 28)), align=(0.5, 0.5)), xysize=(64, 64), yalign=0.5)
        hover_foreground Fixed(gx_soft("#FDEBEE", 1.0, GX_ROSE, 2.0, r=32, shadow=False), Transform(silk("icon", icon, "#C2416A", size=(28, 28)), align=(0.5, 0.5)), xysize=(64, 64), yalign=0.5)

style phone_scrollbar is vscrollbar:
    xsize 6
    base_bar Solid("#00000000")
    thumb silk("flat", "#B9C0CC", 3)
    unscrollable "hide"

screen window_phone_avatar(diameter, left=0, top=0, contact=None):
    # 승인된 프로필 그림이 생기기 전까지는 인물 색 동그라미에 이름 첫 글자.
    $ avatar_name = phone_names(contact) if contact else ""
    # 목업 03: 큰 자리(대화 상대)는 얼굴 그림 동그라미, 작은 자리는 옅은 인물 색 동그라미에 첫 글자.
    $ avatar_face = progression_face(contact) if (contact and diameter >= 60 and contact in ("ria", "jihyun", "yujin", "seoyun")) else None
    fixed:
        xpos left ypos top
        xysize (diameter, diameter)
        if avatar_face:
            add silk("flat", "#E3DAD2", diameter // 2) xysize (diameter, diameter)
            add Transform(avatar_face, xysize=(diameter - 4, diameter - 4)) align (0.5, 0.5)
        else:
            add silk("flat", (silk_tag_color(avatar_name) if contact else "#C1CFDB"), diameter // 2) xysize (diameter, diameter) alpha (0.38 if contact else 1.0)
            add silk("flat", "#FFFFFF", diameter // 2) xysize (diameter, diameter) alpha (0.35 if contact else 0.0)
            if contact:
                text avatar_name[1:2] font "fonts/Jua-Regular.ttf" size int(diameter * 0.48) color silk_tag_color(avatar_name) xalign 0.5 yalign 0.5 outlines []

screen office_phone_photo(media):
    style_prefix "phone"
    modal True
    zorder 150
    key "game_menu" action Hide("office_phone_photo")
    add Solid("#1B0F16C8")
    frame:
        xalign 0.5 yalign 0.5 xsize 1320 ysize 906 padding (42, 36)
        background gx_soft(GX_IVORY, 0.98, "#E3DAD2", 1.5, r=26)
        vbox:
            spacing 21
            text PHONE_MEDIA[media]["title"] size 34 color "#2B2F38"
            fixed:
                xsize 1236 ysize 663
                if phone_media_ready(media):
                    add Transform(PHONE_MEDIA[media]["path"], xysize=(1236, 663), fit="contain") xalign 0.5 yalign 0.5
                else:
                    add silk("flat", "#EFE9E3", 16) xysize (1236, 663)
                    vbox:
                        xalign 0.5 yalign 0.5 spacing 24
                        add silk("icon", "album", "#B5ABA3", size=(56, 56)) xalign 0.5
                        text "사진 준비 중" size 46 xalign 0.5 color "#2B2F38"
                        text "실제 이미지가 들어오면 이 자리에서 확대됩니다." size 30 color "#6F7480"
                        text "빈 자리는 사진 감상 완료로 기록하지 않습니다." size 24 color "#626977"
            textbutton "대화로 돌아가기" id "phone_photo_close" action Hide("office_phone_photo") text_size 30 xalign 0.5

label phone_deliver(mid, sender, body, media=None, important=False, contact="ria"):
    $ phone_active_contact = contact
    if important and persistent.phone_typing_enabled and not getattr(_preferences, "reduced_motion", False) and not renpy.is_skipping():
        call screen office_phone(waiting=True)
    $ phone_add(mid, sender, body, media, contact)
    $ _dm_sfx = "dm_send" if sender in ("dohyun", "ria_shared") else "dm_receive"
    $ silk_sfx(_dm_sfx if renpy.loadable("audio/sfx/%s.ogg" % _dm_sfx) else "phone")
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
    # 아침 식탁 사진 파일이 아직 없으면 사진 없이 글만 보낸다(배포판에 '사진 준비 중' 자리를 띄우지 않는다).
    if phone_media_ready("ria_r08_breakfast"):
        if memory.get("ria_r07_intimacy") == "shared":
            call phone_deliver("r08_photo", "ria", ri("아침 사진 이제야 보내네~ 잘 구운 쪽 줬으니까 다음엔 네가 골라 줘!", "아침 사진 이제야 보내네요~ 잘 구운 쪽 드렸으니까 다음엔 도현 씨가 골라 주세요!"), media="ria_r08_breakfast")
        else:
            call phone_deliver("r08_photo", "ria", ri("오늘의 추천 코스 인증~ 빵은 내가 골랐어!", "오늘의 추천 코스 인증~ 빵은 제가 골랐어요!"), media="ria_r08_breakfast")
    elif memory.get("ria_r07_intimacy") == "shared":
        call phone_deliver("r08_photo", "ria", ri("아까 잘 구운 쪽 줬으니까 다음엔 네가 골라 줘! 빵집은 내가 찜해 둘게~", "아까 잘 구운 쪽 드렸으니까 다음엔 도현 씨가 골라 주세요! 빵집은 제가 찜해 둘게요~"))
    else:
        call phone_deliver("r08_photo", "ria", ri("오늘 아침은 동네 빵집 추천 코스~ 빵은 내가 골랐어!", "오늘 아침은 동네 빵집 추천 코스예요~ 빵은 제가 골랐어요!"))
    call phone_deliver("r08_laundry_route", "ria", ri("지도에 그 세탁소 저장했어. 다음엔 길 알면서도 같이 걷자고 할게~", "지도에 그 세탁소 저장했어요. 다음엔 길 알면서도 같이 걷자고 할게요~"))
    call phone_deliver("r08_question", "ria", ri("오늘 뭐 해? 나는 빨래 돌리고 나면 특별한 일 없어.", "오늘 뭐 하세요? 저는 빨래 돌리고 나면 특별한 일 없어요."))
    $ phone_context = "r08_reply"
    $ progression_enter("ria_r08_phone_conversation.choice01")
    $ progression_checkpoint("ria_r08_phone_conversation.choice01")
    call screen office_phone(replies=[("miss", "보고 싶다고 짧게 답한다."), ("evening", "오늘 할 일을 나누고 저녁 연락을 제안한다."), ("small_memory", "어제 좋았던 작은 순간을 하나 골라 보낸다.")])
    $ remember("ria_r08_reply", _return)
    $ bond_moment("ria", 2, "리아와 아침 인사를 나눴어요.")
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
        if memory.get("ria_o01_guess") == "hint":
            call phone_deliver("r08_lunch", "ria", ri("점심은 국수! 이번엔 힌트 달라기 전에 알려 줬다~", "점심은 국수! 이번엔 힌트 달라고 하시기 전에 알려 드렸어요~"))
        else:
            call phone_deliver("r08_lunch", "ria", ri("참, 오늘 점심은 나도 국수! 지난번 네 거 보고 생각났어.", "참, 오늘 점심은 저도 국수요! 지난번 드시는 거 보고 생각났어요."))
        call phone_deliver("r08_lunch_reply", "dohyun", ri("덮밥에 걸 뻔했네. 맛있게 먹어.", "덮밥에 걸 뻔했네요. 맛있게 드세요."))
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
    call phone_deliver("ria_disclosure_1", "ria_shared", ri("언니, 도현이 옆에 있어. 우리 둘 사귀어! 같이 얘기하고 싶었어. 아직은 언니만 알아 줘~", "언니, 나 도현 씨랑 사귀어. 우리 둘이 같이 알려 주고 싶어서 보냈어! 다른 사람들한테는 아직 말하지 말아 줘~"), contact="seoyun")
    call phone_deliver("ria_disclosure_2", "seoyun", "어머 둘이 드디어 말해 주네~ 축하해!!\n다른 사람들한텐 너희가 얘기할 때까지 비밀로 할게", contact="seoyun", important=True)
    call phone_deliver("ria_disclosure_3", "seoyun", "리아야 데이트 일정까지 캠페인처럼 빡빡하게 짜진 말고 ㅋㅋ\n도현 씨도 즐거운 저녁 보내요 :)", contact="seoyun")
    call phone_deliver("ria_disclosure_4", "dohyun", "감사합니다 서윤 씨 ㅎㅎ 오늘은 저녁만 같이 만들려고요", contact="seoyun")
    $ phone_active_contact = "ria"
    return
label jihyun_r08_interactive_phone:
    $ phone_active_contact = "jihyun"
    call phone_deliver("jh_r08_extra_q", "jihyun", "잠깐, 하나만 더. 내일 회사에서 마주치면 표정 어떡할 거야?", contact="jihyun", important=True)
    $ phone_context = "jihyun_r08_extra"
    if renpy.is_in_test() and not getattr(store, "test_manual_extra_reply", False):
        $ _jh_reply = "tease"
    else:
        call screen office_phone(replies=[("tease", "팀장님 말고 지현 씨라고 실수할지도요."), ("secret", "쿨한 척 지나가고 몰래 톡 보낼게요."), ("honest", "솔직히 웃음 참기 힘들 것 같아요.")])
        $ _jh_reply = _return
    $ remember("jihyun_r08_extra_reply", _jh_reply)
    $ phone_context = None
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
    $ phone_context = "yujin_r08_extra"
    if renpy.is_in_test() and not getattr(store, "test_manual_extra_reply", False):
        $ _yj_reply = "direct"
    else:
        call screen office_phone(replies=[("direct", "유진 씨 답장 기다리느라 아무것도 못 했어요."), ("bold", "약속까지 너무 먼데, 내일 점심에 5분만 볼래요?"), ("sweet", "저도 달력에 벌써 별표 쳐 뒀어요.")])
        $ _yj_reply = _return
    $ remember("yujin_r08_extra_reply", _yj_reply)
    $ phone_context = None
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
    $ phone_context = "seoyun_r08_extra"
    if renpy.is_in_test() and not getattr(store, "test_manual_extra_reply", False):
        $ _sy_reply = "tease"
    else:
        call screen office_phone(replies=[("tease", "조금 삐졌어요. 수요일에 제대로 풀어 주세요."), ("pierce", "숨기는 게 있을 때 웃는 거, 이제 좀 보여요."), ("call", "안 삐졌어요. 그냥 목소리 듣고 싶어서요.")])
        $ _sy_reply = _return
    $ remember("seoyun_r08_extra_reply", _sy_reply)
    $ phone_context = None
    if _sy_reply == "tease":
        $ award_once("sy_r08_phone_bonus", "seoyun", 2)
        call phone_deliver("sy_r08_extra_a1", "dohyun", "조금 삐졌어요. 수요일에 제대로 풀어 주세요.", contact="seoyun")
        call phone_deliver("sy_r08_extra_b1", "seoyun", "어머, 도현이 삐졌다고 직접 말하네?\n좋아, 수요일에 아주 톡톡히 풀어 줄게~", contact="seoyun", important=True)
    elif _sy_reply == "pierce":
        $ award_once("sy_r08_phone_bonus", "seoyun", 2)
        call phone_deliver("sy_r08_extra_a2", "dohyun", "서윤 씨가 숨기는 게 있을 때 웃는 거, 이제 좀 보여요.", contact="seoyun")
        call phone_deliver("sy_r08_extra_b2", "seoyun", "…너 진짜 눈치 너무 빨라졌다. 밤에 그런 직구 던지는 거 반칙이야.", contact="seoyun", important=True)
    else:
        $ award_once("sy_r08_phone_bonus", "seoyun", 1)
        call phone_deliver("sy_r08_extra_a3", "dohyun", "안 삐졌어요. 그냥 잠들기 전에 목소리 듣고 싶어서요.", contact="seoyun")
        call phone_deliver("sy_r08_extra_b3", "seoyun", "그래? 그럼 딱 5분만 전화할래? 지금 걸게, 받아~", contact="seoyun", important=True)
    return
