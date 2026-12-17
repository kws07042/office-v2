testsuite desktop_title_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    # 타이틀은 폰 한 벌의 잠금화면(phone_ui.rpy). 이어하기 카드, 2×2 메뉴, 작은 줄 메뉴.
    testcase desktop_title_menu:
        assert eval renpy.get_widget("main_menu", "continue_button") is not None
        assert eval renpy.get_widget("main_menu", "start_button") is not None
        pause 1.2
        screenshot "phone-title.png"
        click id "gallery_button"
        assert screen "gallery"
        click id "gallery_back"
        assert screen "main_menu"
        click id "load_button"
        assert screen "load"
        pause 0.4
        screenshot "phone-title-load.png"
        click "돌아가기" until screen "main_menu"

    teardown:
        exit
