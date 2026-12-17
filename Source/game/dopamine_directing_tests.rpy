# Excluded by game/options.rpy (**/*_tests.rpyc). Each case starts with a clean story state.
# 도파민 연출 v1 검사: 표정 규칙, 클로즈업, 자동 환경음, 새 효과음 파일,
# 그리고 기존 순차 검사에서는 닫혀 있는 새 선택(밤 답장·비밀 GY톡·R16 피칭 방어)을 전용 플래그로 연다.
default dopamine_choices_in_test = False
init python:
    DOPAMINE_SFX = (
        "badge_gate", "bread_bag", "chair_move", "coat_rustle", "cup_down", "dm_receive", "dm_send",
        "door_lock", "elevator_arrive", "elevator_open", "gy_receive", "heels_lobby", "iced_coffee",
        "keyboard_short", "paperback_turn", "pencil", "pen_down", "phone_desk", "photo_shutter",
        "sketchbook", "umbrella_open",
    )
    DOPAMINE_AMBIENCE = (
        "office_day", "office_late", "cafe_room", "crosswalk", "subway_car", "rain_awning", "rain_glass", "room_evening",
    )
    DOPAMINE_AMBIENCE_CASES = (
        ("수요일 오전 · 탕비실", "office_day"),
        ("피칭 전날 밤 · 사무실", "office_late"),
        ("그 주 평일 저녁 · 동네 카페", "cafe_room"),
        ("피칭 당일 저녁 · 회사 앞 횡단보도", "crosswalk"),
        ("토요일 오후 · 지하철 안", "subway_car"),
        ("토요일 오후 · 비가 내리는 동네 카페", "rain_awning"),
        ("같은 저녁 · 비 오는 서윤의 작업실", "rain_glass"),
        ("토요일 저녁 · 리아의 집", "room_evening"),
        ("일요일 밤 · 각자의 집, 개인 메시지", None),
    )
    PITCH_CASES = [(w, k, i) for w in ("ria", "jihyun", "yujin", "seoyun") for i, k in enumerate(("evidence", "pass", "boundary"))]
    PITCH_CHOICE_TEXT = (
        "현장 사진과 수치부터 띄워 받친다.",
        "그 사람에게 마이크를 넘기고 고개를 끄덕인다.",
        "멈추는 조건과 담당 범위를 붙여 막는다.",
    )
    dopamine_fixture = {}

    def dopamine_expression_ok():
        calm = "지현 X01 · 계획표 없는 하루"
        tense = "리아 R13 · 재미없는 날의 대답"
        return (
            heroine_text_face("자고 가. 이건 부탁이야.", calm) == "blush"
            and heroine_text_face("좋아해, 도현아. 너랑 연애하고 싶어.", calm) == "blush"
            and heroine_text_face("팔짱 끼자.", calm) == "smile"
            and heroine_text_face("오늘 결론부터 말할게.", calm) == "serious"
            and heroine_text_face("자고 가.", tense) == "neutral"
            and heroine_text_face("팔짱 끼자.", tense) == "neutral"
        )

    def dopamine_closeup_ok():
        st = renpy.store
        st.location = "같은 날 업무를 마친 뒤 · 엘리베이터 안"
        closeup("close")
        a = current_closeup() == "close"
        closeup("intimate")
        b = current_closeup() == "intimate"
        st.location = "다음 날 월요일 아침 · 탕비실"
        c = current_closeup() == "normal"
        closeup(None)
        return a and b and c

    def dopamine_audio_ok():
        files = ["audio/sfx/%s.ogg" % n for n in DOPAMINE_SFX] + ["audio/ambience/%s.ogg" % n for n in DOPAMINE_AMBIENCE]
        if not all(renpy.loadable(f) for f in files):
            return False
        return all(silk_auto_ambience(loc) == want for loc, want in DOPAMINE_AMBIENCE_CASES)

label test_pitch_entry:
    $ dopamine_choices_in_test = True
    $ who = PITCH_CASES[dopamine_fixture["index"]][0]
    $ active_route = who
    $ dating = True
    $ chapter = "R16 · 검사"
    $ location = "피칭 당일 · 클라이언트사 대회의실"
    call r16_pitch_defense(who)
    $ location = "피칭 당일 저녁 · 회사 옥상"
    call r16_pitch_callback(who)
    menu:
        "검사 종료":
            pass
    return

label test_night_reply_entry:
    $ dopamine_choices_in_test = True
    $ active_route = "ria"
    $ dating = True
    $ location = "그날 밤 · 각자의 집, 개인 메시지"
    call sched_night_reply("jihyun", 1)
    menu:
        "검사 종료":
            pass
    return

