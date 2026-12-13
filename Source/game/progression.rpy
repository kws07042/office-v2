# Optional systems candidate. Existing story gates, trust_ria and save signing remain.
default progression_state = {"schema": 1, "bonus": {"ria": 0, "jihyun": 0, "yujin": 0, "seoyun": 0}, "ledger": [], "visited": [], "current": None}
default progression_checkpoint_warning = False
default persistent.progression_seen_nodes = []
default persistent.progression_seen_assets = []
default persistent.progression_endings = []
default persistent.progression_replays = []
default persistent.progression_checkpoints = {}
default persistent.progression_checkpoint_enabled = True
default persistent.progression_show_numbers = True

init -10 python:
    import json
    import progression_model as pm
    with renpy.file("progression_nodes.json") as progression_nodes_file:
        PROGRESSION_NODES = json.load(progression_nodes_file)
    PROGRESSION_BUILD = "d1f212f-seoyun-v002"
    PROGRESSION_NODE_MAP = {row["id"]: row for row in PROGRESSION_NODES}
    PROGRESSION_CATALOG = []
    PROGRESSION_SPRITES = {}
    for field in ("progression_seen_nodes", "progression_seen_assets", "progression_endings", "progression_replays"):
        renpy.register_persistent(field, pm.merge_unlocked)

init 10 python:
    PROGRESSION_CATALOG = pm.asset_catalog(event_cg_plan)

    def progression_in_replay():
        return bool(getattr(renpy.store, "_in_replay", None))

    def progression_relation(who):
        return pm.relation_value(memory, progression_state, who)

    def progression_apply(choice_id, who, affection_delta=0, relation_delta=0):
        if progression_in_replay():
            return
        state, points = pm.apply_choice(progression_state, affinity, choice_id, who, affection_delta, relation_delta)
        renpy.store.progression_state = state
        renpy.store.affinity = points

    def progression_enter(node_id):
        if progression_in_replay() or node_id not in PROGRESSION_NODE_MAP:
            return
        who = PROGRESSION_NODE_MAP[node_id]["heroine"]
        if who != "common" and active_route != who:
            return
        if who != "common" and not dating and any(("_r" + str(n).zfill(2)) in node_id for n in range(5, 17)):
            return
        renpy.store.progression_state = pm.visit(progression_state, node_id)
        persistent.progression_seen_nodes = pm.merge_unlocked(persistent.progression_seen_nodes, [node_id], [])

    def progression_checkpoint(node_id):
        # Full native engine save, not a hand-maintained subset of variables.
        # One fixed reserved slot per known node, never manual save slots 1..4.
        if (progression_in_replay() or not persistent.progression_checkpoint_enabled
                or node_id not in PROGRESSION_NODE_MAP or renpy.in_rollback()
                or progression_state.get("current") != node_id):
            return
        slot = "flow-" + node_id
        try:
            renpy.save(slot, extra_info="스토리 기록 · " + node_id,
                       extra_json={"progression_build": PROGRESSION_BUILD, "node": node_id})
        except Exception:
            # Failure must not interrupt the story or publish a broken checkpoint.
            if not progression_checkpoint_warning:
                renpy.notify("스토리 기록 저장 실패 · 일반 저장은 별도로 이용해 주세요.")
                renpy.store.progression_checkpoint_warning = True
            return
        marks = dict(persistent.progression_checkpoints or {})
        marks[node_id] = PROGRESSION_BUILD
        persistent.progression_checkpoints = marks

    def progression_loadable(node_id):
        if node_id not in PROGRESSION_NODE_MAP:
            return False
        if (persistent.progression_checkpoints or {}).get(node_id) != PROGRESSION_BUILD:
            return False
        return renpy.can_load("flow-" + node_id)

    def progression_note_ending():
        if progression_in_replay():
            return
        if ending in pm.ENDINGS:
            persistent.progression_endings = pm.merge_unlocked(persistent.progression_endings, [ending], [])

    def progression_ending_ids():
        result = list(persistent.progression_endings or [])
        legacy = {"colleague": "local_colleague_ending", "ria_good": "local_ria_ending", "jihyun_good": "local_jihyun_ending", "yujin_good": "local_yujin_ending", "seoyun_good": "local_seoyun_ending"}
        for ending_id, field in legacy.items():
            if getattr(persistent, field, False):
                result = pm.merge_unlocked(result, [ending_id], [])
        return result

    def progression_observe_cut(event_id, variant, cursor):
        if progression_in_replay():
            return
        page = event_pages(event_id, variant)[cursor]
        if page["kind"] == "main":
            resolved = event_resolve_cg(event_id, variant, page["asset_id"])
        else:
            expression = page["kind"] == "intro" and cursor == 2 and event_intro_expression_ready
            resolved = event_intro_asset(event_id, variant, expression)
        if resolved["path"]:
            persistent.progression_seen_assets = pm.observed_asset(
                persistent.progression_seen_assets, PROGRESSION_CATALOG,
                resolved["displayed_id"], resolved["path"],
                renpy.loadable(resolved["path"]))
        if page["kind"] == "after":
            key = event_id + ":" + variant
            persistent.progression_replays = pm.merge_unlocked(persistent.progression_replays, [key], [])

    def progression_gallery_rows(who, category):
        return [row for row in PROGRESSION_CATALOG
                if row["heroine"] == who and (category == "all" or row["category"] == category
                or (category == "special" and row["category"] == "adult" and row["stage"] == "special"))]

    def progression_asset_ready(row):
        return renpy.loadable(row["path"])

    def progression_asset_unlocked(row):
        return row["id"] in persistent.progression_seen_assets and progression_asset_ready(row)

    def progression_collection(who, category):
        rows = progression_gallery_rows(who, category)
        ready = [row["id"] for row in rows if progression_asset_ready(row)]
        return pm.collection(rows, persistent.progression_seen_assets, ready)

    def progression_route_progress(who):
        ids = [row["id"] for row in PROGRESSION_NODES if row["heroine"] == who and row["kind"] == "event"]
        return (sum(node in progression_state.get("visited", []) for node in ids), sum(node in persistent.progression_seen_nodes for node in ids), len(ids))

    def progression_replay_ready(event_id, variant):
        key = event_id + ":" + variant
        return key in persistent.progression_replays and key in event_cg_sets

    def progression_replay_scope(event_id, variant):
        return {"progression_replay_id": event_id, "progression_replay_variant": variant,
                "event_presentations": {}, "event_cut_active": False,
                "event_cut_cursor": 0, "event_intro_expression_ready": False,
                "event_main_reached": False, "speech_informal": speech_informal}

    def progression_after_load():
        updated = pm.migrate_state(progression_state)
        if updated != progression_state:
            renpy.store.progression_state = updated
            renpy.block_rollback()
        if (active_route == "seoyun" and not seoyun_revision_notice_shown
                and (memory.get("seoyun_marriage_revealed")
                     or memory.get("seoyun_marriage_state") == "married_cohabiting")):
            renpy.notify("서윤의 설정과 후반 이야기가 변경됐습니다. 새 흐름은 R02부터 읽어 주세요.")
            renpy.store.seoyun_revision_notice_shown = True
        # No CG or ending inference from affinity or legacy local_* flags.

    config.after_load_callbacks.append(progression_after_load)

