# GUI 에셋 팩(gui/custom) 연결 확인과 주요 화면 캡처. 배포 패키지에 넣지 않는다(*_tests.rpyc 제외).
define GX_PACK_FILES = (
    "title_logo", "dialogue_box", "hud_bar_blank", "affinity_bar", "choice_idle", "choice_hover", "choice_intimate",
    "cg_mode_minibar", "affinity_toast", "icon_save", "icon_load", "icon_log", "icon_auto", "icon_skip", "icon_config",
    "icon_rollback", "icon_qsave", "icon_qload", "icon_album", "icon_main_menu", "icon_phone_unread",
    "save_slot_card", "confirm_modal", "pref_slider", "toggle_switch", "employee_id_card", "phone_frame",
    "pc_messenger_window", "full_menu_panel", "schedule_result_card", "approval_stamp",
)
# A 묶음(v2, 제미나이 생성 → 누끼): 화면에 쓰는 크기로 줄인 조각들(투명 여백 2px 포함).
# HUD 막대·호감도 게이지는 사용자 의견으로 이전 그림(원본 정리본)을 계속 쓴다.
define GX_A_SIZES = {
    "gui_dialogue_box": (450, 154), "gui_choice_idle": (260, 90), "gui_choice_hover": (261, 90),
    "gui_choice_intimate": (260, 90), "gui_affinity_toast": (183, 64), "gui_cg_minibar": (156, 76),
    "approval_stamp": (200, 200),
}
# C 묶음(v2, 사용자 제공 PNG 17장): 받은 크기 그대로 넣고 코드에서 줄이거나 9조각으로 늘린다.
define GX_C_SIZES = {
    "gui_panel": (900, 500), "gui_tab_off": (240, 80), "gui_tab_on": (240, 80), "gui_close": (128, 128),
    "gui_row": (640, 160), "gui_confirm_modal": (810, 300), "gui_modal_yes": (320, 80), "gui_modal_no": (320, 80),
    "gui_slider_track": (600, 60), "gui_slider_knob": (128, 128), "gui_toggle_on": (170, 100), "gui_toggle_off": (170, 100),
    "gui_save_card": (640, 400), "gui_id_card": (480, 900), "gui_phone_frame": (520, 960), "gui_pc_window": (960, 640),
    "gui_result_card": (500, 675),
}

label test_gx_cg_mode:
    $ chapter = "리아 R07 · 오늘의 속도"
    $ location = "토요일 밤 · 리아의 집"
    $ active_route = "ria"
    $ dialogue_cg_begin()
    r "불 끄지 말고, 조금만 이대로 있자."
    return

# 같은 호감도 판에서 읽음·안 읽음과 상대가 없는 장면의 버튼을 비교한다.
screen test_gx_phone_states():
    zorder 300
    add Solid("#C9AA96")
    vbox:
        align (0.5, 0.5) spacing 32
        for idx, person, unread in ((0, "ria", False), (1, "ria", True), (2, None, False)):
            fixed:
                xysize (390, 102)
                use gx_contact_hud(person, True, unread, "gx_test_phone_%d" % idx)

