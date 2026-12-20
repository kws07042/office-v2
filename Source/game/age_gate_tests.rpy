# 19세 이상 이용 확인 화면 검사. 배포 패키지에 넣지 않는다.
# 실제 실행에서는 splashscreen이 call screen age_gate로 띄우고, 자동 시험 중에는 건너뛴다.
testsuite age_gate_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    testcase confirm_hides_gate:
        run Show("age_gate")
        assert screen "age_gate"
        assert id "age_gate_yes"
        assert id "age_gate_no"
        screenshot "age-gate.png"
        click id "age_gate_yes"
        assert not screen "age_gate"

    teardown:
        exit