label progression_replay_event:
    if progression_replay_ready(progression_replay_id, progression_replay_variant):
        call event_sequence(progression_replay_id, progression_replay_variant)
    $ renpy.end_replay()
    return

# 목업 05(우리의 기록): 왼쪽 단에 히로인 목록(동그란 얼굴 + 이름 + 관계 칩), 오른쪽 단에 거르개 알약과 내용,
# 아래에 관계 현황 카드(마음 · 관계 수치 막대). 동작과 viewport id(window_story·window_gallery)는 그대로 둔다.
init python:
    def progression_face(who):
        path = mg_portrait(who, "smile")
        if not renpy.loadable(path):
            return None
        return AlphaMask(mg_face_thumb(who), silk("flat", "#FFFFFF", 72, size=(144, 144)))

screen progression_person_row(who, person):
    $ on = (who == person)
    button:
        xysize (520, 150) padding (0, 0)
        background (gx_soft("#FCE6EA", 1.0, None, 1.5, r=10, shadow=False) if on else None)
        hover_background gx_soft("#FDF0F2", 1.0, None, 1.5, r=10, shadow=False)
        action SetScreenVariable("person", who)
        selected on
        alt phone_names(who)
        if on:
            add Solid(GX_ROSE) xysize (6, 150)
        $ face = progression_face(who)
        fixed:
            xpos 26 yalign 0.5 xysize (112, 112)
            add silk("flat", ("#E46A7B" if on else "#E3DAD2"), 56, size=(112, 112))
            if face:
                add Transform(face, xysize=(106, 106)) align (0.5, 0.5)
            else:
                add silk("flat", "#FBF7F2", 53, size=(106, 106)) align (0.5, 0.5)
                text phone_names(who)[1:2] size 40 color "#8A8F9A" align (0.5, 0.5)
        vbox:
            xpos 166 yalign 0.5 spacing 10
            text phone_names(who) font "fonts/Jua-Regular.ttf" size 36 color "#2B2F38"
            if not main_menu:
                frame:
                    padding (14, 4, 14, 6)
                    background silk("flat", ("#FFFFFF" if on else "#FCE4E8"), 14)
                    text relation_stage(who) size 18 color "#C2416A"
    add Solid("#E3DAD2") xsize 520 ysize 2

