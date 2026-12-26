# 리깅 표정 입상: 대사에 맞는 표정, 립싱크, 리깅이 없는 의상의 정지 입상 대체를 1080p 창에서 확인한다(개발용).
default rig_step = 0

label rig_face_preview:
    $ cream_preview_active = False
    $ cream_preview_mode = None
    $ chapter = "리깅 표정 확인"
    $ cream_focus = "ria"
    $ location = "수요일 오전 · 사무실"
    $ rig_step = 1
    r "오늘 현장 사진 정리 끝났어! 진짜 최고야!"
    $ rig_step = 2
    $ cream_focus = "jihyun"
    $ location = "목요일 오후 · 회의실"
    j "자료 확인부터 하죠. 결론은 마감 전에 내야 합니다."
    $ rig_step = 3
    $ cream_focus = "yujin"
    $ location = "금요일 오후 · 탕비실"
    y "어? 정말요? 그 시안이 통과됐어요?"
    $ rig_step = 4
    $ cream_focus = "seoyun"
    $ location = "토요일 오후 · 카페"
    s "미안해요. 오늘은 조금 힘들었어요."
    $ rig_step = 5
    $ cream_focus = "ria"
    $ location = "리아의 집 · 일요일 저녁"
    $ wear("ria", "special")
    r "데이트 옷은 아직 리깅이 없어서 예전 입상이야."
    $ rig_step = 6
    d "도현이 말하는 동안에는 리아 입이 멈춰야 한다."
    $ rig_step = 7
    return

default rig_gallery_rig = None

screen live_rig_gallery_screen():
    zorder 500
    add Solid("#20242a")
    if rig_gallery_rig is not None:
        add Transform(rig_gallery_rig, zoom=1080.0 / 3120) xalign 0.5

label live_rig_gallery:
    show screen live_rig_gallery_screen
    pause 600
    return