testsuite custom_gui_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)
        assert screen "main_menu" timeout 10.0

    testcase pack_files_load:
        assert eval len(GX_PACK_FILES) == 31
        assert eval all(renpy.loadable(gx(n)) for n in GX_PACK_FILES)
        assert eval renpy.image_size(gx("dialogue_box")) == (895, 240)
        # 다시 그린 판(gui/custom/v2/)이 있으면 그것을, 없으면 누끼 정리본(gui/custom/clean/)을 쓴다. 정리본 크기는 원본과 같다.
        assert eval all(gx(n).startswith((GX_V2_DIR, GX_CLEAN_DIR)) for n in GX_PACK_FILES)
        # 퀵메뉴 아이콘 B 묶음(v2): 12종 + 휴대폰 읽음/안 읽음, 모두 256×256 투명 PNG.
        assert eval all(gx_is_v2(GX_QUICK_ICON[k]) for k in GX_QUICK_ICON)
        assert eval gx_is_v2("icon_phone_unread") and gx_phone_icon_read == GX_V2_DIR + "icon_phone_read.png"
        assert eval all(renpy.image_size(gx(GX_QUICK_ICON[k])) == (256, 256) for k in GX_QUICK_ICON)
        assert eval renpy.image_size(GX_CLEAN_DIR + "save_slot_card.png") == renpy.image_size(GX_DIR + "save_slot_card.png")
        assert eval all(renpy.image_size(GX_V2_DIR + n + ".png") == GX_A_SIZES[n] for n in GX_A_SIZES)
        assert eval gx_is_v2("approval_stamp") and gx("gui_cg_minibar") == GX_V2_DIR + "gui_cg_minibar.png"
        assert eval all(renpy.image_size(GX_V2_DIR + n + ".png") == GX_C_SIZES[n] for n in GX_C_SIZES)
        assert eval "hide" in SILK_ICONS and all(c[2] in SILK_ICONS for c in GX_DLG_CONTROLS)

    testcase reading_toolbar:
        run Start("test_silk_speakers")
        assert screen "say" timeout 5.0
        assert eval len(GX_DLG_CONTROLS) == len(set(c[2] for c in GX_DLG_CONTROLS))
        assert eval GX_DLG_BOX[1] + GX_DLG_BOX[3] <= config.screen_height
        assert eval sum(c[1] + 14 for c in GX_READ_TOOLS + GX_EXTRA_TOOLS) + 118 <= GX_DLG_BOX[2] - 88
        assert eval renpy.get_widget("quick_menu", "gx_read_save") is not None
        click id "gx_read_burger"
        assert eval renpy.get_widget("quick_menu", "gx_read_qsave") is not None
        click id "gx_read_burger"
        assert eval renpy.get_widget("quick_menu", "gx_read_save") is not None

    testcase dialogue_speakers_and_narration:
        run Start("test_silk_speakers")
        pause 0.9
        # 히로인 색 = 머리색(리아 금발, 지현 와인 레드, 유진 애쉬 그레이, 서윤 푸른 흑발). 도현은 흰 이름표 + 먹색 글자.
        assert eval gx_speaker_bar("강리아") == "#D9A75B" and gx_speaker_bar("지현") == "#8E2433"
        assert eval gx_speaker_bar("유진") == "#7F7A76" and gx_speaker_bar("한서윤") == "#323A58"
        assert eval silk_name_text_color("강리아") == "#3F2A0C" and silk_name_text_color("서윤") == "#FFFFFF"
        assert eval silk_name_text_color("도현") == SILK_TAG_INK and not silk_is_heroine_speaker("도현")
        advance
        pause 0.3
        screenshot "gx-dialogue-jihyun.png"
        advance
        advance
        advance
        advance
        pause 0.3
        screenshot "gx-dialogue-narration.png"

    testcase save_slots_and_confirm:
        run Start("test_cream_long")
        pause 0.9
        click "저장" until screen "save"
        pause 0.3
        click id "file_slot_1_1"
        pause 0.3
        click id "file_slot_1_1"
        assert screen "confirm" timeout 3.0
        pause 0.3
        screenshot "gx-confirm.png"
        click "취소" until not screen "confirm"
        pause 0.5
        screenshot "gx-save-filled.png"
        click "돌아가기" until not screen "save"

    testcase preferences_controls:
        run Start("test_cream_long")
        pause 0.9
        click "설정" until screen "preferences"
        # 폰 한 벌 설정: 화면·글자·소리·연출 묶음이 한 화면에 모두 보인다.
        assert eval renpy.get_screen("preferences") is not None
        pause 0.3
        screenshot "gx-preferences-text.png"

    testcase progression_panel:
        run Start("test_cream_long")
        pause 0.9
        run ShowMenu("progression_hub")
        pause 0.6
        screenshot "gx-progression.png"
        click "CG · 회상"
        pause 0.6
        screenshot "gx-progression-cg.png"
        click "이야기"
        pause 0.4
        screenshot "gx-progression-story.png"

    testcase result_card_stamp_toast:
        run Start("test_cream_long")
        pause 0.9
        run Show("bond_flash", kind="rise")
        pause 0.4
        screenshot "gx-toast.png"
        run Show("mg_result_card", game="sign", score=9, top=9, line="첫날부터 안내 감각 최고! 합격 도장 꾹!", face="laugh")
        pause 0.8
        screenshot "gx-result-card.png"
        run Hide("mg_result_card")
        run Show("mg_result_card", game="trim", score=1, top=4, line="줄이는 게 쓰는 것보다 어렵지?")
        pause 0.8
        screenshot "gx-result-card-low.png"
        run Hide("mg_result_card")
        run Show("mg_stamp", stamp="good", cx=960, cy=540)
        pause 0.35
        screenshot "gx-stamp.png"

    testcase open_contact_archive:
        run Start("test_silk_speakers")
        assert screen "say" timeout 5.0
        pause 0.5
        click id "phone_open_button"
        assert screen "office_phone_archive" timeout 5.0
        click id "phone_archive_close"
        assert not screen "office_phone_archive" timeout 5.0
        assert screen "say" timeout 5.0

    testcase phone_icon_read_state:
        run Show("test_gx_phone_states")
        pause 0.3
        screenshot "gx-phone-icon-states.png"
        run Hide("test_gx_phone_states")

    testcase cg_mode_minibar:
        run Start("test_gx_cg_mode")
        pause 0.9
        assert eval dialogue_cg_mode
        screenshot "gx-cg-mode.png"

    teardown:
        exit