screen progression_bar(value, color):
    fixed:
        xysize (300, 12)
        add silk("flat", "#ECE5E0", 6) xysize (300, 12)
        if value > 0:
            add silk("flat", color, 6) xysize (max(12, int(300 * min(100, value) / 100.0)), 12)

screen progression_status_card(person):
    frame:
        xpos 640 ypos 880 xysize (1222, 164) padding (36, 22, 36, 20)
        background gx_soft("#FFF8F9", 0.98, "#F0D2D9", 1.5, r=22, pad=(14, 8, 14, 20))
        if main_menu:
            vbox:
                spacing 10
                text (phone_names(person) + " 관계 현황") size 28 color "#2B2F38"
                text "관계 상태는 게임을 진행하거나 저장을 불러온 뒤 확인할 수 있어요." size 22 color "#8A8F9A"
        else:
            $ mind = bond_mind(person)
            $ rel = progression_relation(person)
            $ current_count, total_count, route_count = progression_route_progress(person)
            $ col = progression_collection(person, "all")
            text (phone_names(person) + " 관계 현황") size 28 color "#2B2F38"
            add Solid("#F0D2D9") xpos 520 ypos 20 xysize (580, 2)
            add silk("heart", True, size=(22, 22)) xpos 1120 ypos 8
            hbox:
                ypos 62 spacing 70
                vbox:
                    spacing 10
                    hbox:
                        spacing 10
                        add silk("heart", True, size=(24, 24)) yalign 0.5
                        text "마음" size 23 color "#2B2F38" yalign 0.5
                        text (("%d / 100" % mind) if persistent.progression_show_numbers else relation_stage(person)) size 23 color "#6F7480" yalign 0.5
                    use progression_bar(mind, "#E46A7B")
                vbox:
                    spacing 10
                    hbox:
                        spacing 10
                        add silk("flat", "#A99BD0", 12, size=(22, 22)) yalign 0.5
                        text pm.STAT_NAMES[person] size 23 color "#2B2F38" yalign 0.5
                        text (("%d / 100" % rel) if persistent.progression_show_numbers else pm.relation_phase(rel)) size 23 color "#6F7480" yalign 0.5
                    use progression_bar(rel, "#A99BD0")
            text ("이 회차 %d / %d장면 · 회상 %d / %d" % (current_count, route_count, col["seen"], col["available"])) size 21 color "#6F7480" xalign 1.0 yalign 1.0

