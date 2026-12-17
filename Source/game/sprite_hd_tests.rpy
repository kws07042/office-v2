# 고해상도 입상이 무대에서 크기·위치가 맞는지 1080p 창에서 찍어 본다(개발용).
default hd_step = 0

label sprite_hd_preview:
    $ cream_preview_active = False
    $ cream_preview_mode = None
    $ chapter = "고해상도 입상 확인"
    $ cream_focus = "seoyun"
    $ hd_step = 1
    $ location = "수요일 오전 · 사무실"
    s "업무복 고해상도 입상."
    $ hd_step = 2
    $ cream_focus = "ria"
    $ location = "수요일 오전 · 사무실"
    r "비교용: 기존 입상."
    $ hd_step = 3
    $ cream_focus = "seoyun"
    $ location = "목요일 오후 · 회의실"
    s "다른 장소, 다른 포즈일 수 있어요."
    $ hd_step = 4
    $ location = "금요일 오후 · 탕비실"
    s "세 번째 장소."
    $ hd_step = 5
    return

testsuite sprite_hd_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    testcase sprite_hd:
        $ renpy.set_physical_size((1920, 1080))
        run Start("sprite_hd_preview")
        advance until eval hd_step == 1 and renpy.get_screen("say") timeout 20.0
        assert eval heroine_sprite_visible() and renpy.image_size(heroine_sprite_path("seoyun"))[0] == 1024
        pause 1.5
        screenshot "hd-1-seoyun.png"
        advance until eval hd_step == 2 and renpy.get_screen("say") timeout 10.0
        pause 1.5
        screenshot "hd-2-ria.png"
        advance until eval hd_step == 3 and renpy.get_screen("say") timeout 10.0
        pause 1.5
        screenshot "hd-3-seoyun.png"
        advance until eval hd_step == 4 and renpy.get_screen("say") timeout 10.0
        pause 1.5
        screenshot "hd-4-seoyun.png"
        $ renpy.set_physical_size((1920, 1080))

    teardown:
        exit
