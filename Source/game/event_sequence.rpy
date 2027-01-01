default event_cut_active = False
default event_cut_cursor = 0
default event_presentations = {}
default event_intro_expression_ready = False
default event_main_reached = False
default event_line = 0
# 검사에서는 본장면 대사를 한 줄씩 넘기지 않는다(기존 컷 이동 검사 유지). 대사 검사는 이 값을 켠다.
default event_text_in_test = False

init python:
    # R15 코스프레: 공통 두 벌(바니걸·간호사) + 히로인 전용 한 벌(리아 치어리더, 지현 차이나드레스, 유진 메이드, 서윤 여경찰)
    COSTUME_NAMES = {"bunny": "바니걸", "nurse": "간호사", "cheer": "치어리더", "qipao": "차이나드레스", "maid": "메이드", "police": "여경찰"}
    import json
    with renpy.file("event_assets.json") as event_manifest_file:
        event_assets = json.load(event_manifest_file)
    with renpy.file("event_story.json") as event_story_file:
        event_story = json.load(event_story_file)
    # 본장면(CG1~3) 대사: Docs/adult/grok-adult-scenes-v003b.json을 그대로 복사한 파일.
    # 리아 장면은 [반말, 존댓말] 두 벌, '도현'은 화면에 나갈 때 플레이어 이름으로 바뀐다.
    with renpy.file("event_main_text.json") as event_main_file:
        event_main_text = {s["id"]: s for s in json.load(event_main_file)}

    def event_main_key(event_id, variant):
        if variant == "cosplay":
            return "%s:cosplay:%s" % (event_id, renpy.store.memory.get(event_id.split("_")[0] + "_r15_costume"))
        return event_id + ":" + variant

    def event_main_lines(event_id, variant, page):
        if page["kind"] != "main":
            return []
        if renpy.is_in_test() and not renpy.store.event_text_in_test:
            return []
        scene = event_main_text.get(event_main_key(event_id, variant))
        if not scene or page["part_index"] > len(scene["main"]):
            return []
        return scene["main"][page["part_index"] - 1]["lines"]

    def event_play_text_scene(key, heroine):
        """대본 안에서 이어지는 본장면(리아 모텔): 대사창으로 한 줄씩 보여 준다."""
        if renpy.is_in_test() and not renpy.store.event_text_in_test:
            return
        scene = event_main_text.get(key)
        if not scene:
            return
        previous_cut = renpy.store.event_cut_active
        for part in scene["main"]:
            picture = event_cg_plan.get("text_scene_art", {}).get(key, {}).get(str(part["cg"]))
            show_picture = picture and renpy.loadable(picture)
            if show_picture:
                renpy.store.event_cut_active = True
                renpy.show_screen("event_text_art", picture=picture)
            for kind, value in part["lines"]:
                who = {"heroine": heroine, "dohyun": renpy.store.d}.get(kind)
                renpy.say(who, event_line_text(value).replace("[", "[["))
            if show_picture:
                renpy.hide_screen("event_text_art")
                renpy.store.event_cut_active = previous_cut

    def event_line_text(value):
        # JSON 목록은 Ren'Py의 list(되돌리기용)와 다른 형이라 문자열 여부로 가른다.
        return value if isinstance(value, str) else ri(*value)

    def event_finish(event_id, variant, status):
        key = event_id + ":" + variant
        previous = event_presentations.get(key, {})
        renpy.store.event_presentations = dict(event_presentations, **{key: dict(previous, status=status)})

screen event_text_art(picture):
    # Keep both the standard say window and the compact replay window clear.
    zorder -1
    add Solid("#18131d")
    add picture xcenter 960 ycenter 324 xysize (1088, 612) fit "contain"

