# R12 데이트 옷(special) 입상 전환 검사. 배포 패키지에 넣지 않는다.
testsuite date_outfit_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    testcase special_outfit_only_during_date:
        $ date_outfit = set()
        assert eval heroine_outfit("ria", "토요일 저녁 일곱 시 · 역 앞") == "casual"
        $ date_outfit_on("ria")
        # 그림이 아직 없으면 예전 옷 그대로
        assert eval heroine_has_outfit("ria", "special") or heroine_outfit("ria", "토요일 저녁 일곱 시 · 역 앞") == "casual"
        $ _saved = dict(SPRITE_SET)
        $ SPRITE_SET[("ria", "special", "pose01")] = {"neutral"}
        assert eval heroine_outfit("ria", "토요일 저녁 일곱 시 · 역 앞") == "special"
        assert eval heroine_outfit("ria", "토요일 밤 · 리아의 집") == "special"
        assert eval heroine_outfit("ria", "다음 날 일요일 아침 · 리아의 집") == "casual"
        assert eval heroine_outfit("jihyun", "토요일 저녁 일곱 시 · 역 앞") != "special"
        $ date_outfit_off("ria")
        assert eval heroine_outfit("ria", "토요일 밤 · 리아의 집") == "casual"
        $ SPRITE_SET.clear()
        $ SPRITE_SET.update(_saved)

    testcase wear_overrides_place_rule:
        # 대본에서 직접 정한 의상(wear)은 같은 장 안에서 장면이 이어지는 동안만 장소 규칙보다 먼저 쓴다.
        $ heroine_outfit_wear = {}
        $ heroine_outfit_memory = {}
        $ date_outfit = set()
        $ chapter = "시험 · 의상"
        $ location = "토요일 밤 · 리아의 집"
        assert eval heroine_outfit("ria") == "casual"
        $ wear("ria", "office")
        assert eval heroine_outfit("ria") == "office"
        $ location = "같은 밤 · 리아의 방"
        assert eval heroine_outfit("ria") == "office"
        $ wear("ria", "underwear")
        assert eval heroine_outfit("ria") == ("underwear" if heroine_has_outfit("ria", "underwear") else "casual")
        $ wear("ria", "home")
        assert eval heroine_outfit("ria") == "casual"
        $ chapter = "시험 · 다음 장"
        assert eval heroine_outfit("ria", "토요일 오후 · 역 앞") == "casual"
        assert eval heroine_outfit("ria", "다음 날 월요일 오전 · 사무실") == "office"
        $ wear("ria")
        assert eval "ria" not in heroine_outfit_wear
        # 예전 생활복·겨울옷 장소는 사복·업무복으로 보인다.
        assert eval heroine_outfit("yujin", "12월 24일 오후 · 유진의 집") == "casual"
        assert eval heroine_outfit("seoyun", "1월, 평일 저녁 · 퇴근길") == "office"
        assert eval heroine_outfit("ria", "12월 24일 밤 · 철수 중인 팝업 행사장") == "office"
        assert eval not any(o in ("home", "winter") for (w, o, p) in SPRITE_SET)

    teardown:
        exit

default date_test_who = "ria"

label test_date_outfit_scene:
    $ who = date_test_who
    $ line = "오늘 옷, 너 만나려고 고른 거야."
    scene bg plain
    $ active_route = who
    $ dating = True
    $ cream_focus = who
    $ location = "금요일 저녁 일곱 시 · 약속한 식당"
    $ date_outfit_on(who)
    $ renpy.say({"ria": r, "jihyun": j, "yujin": y, "seoyun": s}[who], line)
    $ location = "같은 밤 · %s의 집" % {"ria": "리아", "jihyun": "지현", "yujin": "유진", "seoyun": "서윤"}[who]
    $ renpy.say({"ria": r, "jihyun": j, "yujin": y, "seoyun": s}[who], "들어와. 오늘은 같이 있고 싶어.")
    $ date_outfit_off(who)
    return

testsuite date_outfit_screens:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    testcase date_outfit_on_screen:
        parameter who = ["ria", "jihyun", "yujin", "seoyun"]
        $ date_test_who = who
        run Start("test_date_outfit_scene")
        pause 1.2
        assert eval heroine_outfit(who) == "special"
        screenshot ("date-outfit-" + who + "-1-restaurant.png")
        advance
        pause 1.2
        assert eval heroine_outfit(who) == "special"
        screenshot ("date-outfit-" + who + "-2-home.png")

    teardown:
        exit
