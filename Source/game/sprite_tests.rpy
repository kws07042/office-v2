default sprite_step = 0
default sprite_prev_motion = None

label sprite_preview:
    # 입상 대기 움직임(silk_bust_idle, 위아래 0~5px)이 찍는 순간마다 위치를 바꿔 화면 비교가 흔들린다. 시험 동안만 끄고 끝에 되돌린다.
    $ sprite_prev_motion = persistent.silk_motion
    $ persistent.silk_motion = False
    $ cream_preview_active = False
    $ cream_preview_mode = None
    $ chapter = "입상 확인"
    $ sprite_step = 1
    $ location = "수요일 오후 · 회의 공간"
    r "이번 시안 일정부터 확인할게요."
    $ sprite_step = 2
    $ location = "토요일 오후 · 비가 내리는 동네 카페"
    j "하하, 진짜요?"
    $ sprite_step = 3
    $ location = "다음 날 일요일 아침 · 유진의 집"
    y "좋아해요. 그 말 하고 싶었어요."
    $ sprite_step = 4
    $ location = "1월, 평일 저녁 · 퇴근길"
    s "고마워요. 오늘 와 줘서."
    $ sprite_step = 5
    $ location = "목요일 오전 · 탕비실"
    r "미안해. 내가 너무 몰아붙였지."
    $ sprite_step = 6
    $ location = "같은 날 저녁 · 개인 메시지"
    r "이 줄에서는 입상이 보이면 안 된다."
    $ sprite_step = 7
    $ location = "목요일 오전 · 탕비실"
    $ face("jihyun", "pout")
    j "이건 직접 정한 표정이에요."
    $ sprite_step = 8
    $ chapter = "리아 R13 · 다음엔 더 재밌게라는 말"
    r "오늘은 먼저 와서 기다리는 여자친구! 어때?"
    $ sprite_step = 9
    r "좋아하는데... 우리 여기까지 하자."
    $ sprite_step = 10
    $ chapter = "입상 확인"
    $ location = "목요일 저녁 · 약속한 식당"
    j "왔어? 앉아. 오늘은 내가 해 보고 싶은 게 있어."
    $ sprite_step = 11
    j "그냥 보고 싶었어."
    $ sprite_step = 12
    j "좋아! 자료는 네가, 현장은 내가~"
    $ sprite_step = 13
    $ location = "같은 목요일 밤 · 지현의 집"
    j "들어와. 신발은 거기 두면 돼."
    $ sprite_step = 14
    $ location = "금요일 오후 · 회의 공간"
    j "시안은 두 장만 남기자."
    $ sprite_step = 15
    $ location = "같은 주 토요일 오후 · 동네 카페"
    j "주말엔 일 얘기 금지."
    $ sprite_step = 16
    $ chapter = "리아 R04 · 장난은 여기까지"
    $ location = "금요일 저녁 · 카페"
    r "오늘은 장난 없이 말할게."
    $ sprite_step = 17
    $ persistent.silk_motion = sprite_prev_motion
    return

testsuite sprite_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    # 화면은 장면 전환(흐려짐)이 끝난 뒤 찍는다(pause 1.0). 전환 중에 찍으면 실행마다 픽셀이 달라진다.
    # 허용치 500px는 깜빡이는 다음 화살표(▼)용. 입상 하나가 바뀌면 수십만 px가 달라진다.
    testcase stage_sprites:
        run Start("sprite_preview")
        advance until eval sprite_step == 1 and renpy.get_screen("say") timeout 20.0
        assert eval heroine_sprite_path("ria").endswith("ria_office_pose01_serious.png") or "_office_pose0" in heroine_sprite_path("ria")
        assert eval heroine_sprite_visible()
        pause 1.0
        screenshot "sprite-1-ria-office.png" max_pixel_difference 500
        advance until eval sprite_step == 2 timeout 10.0
        assert eval heroine_outfit("jihyun") == "casual" and heroine_face("jihyun") == "laugh"
        pause 1.0
        screenshot "sprite-2-jihyun-casual.png" max_pixel_difference 500
        advance until eval sprite_step == 3 timeout 10.0
        assert eval heroine_outfit("yujin") == "home" and heroine_sprite_path("yujin").startswith("images/characters/yujin/yujin_home_pose0") and heroine_sprite_path("yujin").endswith("_blush.png")
        pause 1.0
        screenshot "sprite-3-yujin-home.png" max_pixel_difference 500
        advance until eval sprite_step == 4 timeout 10.0
        assert eval heroine_sprite_path("seoyun").endswith("seoyun_winter_pose01_smile.png")
        pause 1.0
        screenshot "sprite-4-seoyun-winter.png" max_pixel_difference 500
        advance until eval sprite_step == 5 timeout 10.0
        assert eval heroine_face("ria") == "sad"
        pause 1.0
        screenshot "sprite-5-ria-sad.png" max_pixel_difference 500
        advance until eval sprite_step == 6 timeout 10.0
        assert eval not heroine_sprite_visible()
        advance until eval sprite_step == 7 timeout 10.0
        assert eval heroine_sprite_path("jihyun").endswith("_pout.png") or heroine_sprite_path("jihyun").endswith("_serious.png")
        pause 1.0
        screenshot "sprite-7-jihyun-face-lock.png" max_pixel_difference 500
        advance until eval sprite_step == 8 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_tense_scene() and heroine_face("ria") == "neutral"
        advance until eval sprite_step == 9 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_face("ria") == "sad"
        # 말끝 "어?"·"해 보고 싶"은 놀람·붉힘이 아니고, 사적인 자리의 지현은 업무 소품 없는 pose01
        advance until eval sprite_step == 10 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_face("jihyun") == "neutral" and heroine_outfit("jihyun") == "office" and "_office_pose01_" in heroine_sprite_path("jihyun")
        pause 1.0
        screenshot "sprite-10-jihyun-private-pose01.png" max_pixel_difference 500
        advance until eval sprite_step == 11 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_face("jihyun") == "blush"
        advance until eval sprite_step == 12 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_face("jihyun") == "smile"
        # "같은 ~"으로 이어져도 자기 집은 생활복, 업무복 다음 주말 카페는 외출복
        advance until eval sprite_step == 13 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_outfit("jihyun") == "home"
        pause 1.0
        screenshot "sprite-13-jihyun-home-after-office.png" max_pixel_difference 500
        advance until eval sprite_step == 14 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_outfit("jihyun") == "office"
        advance until eval sprite_step == 15 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_outfit("jihyun") == "casual"
        pause 1.0
        screenshot "sprite-15-jihyun-weekend-casual.png" max_pixel_difference 500
        # 진지한 장(리아 R04)에서는 손 흔드는 포즈 대신 두 손 모은 pose03
        advance until eval sprite_step == 16 and renpy.get_screen("say") timeout 10.0
        assert eval heroine_outfit("ria") == "office" and "_office_pose03_" in heroine_sprite_path("ria")
        pause 1.0
        screenshot "sprite-16-ria-calm-pose03.png" max_pixel_difference 500
        advance until screen "main_menu" timeout 20.0

    teardown:
        exit