label event_sequence(event_id, variant):
    $ dialogue_cg_begin()
    $ event_cut_cursor = 0
    $ event_cut_active = True
    $ event_intro_expression_ready = False
    $ event_main_reached = False
    $ renpy.config.skipping = None
    while event_cut_cursor < len(event_pages(event_id, variant)):
        $ event_record_current(event_id, variant, event_cut_cursor)
        if event_pages(event_id, variant)[event_cut_cursor]["kind"] == "main":
            $ event_main_reached = True
        $ event_line = 0
        call screen event_cut(event_id, variant, event_cut_cursor)
        $ progression_observe_cut(event_id, variant, event_cut_cursor)
        if _return == "skip":
            $ event_finish(event_id, variant, "skipped_presentation")
            $ event_cut_cursor = len(event_pages(event_id, variant))
        elif _return == "previous":
            $ event_cut_cursor = max(0, event_cut_cursor - 1)
        else:
            $ event_cut_cursor += 1
            if event_cut_cursor == len(event_pages(event_id, variant)):
                $ event_finish(event_id, variant, "completed")
    $ event_cut_active = False
    return

screen event_cut(event_id, variant, cursor):
    style_prefix "event"
    modal True
    zorder 90
    $ event = event_assets[event_id]
    $ pages = event_pages(event_id, variant)
    $ page = pages[cursor]
    $ beat = event_story[event_id][variant][page["story_index"]] if page["story_index"] is not None else None
    $ expression = page["kind"] == "intro" and cursor == 2 and event_intro_expression_ready
    $ resolved = event_intro_asset(event_id, variant, expression) if beat else None
    $ after_path = event_after_path(event_id, variant) if page["kind"] == "after" else None
    if after_path:
        $ resolved = dict(resolved or {}, path=after_path)
    $ has_art = bool(resolved and resolved["path"])
    $ part_name = {"intro": "도입", "main": "본장면", "after": "이후 대화"}[page["kind"]]
    $ outfit_name = {"casual": "익숙한 사복", "special": "특별한 날의 옷", "home": "편한 생활복", "cosplay": "선택한 특별 의상"}[variant]
    if variant == "cosplay":
        $ outfit_name = COSTUME_NAMES.get(memory.get(event_id.split("_")[0] + "_r15_costume"), outfit_name)
    if page["kind"] == "intro" and cursor == 2 and not event_intro_expression_ready:
        timer 0.65 action Function(event_show_intro_expression, event_id, variant, cursor)
    add Solid("#18131d")
    $ main_art = page["kind"] == "main" and bool(event_resolve_cg(event_id, variant, page["asset_id"])["path"])
    if main_art:
        $ room_owner = event_id.split("_")[0]
        $ room_name = "seoyun_studio" if room_owner == "seoyun" else room_owner + "_home"
        $ room_path = "images/bg/bg_" + room_name + ".jpg"
        if renpy.loadable(room_path):
            add room_path xysize (1920, 1080)
            add Solid("#130e1bb8")
    elif page["kind"] == "main":
        $ _shy_asset = event_intro_asset(event_id, variant, True)["path"]
        $ _base_asset = event_intro_asset(event_id, variant, False)["path"]
        $ _after_asset = event_after_path(event_id, variant)
        $ backdrop = (_shy_asset or _base_asset) if page["part_index"] == 1 else ((_after_asset or _shy_asset or _base_asset) if page["part_index"] == 3 else (_base_asset or _shy_asset or _after_asset))
        if backdrop:
            $ _zoom_lv = (1.07, 1.14, 1.09)[min(2, max(0, page["part_index"] - 1))]
            add Transform(backdrop, xysize=(1920, 1080), zoom=_zoom_lv, xalign=0.5, yalign=0.28, matrixcolor=BrightnessMatrix(-0.08) * TintMatrix("#ffe6ee")) at (silk_still if renpy.is_in_test() else silk_cg_kenburns)
            add Solid("#14091278") xysize (1920, 480) ypos 600
    add Solid("#2a1b2a44") xysize (1920, 180)
    add Solid("#0c080c66") xysize (1920, 260) ypos 820
    $ full_art = has_art and page["kind"] != "main"
    if full_art:
        # 도입·이후 대화: 그림을 화면 가득, 글은 아래에 반투명 판으로 얹는다.
        add resolved["path"] xysize (1920, 1080)
        add Solid("#120c10a8") xysize (1920, 420) ypos 660
        frame:
            xpos 60 ypos 39 padding (24, 12) background Solid("#120c10b0")
            hbox:
                spacing 21
                text (event["title"] + "  ·  " + part_name + " " + str(page["part_index"]) + " / " + str(page["part_count"])) size 30 color "#f0dccd" substitute False
                text outfit_name size 27 color "#e4cfc9" yalign 0.5
    elif main_art:
        vbox:
            xpos 48 ypos 120 xsize 340 spacing 20
            text event["title"] size 40 color "#f0dccd"
            text part_name size 32 color "#e6cdb9"
            text outfit_name size 30 color "#e4cfc9"
    else:
        text (event["title"] + "  ·  " + part_name + " " + str(page["part_index"]) + " / " + str(page["part_count"])):
            xpos 90 ypos 120 size 45 color "#e6cdb9"
        text outfit_name xpos 90 ypos 186 size 32 color "#e4cfc9"
    $ mlines = event_main_lines(event_id, variant, page)
    $ line_i = min(event_line, len(mlines) - 1) if mlines else 0
    $ next_action = SetVariable("event_line", line_i + 1) if mlines and line_i < len(mlines) - 1 else Return("next")
    $ prev_action = SetVariable("event_line", line_i - 1) if mlines and line_i > 0 else (Return("previous") if cursor > 0 else NullAction())
    if not renpy.is_in_test():
        button:
            xysize (1920, 900)
            background None
            action next_action
    if page["kind"] == "main":
        use event_main_panel(event_id, variant, page)
    if mlines:
        $ kind, value = mlines[line_i]
        $ accent = "#f3a7bb" if kind == "heroine" else ("#a9c8f0" if kind != "narration" else "#d8b48a")
        add Solid(accent + "cc") xpos 90 ypos 645 xysize (6, 225)
        frame:
            id "event_main_line"
            xpos 96 ypos 645 xsize 1734 ysize 225 padding (42, 24)
            background Solid("#18131de8")
            vbox:
                spacing 12
                if kind == "narration":
                    text event_line_text(value) size 35 color "#e4cfc9" italic True substitute False
                else:
                    text (phone_names(event_id.split("_")[0]) if kind == "heroine" else "도현") size 33 color ("#f3a7bb" if kind == "heroine" else "#a9c8f0") substitute False
                    text event_line_text(value) size 39 color "#FFFFFF" substitute False
            text (str(line_i + 1) + " / " + str(len(mlines))) size 24 color "#b9a5aa" xalign 1.0 yalign 1.0
    if beat:
        if not full_art:
            add Solid("#d8b48a88") xpos 90 ypos 261 xysize (1740, 2)
        frame:
            xpos 90 ypos (681 if full_art else 261) xsize 1740 ysize (219 if full_art else 608)
            background (None if full_art else Solid("#231a26ee")) padding ((0, 0) if full_art else (45, 38))
            vbox:
                spacing (9 if full_art else 23)
                if not full_art:
                    text beat["title"] size 45 color "#e6cdb9" substitute False
                text beat["narration"] size (30 if full_art else 35) color "#e4cfc9" substitute False
                text (phone_names(event_id.split("_")[0]) + "  " + (beat["heroine"] if "heroine" in beat else ri(*beat["ria"]))) size (35 if full_art else 39) color "#FFFFFF" substitute False
                text ("도현  " + ri(*beat["dohyun"])) size (35 if full_art else 39) color "#FFFFFF" substitute False
                if not has_art:
                    text ("표정 변화 자리 · 그림 준비 중" if expression else "장면 대본 미리보기 · 그림 준비 중") size 27 color "#cdb7b9"
    hbox:
        xpos 90 ypos 915 spacing 30
        textbutton "이전 컷" id "cut_previous" action prev_action sensitive (cursor > 0 or line_i > 0) text_size 35
        textbutton ("다음 대사" if mlines and line_i < len(mlines) - 1 else ("다음 컷" if cursor < len(pages) - 1 else "장면 마치기")):
            id "cut_next"
            action next_action
            text_size 35
        textbutton "연출 건너뛰기" id "cut_skip" action Return("skip") text_size 35
    text "좌우 화살표로 이동 · Enter로 다음 · 위 메뉴에서 저장 가능" xpos 90 ypos 1025 size 27 color "#cdb7b9"
    key "K_LEFT" action prev_action
    key "K_RIGHT" action next_action
    key "K_RETURN" action next_action
    key "K_SPACE" action next_action
