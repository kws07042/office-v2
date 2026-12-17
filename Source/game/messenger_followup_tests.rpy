# Excluded by game/options.rpy. Each case starts with a clean story state.
default test_manual_extra_reply = False
init python:
    extra_cases = [
        ("jihyun", "jh", "tease", 2), ("jihyun", "jh", "secret", 1), ("jihyun", "jh", "honest", 2),
        ("yujin", "yj", "direct", 2), ("yujin", "yj", "bold", 2), ("yujin", "yj", "sweet", 1),
        ("seoyun", "sy", "tease", 2), ("seoyun", "sy", "pierce", 2), ("seoyun", "sy", "call", 1),
    ]
    extra_fixture = {}

    def choice_phone_waiting():
        scr = renpy.get_screen("office_phone")
        return bool(scr and scr.scope.get("replies"))

label test_extra_entry:
    $ test_manual_extra_reply = True
    $ active_route = extra_cases[extra_fixture["index"]][0]
    $ dating = True
    $ location = "저녁 · 각자의 집, 개인 메시지"
    call expression active_route + "_r08_interactive_phone"
    menu:
        "검사 종료":
            pass
    return

testsuite messenger_followup_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)
        run SetField(persistent, "phone_typing_enabled", False)

    testcase reply_rewards_and_history:
        parameter case = list(range(9))
        $ extra_fixture["index"] = case
        run Start("test_extra_entry")
        advance until screen "office_phone"
        click id "phone_next" until eval choice_phone_waiting()
        assert eval phone_context == active_route + "_r08_extra"
        click id ("phone_reply_" + extra_cases[case][2])
        click id "phone_next" until not screen "office_phone"
        advance until screen "choice"
        assert eval memory[active_route + "_r08_extra_reply"] == extra_cases[case][2]
        assert eval phone_context is None and affinity[active_route] == extra_cases[case][3]
        assert eval completed.count(extra_cases[case][1] + "_r08_phone_bonus") == 1
        assert eval [row["sender"] for row in phone_threads[active_route]] == [active_route, "dohyun", active_route]
        assert eval not any(phone_threads[k] for k in phone_threads if k != active_route)
        $ award_once(extra_cases[case][1] + "_r08_phone_bonus", active_route, extra_cases[case][3])
        assert eval affinity[active_route] == extra_cases[case][3]

    teardown:
        exit