label test_secret_chat_entry:
    $ dopamine_choices_in_test = True
    $ active_route = "jihyun"
    $ dating = True
    $ chapter = "업무 코다 · 검사"
    call work_mini_coda(2)
    menu:
        "검사 종료":
            pass
    return

label test_r16_full_entry:
    $ dopamine_choices_in_test = True
    $ who = dopamine_fixture["who"]
    $ active_route = who
    $ dating = True
    $ affinity = {"ria": 20, "jihyun": 20, "yujin": 20, "seoyun": 20}
    $ completed = [who + "_R15"]
    $ memory = {
        "ria_conflict": "resolved", "ria_r15_future_agreed": True, "ria_confession_accepted": True,
        "jihyun_conflict": "resolved", "jihyun_booklet_subject": "부품 가게 사진",
        "yujin_r14_complete": True, "yujin_r15_complete": True,
        "seoyun_conflict": "resolved", "seoyun_private_name": "서윤 씨",
        "seoyun_booklet_sentence": "창가 자리 메모", "seoyun_walk_detail": "골목 책방 앞",
    }
    call expression who + "_r16"
    menu:
        "검사 종료":
            pass
    return

label test_legacy_gate_entry:
    $ dopamine_choices_in_test = False
    $ active_route = "yujin"
    $ dating = True
    call r16_pitch_defense("yujin")
    call sched_night_reply("seoyun", 2)
    menu:
        "검사 종료":
            pass
    return

testsuite dopamine_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)
        run SetField(persistent, "phone_typing_enabled", False)

    testcase expression_camera_audio_rules:
        assert eval dopamine_expression_ok()
        assert eval dopamine_closeup_ok()
        assert eval dopamine_audio_ok()

    testcase legacy_walks_stay_closed:
        run Start("test_legacy_gate_entry")
        advance until screen "choice"
        assert eval "yujin_r16_pitch_defense" not in memory and "x_sched_reply_2" not in memory
        assert eval affinity == {"ria": 0, "jihyun": 0, "yujin": 0, "seoyun": 0} and completed == []

    testcase pitch_defense_choice:
        parameter case = list(range(12))
        $ dopamine_fixture["index"] = case
        run Start("test_pitch_entry")
        advance until screen "choice"
        click expression PITCH_CHOICE_TEXT[PITCH_CASES[case][2]]
        advance until screen "choice"
        assert eval memory[PITCH_CASES[case][0] + "_r16_pitch_defense"] == PITCH_CASES[case][1]
        assert eval affinity == {"ria": 0, "jihyun": 0, "yujin": 0, "seoyun": 0} and completed == []
        assert eval current_closeup() == "close"

    testcase night_reply_choice:
        run Start("test_night_reply_entry")
        advance until screen "office_phone"
        click id "phone_reply_warm"
        click id "phone_next" until not screen "office_phone"
        advance until screen "choice"
        assert eval memory["x_sched_reply_1"] == "warm" and phone_context is None
        assert eval [row["sender"] for row in phone_threads["jihyun"]][-2:] == ["dohyun", "jihyun"]
        assert eval affinity == {"ria": 0, "jihyun": 0, "yujin": 0, "seoyun": 0}

    testcase secret_elevator_chat:
        run Start("test_secret_chat_entry")
        advance until screen "pc_chat_screen" timeout 20.0
        advance until screen "choice"
        assert eval location == "같은 날 업무를 마친 뒤 · 엘리베이터 안" and current_closeup() == "close"
        assert eval affinity == {"ria": 0, "jihyun": 0, "yujin": 0, "seoyun": 0}

    testcase r16_full_scene_and_save_load:
        parameter who = ["ria", "jihyun", "yujin", "seoyun"]
        $ dopamine_fixture["who"] = who
        run Start("test_r16_full_entry")
        advance until screen "choice"
        run FileSave("dopamine-r16", confirm=False)
        click expression PITCH_CHOICE_TEXT[0]
        advance until screen "choice"
        assert eval memory[who + "_r16_pitch_defense"] == "evidence"
        run FileLoad("dopamine-r16", confirm=False)
        assert screen "choice" timeout 10.0
        assert eval (who + "_r16_pitch_defense") not in memory
        click expression PITCH_CHOICE_TEXT[2]
        advance until screen "choice"
        if eval who == "jihyun":
            click "나도 진심으로 답한다."
            advance until screen "choice"
        click expression renpy.substitute(renpy.get_screen("choice").scope["items"][0].caption)
        advance until screen "choice"
        assert eval memory[who + "_r16_pitch_defense"] == "boundary"
        assert eval (who + "_R16") in completed and affinity[who] == 24 and ending == who + "_good"

    teardown:
        exit
