# Internal native checks. The compiled file is excluded from distributions.
testsuite windows_smoke:
    testcase startup_and_save_restore:
        assert screen "main_menu" timeout 15.0
        assert eval not renpy.emscripten
        screenshot "windows-main-menu.png"
        click id "start_button" until not screen "main_menu"
        advance until screen "choice"
        screenshot "windows-c01-choice.png"
        click "뒤에서 누가 치고 지나가지 않게 리아의 허리를 감싸 안쪽으로 당긴다." until not screen "choice"
        advance until screen "choice"
        click "바로 이름부터 낮게 불러서 기선을 제압한다." until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("C02")
        assert eval speech_informal is True
        assert eval affinity["ria"] == 10
        assert eval memory["c01_approach"] == "observe"
        assert eval "jihyun_intro" not in memory
        click "저장" until screen "save"
        run FileSave("4", confirm=False)
        screenshot "windows-save.png"
        click "돌아가기" until not screen "save"
        click "피하지 않고 고개를 돌려 10cm 앞의 지현 눈동자를 똑바로 마주 본다." until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("C03")
        assert eval memory["jihyun_intro"] == "evidence"
        run FileLoad("4", confirm=False)
        assert screen "choice" timeout 10.0
        assert eval chapter.startswith("C02")
        assert eval affinity["ria"] == 10
        assert eval "jihyun_intro" not in memory
        assert eval "C02" not in completed
        assert eval dating is False
        screenshot "windows-restored.png"
        $ import json
        $ native_result = {"suite": "windows_smoke", "passed": True, "native": not renpy.emscripten, "chapter": chapter, "speech_informal": speech_informal, "ria_affinity": affinity["ria"], "memory": dict(memory), "completed": list(completed), "dating": dating}
        $ open(config.basedir + "/native-smoke-success.json", "w", encoding="utf-8").write(json.dumps(native_result, ensure_ascii=False, indent=2))

    teardown:
        exit

# Focused fixture: no intro dialogue is claimed as covered by these matrix cases.
init python:
    romance_fixture_config = {}

label test_common_pair_entry:
    scene bg plain
    $ speech_informal = romance_fixture_config.get("informal", False)
    $ memory = {"booklet_known_ria": True, "booklet_known_jihyun": True, "booklet_known_yujin": True, "booklet_known_seoyun": True}
    $ affinity = {"ria": 0, "jihyun": 0, "yujin": 0, "seoyun": 0}
    $ completed = []
    $ dating = False
    $ active_route = None
    $ c06_person = None
    $ c06_topic = None
    $ _history_list = []
    call c06
    call c07
    call c08
    menu:
        "검증 구간 종료":
            pass
    return

label test_common_legacy_entry:
    scene bg plain
    $ c06_person = romance_fixture_config["person"]
    $ speech_informal = False
    $ memory = {"booklet_known_ria": True, "booklet_known_jihyun": True, "booklet_known_yujin": True, "booklet_known_seoyun": True}
    $ memory["c06_" + c06_person + "_weekend"] = True
    $ c06_topic = "weekend"
    $ affinity = {"ria": 0, "jihyun": 0, "yujin": 0, "seoyun": 0}
    $ completed = []
    $ dating = False
    $ active_route = None
    $ _history_list = []
    call c07
    call c08
    menu:
        "검증 구간 종료":
            pass
    return