screen progression_hub(initial_tab="relations"):
    tag menu
    default tab = initial_tab
    default person = "ria"
    default category = "all"
    use badge_shell("progression_hub", "우리의 기록", "RELATIONSHIP & GALLERY RECORD")
    # 왼쪽 단: 히로인 목록
    vbox:
        xpos 40 ypos 318 spacing 0
        add Solid("#E3DAD2") xsize 520 ysize 2
        for who in pm.HEROES:
            use progression_person_row(who, person)
    # 오른쪽 단: 거르개 알약
    hbox:
        xpos 640 ypos 172 spacing 14
        textbutton "관계" action SetScreenVariable("tab", "relations") selected tab == "relations" style "badge_tab_button"
        textbutton "이야기" action SetScreenVariable("tab", "story") selected tab == "story" style "badge_tab_button"
        textbutton "CG · 회상" action SetScreenVariable("tab", "gallery") selected tab == "gallery" style "badge_tab_button"
        textbutton "결말" action SetScreenVariable("tab", "endings") selected tab == "endings" style "badge_tab_button"
    vbox:
        xpos 640 ypos 268 xsize 1222 spacing 12
        style_prefix "badge"
        if tab == "relations":
            text (phone_names(person) + " · " + pm.STAT_NAMES[person]) size 34 color "#2B2F38"
            if main_menu:
                text "관계 상태는 게임을 진행하거나 저장을 불러온 뒤 확인할 수 있어요." size 26
            else:
                if persistent.progression_show_numbers:
                    text ("마음 " + str(bond_mind(person)) + " / 100  ·  신뢰 " + str(bond_trust(person))) size 28
                    text (pm.STAT_NAMES[person] + " " + str(progression_relation(person)) + " / 100") size 28
                else:
                    text relation_stage(person) size 28
                    text (pm.STAT_NAMES[person] + " · " + pm.relation_phase(progression_relation(person))) size 26
                $ current_count, total_count, route_count = progression_route_progress(person)
                text ("이 회차 " + str(current_count) + " / " + str(route_count) + "장면 · 전체 방문 " + str(total_count)) size 23
                text "함께 나눈 말과 실제 행동을 바탕으로 한 관계 기록이에요." size 22 color "#8A8F9A"
                text "취향·의상·공개 여부·친밀한 장면을 미루는 선택에는 정답이 없어요." size 22 color "#8A8F9A"
                if person == "seoyun" and memory.get("seoyun_marriage_revealed"):
                    text "알게 된 사실과 지금의 선택을 기록해요. 신뢰 회복이나 미래 약속을 뜻하지 않아요." size 23 xmaximum 1180
            for special_n in (1, 2):
                text (("특별 장면 · " + SPECIAL_TITLES[person][special_n - 1]) if getattr(persistent, "special_%s_%d" % (person, special_n), False) else "특별 장면 · 잠김 — 마음이 더 가까워지면 열려요") size 22 color "#8A8F9A"
            hbox:
                spacing 12
                textbutton "정확한 관계 수치 표시" action ToggleField(persistent, "progression_show_numbers") selected persistent.progression_show_numbers text_size 22
                textbutton "이야기 재진입용 자동 기록" action ToggleField(persistent, "progression_checkpoint_enabled") selected persistent.progression_checkpoint_enabled text_size 22
            text "자동 기록은 노드마다 최근 한 개를 보관해요. 수동 저장 슬롯과 별개예요." size 20 color "#8A8F9A"
        elif tab == "story":
            text "공통 이야기 → 개인 루트 · 선택 이전 기록으로 돌아가기" size 28 color "#2B2F38"
            text "미발견 제목은 숨겨져요. 돌아가면 그 시점의 상태 전체를 불러와요." size 21 color "#8A8F9A"
            fixed:
                xsize 1222 ysize 480
                viewport:
                    id "window_story"
                    xsize 1190 ysize 480
                    mousewheel True draggable True arrowkeys True
                    vbox:
                        spacing 8
                        for node in PROGRESSION_NODES:
                            if node["heroine"] in ("common", person) and node["kind"] in ("event", "choice"):
                                $ discovered = node["id"] in persistent.progression_seen_nodes
                                $ restorable = discovered and progression_loadable(node["id"])
                                textbutton (("    └ " if node["kind"] == "choice" else "→ ") + node["title"] if discovered else "잠김 · 아직 만나지 않은 이야기"):
                                    xsize 1170 text_size 24
                                    action FileLoad("flow-" + node["id"], confirm=True, slot=True)
                                    sensitive restorable
                                if discovered and not restorable:
                                    text "방문 기록만 있어요 · 이 버전의 재진입 저장 없음" size 19 color "#8A8F9A"
                vbar value YScrollValue("window_story") style "badge_scroll" xpos 1212 ysize 480
        elif tab == "gallery":
            hbox:
                spacing 10
                for cat_key, cat_name in (("all", "전체"), ("general", "일반"), ("romance", "연애"), ("adult", "성인"), ("special", "특별"), ("ending", "엔딩")):
                    textbutton cat_name action SetScreenVariable("category", cat_key) selected category == cat_key text_size 21 padding (18, 8, 18, 10) yminimum 0
                null width 20
                textbutton "회상 갤러리 열기" action ShowMenu("gallery") style "badge_primary_button" text_size 21 padding (22, 8, 22, 10) yminimum 0
            $ summary = progression_collection(person, category)
            text ("감상 " + str(summary["seen"]) + " / 등록 " + str(summary["available"]) + " · 계획 " + str(summary["planned"]) + ("  ·  수집률 " + str(summary["percent"]) + "%" if summary["available"] else "")) size 21 color "#8A8F9A"
            if not summary["available"]:
                text "이 분류에 등록된 이미지가 아직 없어요." size 26 color "#2B2F38"
                text "등록된 장면을 감상하면 여기에서 다시 볼 수 있어요." size 21 color "#8A8F9A"
            else:
                fixed:
                    xsize 1222 ysize 400
                    vpgrid:
                        id "window_gallery"
                        xsize 1196 ysize 400
                        mousewheel True draggable True arrowkeys True
                        cols 4 spacing 18
                        for tile_index, row in enumerate(progression_gallery_rows(person, category)):
                            if progression_asset_ready(row):
                                $ unlocked = progression_asset_unlocked(row)
                                button:
                                    at (silk_tile_in(tile_index) if silk_motion_on() else silk_still)
                                    xsize 283 ysize 186 padding (8, 8)
                                    background gx_slot_card
                                    hover_background gx_slot_card_hover
                                    insensitive_background gx_gallery_locked
                                    action Show("progression_cg_view", asset_id=row["id"])
                                    sensitive unlocked
                                    if unlocked:
                                        vbox:
                                            spacing 6
                                            fixed:
                                                xysize (267, 136)
                                                add row["path"] xysize (267, 136) fit "cover"
                                                if silk_motion_on():
                                                    add silk("heart", True, size=(21, 21)) xalign 1.0 yalign 0.0 at silk_tile_spark(tile_index)
                                            text (row["event_id"].upper() + " · " + row["outfit"]) size 18 color "#2B2F38"
                                    else:
                                        fixed:
                                            xysize (267, 170)
                                            add silk("icon", "padlock", "#B5ABA3", size=(40, 40)) xalign 0.5 ypos 40
                                            text "아직 보지 않은 장면" size 19 color "#8A8F9A" xalign 0.5 ypos 96
                    vbar value YScrollValue("window_gallery") style "badge_scroll" xpos 1212 ysize 400
            hbox:
                spacing 12
                for key in persistent.progression_replays:
                    if key.split(":")[0].startswith(person + "_"):
                        $ eid, outfit = key.split(":")
                        textbutton (eid.upper() + " · " + outfit):
                            text_size 19
                            action Replay("progression_replay_event", scope=progression_replay_scope(eid, outfit), locked=not progression_replay_ready(eid, outfit))
        else:
            text "확인한 결말 · 기존 시나리오 기준" size 30 color "#2B2F38"
            text (str(len(progression_ending_ids())) + " / " + str(len(pm.ENDINGS))) size 24 color "#6F7480"
            for ending_id, info in pm.ENDINGS.items():
                if info[0] in ("common", person):
                    text (info[1] if ending_id in progression_ending_ids() else "잠김 · 아직 확인하지 않은 결말") size 26
    use progression_status_card(person)

screen progression_cg_view(asset_id):
    modal True
    zorder 180
    $ row = next((item for item in PROGRESSION_CATALOG if item["id"] == asset_id), None)
    add Solid("#292326ed")
    if row and progression_asset_unlocked(row):
        add row["path"] xysize (1770, 930) fit "contain" xalign 0.5 yalign 0.5
    else:
        text "아직 감상하지 않은 이미지예요." color "#fff5ef" xalign 0.5 yalign 0.5
    textbutton "돌아가기" xpos 1560 ypos 975 action Hide("progression_cg_view") style "badge_primary_button"
    key "game_menu" action Hide("progression_cg_view")

screen progression_shortcuts():
    if not main_menu and not event_cut_active and not cream_menu_open() and not cream_preview_active and not renpy.get_screen("office_phone") and not renpy.get_screen("office_phone_archive") and not progression_in_replay():
        # 퀵저장·퀵로드·기록함은 하단 빠른 메뉴로 옮겼다. 키보드 단축키만 남긴다.
        key "K_F5" action QuickSave()
        key "K_F9" action QuickLoad(confirm=True)

init python:
    config.overlay_screens.append("progression_shortcuts")


