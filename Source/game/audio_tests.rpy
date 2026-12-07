# 배경음 체계 검사(silk_audio.rpy). 배포 패키지에 넣지 않는다(options.rpy의 *_tests.rpyc 제외 규칙).
# 정식 곡 파일이 아직 없으므로, 정식 곡이 있는 상황은 BgmProbe.files에 임시곡 경로를 넣어 흉내 낸다.

init python:
    def audio_playing():
        return renpy.music.get_playing("music")

label test_audio_entry:
    scene bg plain
    $ location = "월요일 오후 · 사무실"
    "사무실 장면."
    $ location = "토요일 오후 · 동네 카페"
    "카페 장면."
    $ location = "같은 날 밤 · 각자의 집, 개인 메시지"
    "메시지 장면."
    $ location = "다음 날 월요일 아침 · 각자의 출근길"
    "아침 출근 장면."
    $ location = "지난 금요일 밤 · 피칭 리허설 뒤 TF 회식"
    "회식 장면."
    "회식 장면 계속."
    return

label test_audio_cue_entry:
    scene bg plain
    call ria_r13_audio_probe
    "다음 장면."
    return

# 장면 라벨 흉내. BGM_SCENE_RE에 맞는 이름이 아니므로 직접 표에 넣고 시험한다.
label ria_r13_audio_probe:
    $ location = "일요일 오후 다섯 시 십 분 · 역 근처 카페"
    "갈등 장면."
    $ bgm("silence")
    "정적."
    $ bgm_auto()
    "지정 해제."
    return

testsuite audio_checks:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    testcase mood_rules:
        assert eval silk_bgm_mood("월요일 오후 · 사무실", "") == "office"
        assert eval silk_bgm_mood("토요일 오후 · 동네 카페", "") == "cafe"
        assert eval silk_bgm_mood("토요일 밤 · 동네 카페", "") == "night"
        assert eval silk_bgm_mood("지난 금요일 밤 · 피칭 리허설 뒤 TF 회식", "") == "nightout"
        assert eval silk_bgm_mood("화요일 밤 · 각자의 집, 메시지", "") is None
        assert eval silk_bgm_mood("피칭 당일 오후 · 클라이언트사 대회의실", "") == "pitch"
        assert eval silk_bgm_mood("", "ria_good") == "ending"
        assert eval silk_bgm_mood("", "ria_relationship_closed") == "ending_closed"
        assert eval silk_is_morning("다음 날 월요일 아침 · 각자의 출근길", "evening")
        assert eval not silk_is_morning("다음 날 일요일 아침 · 유진의 집", "home")
        assert eval bool(BGM_SCENE_RE.match("ria_r13")) and bool(BGM_SCENE_RE.match("c05")) and not BGM_SCENE_RE.match("ria_r12_contact_line")
        assert eval len(BGM_TRACKS) == len(BGM_BY_ID) == 24
        assert eval all(v in BGM_BY_ID for v in BGM_SCENE_CUES.values()) and all(v in BGM_BY_ID for v in BGM_LOCATION_CUES.values())
        assert eval all(v in BGM_BY_ID for v in SILK_MOOD_TO_BGM.values()) and set(SILK_MOOD_TO_BGM) == set(SILK_BGM)
        assert eval bgm_file("theme_ria") == "audio/bgm/heroines/bgm_theme_ria.ogg"
        assert eval config.main_menu_music == "audio/bgm/title.ogg"

    testcase legacy_fallback_without_new_files:
        run Start("test_audio_entry")
        advance until eval location == "월요일 오후 · 사무실" timeout 20.0
        pause 2.0
        assert eval audio_playing() == "audio/bgm/office.ogg"
        advance
        pause 2.0
        assert eval audio_playing() == "audio/bgm/cafe.ogg"
        advance
        pause 2.0
        assert eval audio_playing() == "audio/bgm/cafe.ogg"
        advance
        pause 2.0
        assert eval audio_playing() == "audio/bgm/evening.ogg"
        advance
        pause 2.0
        assert eval audio_playing() == "audio/bgm/night.ogg"

    testcase new_files_cues_and_loop_points:
        $ BgmProbe.files = ({"office_work": "audio/bgm/home.ogg", "morning": "audio/bgm/pitch.ogg", "night_out": "audio/bgm/ending.ogg", "conflict": "audio/bgm/title.ogg"})
        $ BGM_SCENE_CUES["ria_r13_audio_probe"] = "conflict"
        $ BGM_BY_ID["night_out"] = BGM_BY_ID["night_out"][:5] + (4.25,)
        run Start("test_audio_entry")
        advance until eval location == "월요일 오후 · 사무실" timeout 20.0
        pause 2.0
        assert eval audio_playing() == "audio/bgm/home.ogg"
        advance
        pause 2.0
        assert eval audio_playing() == "audio/bgm/cafe.ogg"
        advance
        advance
        pause 2.0
        assert eval audio_playing() == "audio/bgm/pitch.ogg"
        advance
        pause 2.0
        assert eval audio_playing() == "<loop 4.250>audio/bgm/ending.ogg"
        run MainMenu(confirm=False)
        run Start("test_audio_cue_entry")
        advance until eval location == "일요일 오후 다섯 시 십 분 · 역 근처 카페" timeout 20.0
        pause 2.0
        assert eval bgm_cue == "conflict" and audio_playing() == "audio/bgm/title.ogg"
        advance
        pause 2.5
        assert eval audio_playing() is None
        advance
        pause 2.0
        assert eval bgm_cue is None and audio_playing() == "audio/bgm/cafe.ogg"
        $ del BGM_SCENE_CUES["ria_r13_audio_probe"]
        $ BGM_BY_ID["night_out"] = BGM_BY_ID["night_out"][:5] + (None,)
        $ BgmProbe.files = None

    testcase save_load_resync:
        $ BgmProbe.files = ({"conflict": "audio/bgm/title.ogg"})
        $ BGM_SCENE_CUES["ria_r13_audio_probe"] = "conflict"
        run Start("test_audio_cue_entry")
        advance until eval location == "일요일 오후 다섯 시 십 분 · 역 근처 카페" timeout 20.0
        pause 2.0
        run FileSave(1, confirm=False)
        pause 2.0
        run MainMenu(confirm=False)
        pause 0.5
        run FileLoad(1, confirm=False)
        pause 1.0
        assert eval bgm_cue == "conflict" and audio_playing() == "audio/bgm/title.ogg"
        $ del BGM_SCENE_CUES["ria_r13_audio_probe"]
        $ BgmProbe.files = None