testsuite common_romance:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)
        assert screen "main_menu" timeout 10.0

    testcase pair_memory:
        parameter (person, topic, second, method, informal) = [("ria", "today", "ria", "verify", True), ("ria", "weekend", "ria", "coordinate", False), ("ria", "place", "ria", "try", True), ("jihyun", "today", "jihyun", "verify", False), ("jihyun", "weekend", "jihyun", "coordinate", False), ("jihyun", "place", "jihyun", "try", False), ("yujin", "today", "yujin", "verify", False), ("yujin", "weekend", "yujin", "coordinate", False), ("yujin", "place", "yujin", "try", False), ("seoyun", "today", "seoyun", "verify", False), ("seoyun", "weekend", "seoyun", "coordinate", False), ("seoyun", "place", "seoyun", "try", False), ("ria", "today", "jihyun", "try", False), ("jihyun", "weekend", "yujin", "verify", False), ("yujin", "place", "seoyun", "coordinate", False), ("seoyun", "today", "ria", "try", True)]
        $ romance_fixture_config["informal"] = informal
        run Start("test_common_pair_entry")
        advance until screen "choice"
        click expression {"ria": "자판기 앞에서 블라우스 소매를 걷어 올리고 열을 식히는 리아에게 다가간다.", "jihyun": "소파에 기대 구두를 반쯤 벗고 발목을 주무르는 지현에게 다가간다.", "yujin": "창가 소파에서 담요를 무릎에 덮고 몰래 크로키 중인 유진에게 다가간다.", "seoyun": "바 테이블에 기대 립스틱을 고쳐 바르고 있는 서윤에게 다가간다."}[person] until not screen "choice"
        advance until screen "choice"
        click expression {"today": "오늘 하루 쌓인 피로를 풀어 주겠다며 은근한 스킨십으로 거리를 좁힌다.", "weekend": "주말 밤이나 혼자 침대에 있을 때 어떤 모습인지 사적인 취향을 캐묻는다.", "place": "오늘 밤이나 조만간 단둘이 숨어들 은밀한 아지트로 데려가 달라고 한다."}[topic] until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("C07")
        assert eval speech_informal == informal
        assert eval memory.get("c06_" + person + "_" + topic + "_personal_moment") is True
        assert eval len([k for k in memory if k.endswith("_personal_moment")]) == 1
        assert eval affinity[person] == 2
        assert eval sum(affinity.values()) == 2
        click expression {"ria": "리아와 단둘이 남아 마무리한다.", "jihyun": "지현과 단둘이 남아 마무리한다.", "yujin": "유진과 단둘이 남아 마무리한다.", "seoyun": "서윤과 단둘이 남아 마무리한다."}[second] until not screen "choice"
        advance until screen "choice"
        click expression {"verify": "뒤에서 한 팔로 책상을 짚고 어깨너머로 함께 화면을 훑어 단번에 끝낸다.", "coordinate": "의자를 딱 붙여 나란히 앉아 반씩 역할을 나눠 초고속으로 처리한다.", "try": "과감하게 군더더기를 덜어 낸 대안을 즉석에서 띄워 바로 퇴근 도장을 찍는다."}[method] until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("C08")
        assert eval memory.get("c07_" + second + "_method") == method
        assert eval memory.get("c07_" + second + "_afterwork_moment") is True
        assert eval len([k for k in memory if k.endswith("_afterwork_moment")]) == 1
        assert eval sum(affinity.values()) == 4
        assert eval affinity[second] == (4 if person == second else 2)
        assert eval dating is False
        assert eval set(completed) == {"C06", "C07"}
        click id "pc_pick_ria" until not screen "choice"
        advance until screen "choice"
        assert eval active_route == "ria"
        assert eval memory["c08_route"] == "ria"
        assert eval dating is False

    testcase legacy_does_not_invent_personal_memory:
        parameter person = ["ria", "jihyun", "yujin", "seoyun"]
        $ romance_fixture_config["person"] = person
        run Start("test_common_legacy_entry")
        advance until screen "choice"
        click expression {"ria": "리아와 단둘이 남아 마무리한다.", "jihyun": "지현과 단둘이 남아 마무리한다.", "yujin": "유진과 단둘이 남아 마무리한다.", "seoyun": "서윤과 단둘이 남아 마무리한다."}[person] until not screen "choice"
        advance until screen "choice"
        click "뒤에서 한 팔로 책상을 짚고 어깨너머로 함께 화면을 훑어 단번에 끝낸다." until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("C08")
        assert eval not any(k.endswith("_personal_moment") for k in memory)
        assert eval len(_history_list) > 10
        assert eval not any(any(marker in h.what for marker in ("박스티 얘기", "집에서 뭐 입냐고", "홈웨어 상상", "비밀 계정 얘기", "와인 한 잔 남았다는")) for h in _history_list)
        assert eval memory.get("c07_" + person + "_afterwork_moment") is True
        assert eval dating is False

    testcase complete_common_and_save_restore:
        assert screen "main_menu" timeout 10.0
        $ _test.timeout = 60.0  # 일정 선택 3회가 추가된 공통 전 구간을 한 번에 진행한다.
        click id "start_button" until not screen "main_menu"
        advance until screen "choice"
        click "뒤에서 누가 치고 지나가지 않게 리아의 허리를 감싸 안쪽으로 당긴다." until not screen "choice"
        advance until screen "choice"
        click "바로 이름부터 낮게 불러서 기선을 제압한다." until not screen "choice"
        advance until screen "choice"
        click "다음 날까지 시간대별 현장 데이터를 단둘이 다시 맞추자고 제안한다." until not screen "choice"
        advance until screen "choice"
        click "다른 사람에게 안 보이게 스케치북을 덮어 주며 귓가에 낮게 속삭인다." until not screen "choice"
        advance until screen "choice"
        click "무릎을 피하지 않고 한 발 더 다가가 어른스러운 농담으로 맞받아친다." until not screen "choice"
        advance until screen "choice"
        click "강리아와 점심 — 행사 차량 뒷좌석에서 단둘이" until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("C05")
        assert eval memory.get("jihyun_followup_delivered") is True
        click "조용한 집으로 가서 조명 낮춰 놓고 느긋하게 밤을 보낸다고 한다." until not screen "choice"
        advance until screen "choice"
        click "강리아의 야근 — 기지개 켜다 빠져나온 블라우스 자락" until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("C06")
        assert eval memory.get("c05_shared_table") is True
        assert eval all(memory.get("booklet_known_" + k) for k in ("ria", "jihyun", "yujin", "seoyun"))
        click "자판기 앞에서 블라우스 소매를 걷어 올리고 열을 식히는 리아에게 다가간다." until not screen "choice"
        advance until screen "choice"
        click "오늘 밤이나 조만간 단둘이 숨어들 은밀한 아지트로 데려가 달라고 한다." until not screen "choice"
        advance until screen "choice"
        click "강리아와 퇴근 — 어두운 골목 빵집 앞 손깍지" until not screen "choice"
        advance until screen "choice"
        assert eval all(memory.get("x_sched_%d" % n) == "ria" for n in (1, 2, 3))
        click "리아와 단둘이 남아 마무리한다." until not screen "choice"
        advance until screen "choice"
        click "의자를 딱 붙여 나란히 앉아 반씩 역할을 나눠 초고속으로 처리한다." until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("C08")
        assert eval affinity["ria"] == 14
        assert eval dating is False
        assert eval any("커플석 바 생각나서" in h.what for h in _history_list)
        screenshot "romance-c08-choice.png"
        run ShowMenu("history")  # C08 PC 선택 화면에는 빠른 메뉴 '기록' 버튼이 없다.
        assert screen "history" timeout 5.0
        assert eval len(_history_list) > 10
        pause 0.2
        $ history_vp = renpy.get_displayable("history", "history_viewport")
        assert eval history_vp.xadjustment.page > 700  # history panel is wider than 700 px
        screenshot "romance-c07-history.png"
        click "돌아가기" until not screen "history"
        run FileSave("3", confirm=False)
        click id "pc_pick_ria" until not screen "choice"
        advance until screen "choice"
        assert eval chapter.startswith("W_COORD01")
        assert eval work_style == "coordinate"
        click "처음 보는 손님 시선 기준으로 한 줄만 남기고 속전속결로 끝낸다." until not screen "choice"
        advance until screen "choice"
        assert eval memory.get("work_stage_1") == "W_COORD01"
        assert eval chapter.startswith("리아 R01")
        assert eval active_route == "ria"
        assert eval dating is False
        run FileLoad("3", confirm=False)
        assert screen "choice" timeout 10.0
        assert eval chapter.startswith("C08")
        assert eval active_route is None
        assert eval "work_stage_1" not in memory
        assert eval work_style == "coordinate"
        assert eval memory.get("c06_ria_place_personal_moment") is True
        assert eval memory.get("c07_ria_afterwork_moment") is True
        assert eval affinity["ria"] == 14
        assert eval dating is False
        $ import json
        $ open(config.basedir + "/common-romance-success.json", "w", encoding="utf-8").write(json.dumps({"chapter": chapter, "dating": dating, "memory": dict(memory), "affinity": dict(affinity)}, ensure_ascii=False, indent=2))

    teardown:
        exit
