# 업무 시간(시제품) 검사. 배포 패키지에 넣지 않는다.
init python:
    def ws_test_copy_solve():
        d = ws_task()["data"]
        renpy.store.ws_off = set(i for i, r in enumerate(d["roles"]) if r not in d["need"])

    def ws_test_sched_solve():
        d = ws_task()["data"]
        renpy.store.ws_assign = dict((i, job) for i, job in enumerate(d["answer"]))

    def ws_test_diff(n):
        return ws_task()["data"]["diffs"][n]

    def ws_test_generators_ok():
        # 씨앗을 바꿔 가며 만든 문제가 모두 풀 수 있고, 정답이 하나인지 본다.
        for seed in range(200):
            for stage in (1, 2):
                st = ws_new(stage, seed)
                for t in st["tasks"]:
                    d = t["data"]
                    if t["kind"] == "copy":
                        off = set(i for i, r in enumerate(d["roles"]) if r not in d["need"])
                        if ws_copy_len(d, off) > d["limit"] or ws_copy_len(d, set()) <= d["limit"]:
                            return "copy %d %d" % (seed, stage)
                    elif t["kind"] == "schedule":
                        if ws_sched_count(d["clues"], d["jobs"]) != 1 or not all(ws_sched_ok(c, d["answer"]) for c in d["clues"]):
                            return "schedule %d %d" % (seed, stage)
                    else:
                        if len(d["diffs"]) != (4 if stage > 1 else 3):
                            return "review count %d %d" % (seed, stage)
                        for k in d["base"]:
                            if (k in d["diffs"]) != (d["base"][k] != d["edit"][k]):
                                return "review diff %d %d %s" % (seed, stage, k)
        return True

label test_ws_entry:
    $ active_route = "seoyun"
    $ dating = False
    $ affinity = {"ria": 10, "jihyun": 10, "yujin": 10, "seoyun": 10}
    $ completed = []
    $ memory = {}
    $ work_shift_in_test = True
    call work_shift(1, 11)
    $ work_shift_in_test = False
    $ remember("ws_test_done")
    menu:
        "업무 시간 검사 종료":
            pass
    return

testsuite work_shift_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    testcase generators_always_solvable:
        assert eval ws_test_generators_ok() is True

    testcase full_shift_prioritize_and_settle:
        run Start("test_ws_entry")
        advance until screen "ws_intro"
        screenshot "ws-0-intro.png"
        click id "ws_start"
        assert screen "work_shift_screen"
        assert eval ws["clock"] == 16 * 60 + 30
        screenshot "ws-1-desk.png"
        # 서윤: 카피 줄이기. 조각 하나를 눌러 빼고, 나머지는 정답으로 맞춘 뒤 보낸다.
        click id "ws_task_seoyun"
        click id "ws_chip_0"
        assert eval 0 in ws_off
        run Function(ws_test_copy_solve)
        pause 0.3
        screenshot "ws-2-copy.png"
        click id "ws_copy_submit"
        assert eval ws["tasks"][0]["status"] == "good" and ws["clock"] == 16 * 60 + 50
        # 유진: 시안 검수. 한 번 헛짚고(+5분) 세 곳을 모두 찾는다.
        click id "ws_task_yujin"
        run Function(ws_review_pick, "__miss__")
        assert eval ws["tasks"][1]["mistakes"] == 1 and ws["clock"] == 16 * 60 + 55
        run Function(ws_review_pick, ws_test_diff(0))
        screenshot "ws-3-review.png"
        run Function(ws_review_pick, ws_test_diff(1))
        run Function(ws_review_pick, ws_test_diff(2))
        assert eval ws["tasks"][1]["status"] == "ok" and ws["clock"] == 17 * 60 + 15
        # 지현: 일정 맞추기. 정답으로 채워 보낸다.
        click id "ws_task_jihyun"
        run Function(ws_test_sched_solve)
        assert eval len(ws_assign) == len(ws_task()["data"]["slots"])
        pause 0.3
        screenshot "ws-4-schedule.png"
        click id "ws_sched_submit"
        assert eval ws["tasks"][2]["status"] == "good" and ws["clock"] == 17 * 60 + 40
        # 리아: 빠르게 처리.
        click id "ws_task_ria"
        click id "ws_quick"
        assert eval ws["tasks"][3]["status"] == "quick" and ws["clock"] == 17 * 60 + 55
        click id "ws_leave"
        assert screen "ws_summary"
        screenshot "ws-5-summary.png"
        click id "ws_summary_ok"
        advance until eval memory.get("ws_test_done")
        assert eval memory["work_shift_1"]["overtime"] is False
        assert eval memory["work_shift_1"]["done"] == {"seoyun": "good", "yujin": "ok", "jihyun": "good", "ria": "quick"}
        assert eval affinity == {"ria": 10, "jihyun": 12, "yujin": 11, "seoyun": 12}

    testcase leaving_early_and_overtime_flags:
        run Start("test_ws_entry")
        advance until screen "ws_intro"
        click id "ws_start"
        click id "ws_task_jihyun"
        run Function(ws_sched_pick, 0, ws_task()["data"]["answer"][1])
        run Function(ws_sched_pick, 1, ws_task()["data"]["answer"][0])
        run Function(ws_sched_pick, 2, ws_task()["data"]["answer"][2])
        click id "ws_sched_submit"
        assert eval ws["tasks"][2]["mistakes"] == 1
        $ ws["clock"] = 18 * 60 + 10
        click id "ws_leave"
        assert screen "ws_summary"
        click id "ws_summary_ok"
        advance until eval memory.get("ws_test_done")
        assert eval memory["work_shift_1"]["overtime"] is True
        assert eval set(memory["work_shift_1"]["done"].values()) == {"left"}
        assert eval affinity == {"ria": 10, "jihyun": 10, "yujin": 10, "seoyun": 10}

    testcase skip_leaves_no_record:
        run Start("test_ws_entry")
        advance until screen "ws_intro"
        click id "ws_skip"
        advance until eval memory.get("ws_test_done")
        assert eval "work_shift_1" not in memory

    testcase hub_practice:
        run ShowMenu("minigame_hub")
        assert id "hub_work_shift"
        assert id "hub_work_toggle"
        click id "hub_work_shift"
        assert screen "work_shift_screen"
        click id "ws_leave"
        assert screen "ws_summary"
        click id "ws_summary_ok"
        assert screen "main_menu" timeout 10.0

    teardown:
        exit
