init -100 python:
    # 화면 좌표는 2026-12-03에 1280x720 -> 1920x1080으로 1.5배 옮겼다(Source/tools/scale_layout_1080p.py).
    # 720p 기준으로 짠 그림 함수(SVG 등)와 1280x720 비트맵을 키울 때 이 값을 쓴다. 다른 init 블록보다 먼저 정한다.
    LAYOUT_SCALE = 1.5

init -2 python:
    gui.init(1920, 1080)
define config.name = "퇴근 후, 우리"
define config.version = "0.44.0-test11"
define config.save_directory = "afterwork-us-script-prototype-v1"
define config.window = "auto"
define config.check_conflicting_properties = True
define config.has_sound = True
define config.has_music = True
define config.has_voice = False
define config.history_length = 300
define build.name = "afterwork_script_prototype"
default preferences.text_cps = 0
define renpy_agent_variables = ("chapter", "location", "speech_informal", "active_route", "affinity", "completed", "memory", "trust_ria", "dating", "prepared", "first_kiss", "kiss_proposed", "ending", "c06_person", "c06_topic", "c07_person", "c07_method", "r02_plan", "r02_expression", "r03_reply")
init python:
    build.classify("**.rpy", None)
    build.classify("**/renpy_agent.rpyc", None)
    build.classify("game/images/characters/ria/ui_master.png", None)
    build.classify("game/images/characters/ria/expressions/face_reference.png", None)
    build.classify("**/testcases.rpyc", None)
    build.classify("**/progression_smoke.rpyc", None)
    build.classify("**/*_tests.rpyc", None)
    # GUI 에셋 팩의 참고용 원본 시트와 쓰지 않는 예시 HUD는 배포하지 않는다.
    build.classify("game/gui/custom/master_sheets/**", None)
    build.classify("game/gui/custom/hud_bar_sample.png", None)
    build.classify("**/three_choice_cases.json", None)
    build.classify("**/saves/**", None)
    build.classify(".renpy-agent/**", None)
    build.classify("art/**", None)
    build.classify("story/**", None)
    build.classify("tools/**", None)
    build.classify("review-output/**", None)
    build.classify("testing/**", None)
    build.classify("playtest-output/**", None)
    build.classify("opening-traces/**", None)
    build.classify("tests/**", None)
    build.classify("log.txt", None)
    build.classify("errors.txt", None)
    build.classify("traceback.txt", None)
    build.classify("*-success.json", None)