testsuite rig_face_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    testcase rig_face:
        $ renpy.set_physical_size((1920, 1080))
        run Start("rig_face_preview")
        advance until eval rig_step == 1 and renpy.get_screen("say") timeout 20.0
        assert eval heroine_sprite_visible() and rig_ready("ria", "office", heroine_sprite_path("ria").split("_")[-2])
        assert eval heroine_face("ria") == "smile" and heroine_talking("ria")
        pause 0.2
        screenshot "rig-1-ria-talk.png"
        pause 5.0
        assert eval not heroine_talking("ria")
        screenshot "rig-1-ria-after.png"
        advance until eval rig_step == 2 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_face("jihyun") == "serious"
        pause 0.3
        screenshot "rig-2-jihyun-talk.png"
        pause 0.06
        screenshot "rig-2-jihyun-talk-b.png"
        pause 0.06
        screenshot "rig-2-jihyun-talk-c.png"
        pause 0.06
        screenshot "rig-2-jihyun-talk-d.png"
        advance until eval rig_step == 3 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_face("yujin") == "surprise"
        pause 0.3
        screenshot "rig-3-yujin-talk.png"
        advance until eval rig_step == 4 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_face("seoyun") == "sad" and heroine_sprite_path("seoyun").split("_")[1] == "casual"
        pause 0.3
        screenshot "rig-4-seoyun-talk.png"
        advance until eval rig_step == 5 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_sprite_path("ria").split("_")[1] == "special" and not rig_ready("ria", "special", "pose01") and heroine_sprite_visible()
        pause 0.5
        screenshot "rig-5-ria-special-still.png"
        advance until eval rig_step == 6 and renpy.get_screen("say") timeout 10.0
        assert eval not heroine_talking("ria")
        $ renpy.set_physical_size((1920, 1080))

    testcase rig_blink_and_live:
        # 정지 파츠 입상도 첫 번 뒤로 계속 깜빡여야 한다(예전에는 입상이 다시 만들어질 때마다 일정이 처음으로 돌아갔다).
        # 모든 리깅 포즈에 실시간 리그가 있으므로, 정지 파츠는 실시간 리그를 끈 상태로 확인한다.
        $ renpy.set_physical_size((1920, 1080))
        $ store.LIVE_RIG_ON = False
        run Start("rig_face_preview")
        advance until eval rig_step == 1 and renpy.get_screen("say") timeout 20.0
        $ heroine_talk_stop()
        $ rig_blink_key = "ria_office_%s%s" % (heroine_sprite_path("ria").split("_")[-2], heroine_face("ria"))
        assert eval rig_ready("ria", "office", heroine_sprite_path("ria").split("_")[-2]) and not live_rig_ready("ria", "office", heroine_sprite_path("ria").split("_")[-2])
        pause 13.0
        assert eval _face_blink_count.get(rig_blink_key, 0) >= 2
        # 실시간 리그: 호흡·고개·머리카락이 움직이고 계속 깜빡인다.
        $ store.LIVE_RIG_ON = True
        $ store.location = "화요일 오전 · 사무실"
        pause 1.0
        assert eval heroine_sprite_path("ria").split("_")[-2] == "pose01" and live_rig_ready("ria", "office", "pose01") and ("ria", "office_pose01") in _live_rigs
        $ rig_live_blinks = _live_rigs[("ria", "office_pose01")].blinks
        pause 12.0
        assert eval _live_rigs[("ria", "office_pose01")].blinks >= rig_live_blinks + 2
        assert eval max(abs(x) for x in _live_rigs[("ria", "office_pose01")].hair.x) > 0.1
        screenshot "rig-live-ria-office-pose01.png"

    testcase live_rig_all_poses:
        # 정지 파츠가 있는 20포즈 모두 실시간 리그가 있고, 불러와 그릴 수 있어야 한다.
        $ renpy.set_physical_size((1920, 1080))
        run Start("live_rig_gallery")
        pause 1.0
        # 옷만 바꾼 의상(LIVE_RIG_BASE)은 다른 포즈의 리그를 빌려 쓰므로 이 개수에 넣지 않는다.
        $ store.expected_base = {tuple(k.split("_", 1)) for k in RIG_PARTS}
        $ store.expected_v006 = {(w, "underwear_" + p) for w in HEROINES for p in ("pose01", "pose02")}
        assert eval len(expected_base) == 20 and len(expected_v006) == 8
        assert eval set(LIVE_RIG_FILES) - set(LIVE_RIG_BASE) == expected_base | expected_v006
        $ store.rig_gallery_rig = live_rig_for("ria", "casual", "pose01", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("ria", "casual", "pose02", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("ria", "office", "pose01", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("ria", "office", "pose02", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("ria", "office", "pose03", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("jihyun", "casual", "pose01", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("jihyun", "casual", "pose02", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("jihyun", "office", "pose01", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("jihyun", "office", "pose02", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("jihyun", "office", "pose03", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("yujin", "casual", "pose01", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("yujin", "casual", "pose02", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("yujin", "office", "pose01", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("yujin", "office", "pose02", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("yujin", "office", "pose03", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("seoyun", "casual", "pose01", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("seoyun", "casual", "pose02", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("seoyun", "office", "pose01", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("seoyun", "office", "pose02", "smile"); renpy.restart_interaction()
        pause 0.3
        $ store.rig_gallery_rig = live_rig_for("seoyun", "office", "pose03", "smile"); renpy.restart_interaction()
        pause 0.3
        assert eval expected_base.issubset(_live_rigs)
        screenshot "rig-live-gallery-last.png"

    testcase after_event_outfits:
        run Start("live_rig_gallery")
        pause 0.4
        $ store.location = "토요일 저녁 · 집"; store.cream_focus = "seoyun"; store.cream_focus_place = None; store.event_main_reached = True
        $ dialogue_cg_begin(); event_finish("seoyun_r07", "casual", "skipped_presentation"); begin_after_rig("seoyun", "r07", "casual")
        assert eval after_rig is None and dialogue_cg_mode
        $ event_finish("seoyun_r07", "casual", "completed"); begin_after_rig("seoyun", "r07", "casual")
        assert eval heroine_sprite_visible() and "_underwear_pose01_" in heroine_sprite_path("seoyun")
        $ store.rig_gallery_rig = heroine_sprite_display(0., 0.)[0].child; renpy.restart_interaction()
        pause 0.5
        assert eval rig_gallery_rig._v006_bust is not None and rig_gallery_rig._v006_bust.last_input is not None
        $ end_after_rig()
        assert eval after_rig is None and dialogue_cg_mode and "_underwear_" not in heroine_sprite_path("seoyun")
        $ store.location = "토요일 저녁 · 집"; store.cream_focus = "seoyun"; store.cream_focus_place = None; store.event_main_reached = True
        $ dialogue_cg_begin(); event_finish("seoyun_r12", "special", "skipped_presentation"); begin_after_rig("seoyun", "r12", "special")
        assert eval after_rig is None and dialogue_cg_mode
        $ event_finish("seoyun_r12", "special", "completed"); begin_after_rig("seoyun", "r12", "special")
        assert eval heroine_sprite_visible() and "_underwear_pose02_" in heroine_sprite_path("seoyun")
        $ store.rig_gallery_rig = heroine_sprite_display(0., 0.)[0].child; renpy.restart_interaction()
        pause 0.5
        assert eval rig_gallery_rig._v006_bust is not None and rig_gallery_rig._v006_bust.last_input is not None
        $ end_after_rig()
        assert eval after_rig is None and dialogue_cg_mode and "_underwear_" not in heroine_sprite_path("seoyun")
        $ store.location = "토요일 저녁 · 집"; store.cream_focus = "jihyun"; store.cream_focus_place = None; store.event_main_reached = True
        $ dialogue_cg_begin(); event_finish("jihyun_r07", "casual", "skipped_presentation"); begin_after_rig("jihyun", "r07", "casual")
        assert eval after_rig is None and dialogue_cg_mode
        $ event_finish("jihyun_r07", "casual", "completed"); begin_after_rig("jihyun", "r07", "casual")
        assert eval heroine_sprite_visible() and "_underwear_pose01_" in heroine_sprite_path("jihyun")
        $ store.rig_gallery_rig = heroine_sprite_display(0., 0.)[0].child; renpy.restart_interaction()
        pause 0.5
        assert eval rig_gallery_rig._v006_bust is not None and rig_gallery_rig._v006_bust.last_input is not None
        $ end_after_rig()
        assert eval after_rig is None and dialogue_cg_mode and "_underwear_" not in heroine_sprite_path("jihyun")
        $ store.location = "토요일 저녁 · 집"; store.cream_focus = "jihyun"; store.cream_focus_place = None; store.event_main_reached = True
        $ dialogue_cg_begin(); event_finish("jihyun_r12", "special", "skipped_presentation"); begin_after_rig("jihyun", "r12", "special")
        assert eval after_rig is None and dialogue_cg_mode
        $ event_finish("jihyun_r12", "special", "completed"); begin_after_rig("jihyun", "r12", "special")
        assert eval heroine_sprite_visible() and "_underwear_pose02_" in heroine_sprite_path("jihyun")
        $ store.rig_gallery_rig = heroine_sprite_display(0., 0.)[0].child; renpy.restart_interaction()
        pause 0.5
        assert eval rig_gallery_rig._v006_bust is not None and rig_gallery_rig._v006_bust.last_input is not None
        $ end_after_rig()
        assert eval after_rig is None and dialogue_cg_mode and "_underwear_" not in heroine_sprite_path("jihyun")
        $ store.location = "토요일 저녁 · 집"; store.cream_focus = "ria"; store.cream_focus_place = None; store.event_main_reached = True
        $ dialogue_cg_begin(); event_finish("ria_r07", "casual", "skipped_presentation"); begin_after_rig("ria", "r07", "casual")
        assert eval after_rig is None and dialogue_cg_mode
        $ event_finish("ria_r07", "casual", "completed"); begin_after_rig("ria", "r07", "casual")
        assert eval heroine_sprite_visible() and "_underwear_pose01_" in heroine_sprite_path("ria")
        $ store.rig_gallery_rig = heroine_sprite_display(0., 0.)[0].child; renpy.restart_interaction()
        pause 0.5
        assert eval rig_gallery_rig._v006_bust is not None and rig_gallery_rig._v006_bust.last_input is not None
        $ end_after_rig()
        assert eval after_rig is None and dialogue_cg_mode and "_underwear_" not in heroine_sprite_path("ria")
        $ store.location = "토요일 저녁 · 집"; store.cream_focus = "ria"; store.cream_focus_place = None; store.event_main_reached = True
        $ dialogue_cg_begin(); event_finish("ria_r12", "special", "skipped_presentation"); begin_after_rig("ria", "r12", "special")
        assert eval after_rig is None and dialogue_cg_mode
        $ event_finish("ria_r12", "special", "completed"); begin_after_rig("ria", "r12", "special")
        assert eval heroine_sprite_visible() and "_underwear_pose02_" in heroine_sprite_path("ria")
        $ store.rig_gallery_rig = heroine_sprite_display(0., 0.)[0].child; renpy.restart_interaction()
        pause 0.5
        assert eval rig_gallery_rig._v006_bust is not None and rig_gallery_rig._v006_bust.last_input is not None
        $ end_after_rig()
        assert eval after_rig is None and dialogue_cg_mode and "_underwear_" not in heroine_sprite_path("ria")
        $ store.location = "토요일 저녁 · 집"; store.cream_focus = "yujin"; store.cream_focus_place = None; store.event_main_reached = True
        $ dialogue_cg_begin(); event_finish("yujin_r07", "casual", "skipped_presentation"); begin_after_rig("yujin", "r07", "casual")
        assert eval after_rig is None and dialogue_cg_mode
        $ event_finish("yujin_r07", "casual", "completed"); begin_after_rig("yujin", "r07", "casual")
        assert eval heroine_sprite_visible() and "_underwear_pose01_" in heroine_sprite_path("yujin")
        $ store.rig_gallery_rig = heroine_sprite_display(0., 0.)[0].child; renpy.restart_interaction()
        pause 0.5
        assert eval rig_gallery_rig._v006_bust is not None and rig_gallery_rig._v006_bust.last_input is not None
        $ end_after_rig()
        assert eval after_rig is None and dialogue_cg_mode and "_underwear_" not in heroine_sprite_path("yujin")
        $ store.location = "토요일 저녁 · 집"; store.cream_focus = "yujin"; store.cream_focus_place = None; store.event_main_reached = True
        $ dialogue_cg_begin(); event_finish("yujin_r12", "special", "skipped_presentation"); begin_after_rig("yujin", "r12", "special")
        assert eval after_rig is None and dialogue_cg_mode
        $ event_finish("yujin_r12", "special", "completed"); begin_after_rig("yujin", "r12", "special")
        assert eval heroine_sprite_visible() and "_underwear_pose02_" in heroine_sprite_path("yujin")
        $ store.rig_gallery_rig = heroine_sprite_display(0., 0.)[0].child; renpy.restart_interaction()
        pause 0.5
        assert eval rig_gallery_rig._v006_bust is not None and rig_gallery_rig._v006_bust.last_input is not None
        $ end_after_rig()
        assert eval after_rig is None and dialogue_cg_mode and "_underwear_" not in heroine_sprite_path("yujin")

    teardown:
        exit
