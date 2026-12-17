# 소리: 장소 분위기에 맞춘 배경음과 화면 효과음.
#
# 2026-12-07 BGM 체계 확장(Docs/audio/BGM_오디오시스템_v1.md):
#  - 곡은 ID로 부른다(BGM_TRACKS). 정식 곡 파일은 audio/bgm/<분류>/bgm_<ID>.ogg.
#  - 정식 곡 파일이 아직 없으면, 예전처럼 장소 분위기별 임시곡(audio/bgm/*.ogg,
#    Source/tools/make_audio.py로 합성)을 쓴다. 그래서 파일을 넣기 전에는 동작이 바뀌지 않는다.
#  - 장면 지정(BGM_SCENE_CUES·BGM_LOCATION_CUES)은 해당 정식 곡 파일이 있을 때만 적용된다.
#  - 우선순위: 친밀한 본장면 컷 > 대본의 bgm() 지정 > 장소 지정 > 장면 지정 > 엔딩 > 장소 분위기.
#  - 매 상호작용마다 목표 곡을 다시 계산하므로, 저장·불러오기·되돌리기 뒤에도 같은 곡으로 맞춰진다.
#    이미 같은 곡이 재생 중이면 다시 시작하지 않는다.

define config.main_menu_music = bgm_menu_music()
define config.enter_sound = "audio/sfx/menu.ogg"
define config.exit_sound = "audio/sfx/menu.ogg"
define config.default_music_volume = 0.7
define config.default_sfx_volume = 0.8
define config.fade_music = 1.2

style button:
    hover_sound "audio/sfx/hover.ogg"
    activate_sound "audio/sfx/click.ogg"

style silk_choice_button:
    activate_sound "audio/sfx/pick.ogg"

# 대본에서 bgm("id")로 지정한 곡. 다음 장면 라벨에 들어가거나 bgm_auto()를 부르면 풀린다.
default bgm_cue = None
default bgm_cue_manual = False
# 환경음(빗소리 등) 이름. 수동 지정이 없으면 장소 문구에 맞춰 자동으로 잔잔하게 깐다.
default bgm_ambience = None
default bgm_ambience_manual = False

init -6 python:
    import re

    # ── 곡 목록 ──────────────────────────────────────────────
    # id, 분류 폴더, 한글 곡명, 영문 곡명, 반복 여부, 반복 시작 지점(초, 정식 파일 검수 뒤 기록).
    # 목록 순서가 OST 감상 순서다. 상세 기획: AudioAssets/bgm_manifest.csv
    BGM_TRACKS = [
        ("main_title", "main", "퇴근 후, 우리", "After Work, With You", True, 39.226),
        ("theme_ria", "heroines", "지도에 없는 저녁", "An Evening Not on the Map", True, 6.479),
        ("theme_jihyun", "heroines", "결론은 보류", "Conclusion Pending", True, 33.621),
        ("theme_yujin", "heroines", "창가의 스케치", "Sketch by the Window", True, 20.379),
        ("theme_seoyun", "heroines", "시럽은 빼고", "No Syrup, Please", True, 4.011),
        ("morning", "daily", "편한 신발을 신고 오세요", "Wear Comfortable Shoes", True, 35.900),
        ("office_work", "daily", "GY브랜딩 3층", "GY Branding, Third Floor", True, 34.516),
        ("lunch_cafe", "daily", "두부 반쪽", "Half a Block of Tofu", True, 32.961),
        ("after_work", "daily", "퇴근길 신호등", "Crosswalk After Work", True, 14.428),
        ("night_out", "daily", "2차는 포차", "Second Round at the Tent Bar", True, 32.285),
        ("late_night", "daily", "읽음 표시", "Read at Midnight", True, 16.604),
        ("home", "daily", "각자의 집", "Two Separate Rooms", True, 13.862),
        ("comedy", "daily", "들킬 뻔했다", "Almost Caught", True, 32.622),
        ("date", "romance", "토요일 오후 두 시", "Saturday, 2 p.m.", True, 33.043),
        ("heartbeat", "romance", "반 걸음", "Half a Step Closer", True, 5.851),
        ("confession", "romance", "농담 아니야", "I'm Not Joking", True, 5.765),
        ("intimate", "romance", "불을 끄지 않은 방", "The Lamp Stays On", True, None),
        ("serious_talk", "drama", "할 말이 있어", "There's Something I Need to Say", True, 13.154),
        ("conflict", "drama", "답장 없는 밤", "A Night Without Reply", True, 5.575),
        ("pitch_tension", "drama", "피칭 D-1", "Pitch, D-1", True, 36.502),
        ("christmas", "ending", "철수한 트리 아래", "Under the Taken-Down Tree", True, 28.609),
        ("epilogue", "ending", "초여름, 우리", "Early Summer, Us", True, 3.766),
        ("ending_closed", "ending", "서로의 자리로", "Back to Our Own Places", True, 14.806),
        ("credits", "ending", "퇴근 후, 우리 (엔딩 편곡)", "After Work, With You (Credits)", False, None),
    ]
    BGM_BY_ID = {t[0]: t for t in BGM_TRACKS}

    class BgmProbe(object):
        # 엔진 검사(audio_tests.rpy) 전용: 정식 곡 파일 대신 쓸 경로 표. 게임에서는 항상 None.
        files = None

    def bgm_file(bgm_id):
        if BgmProbe.files is not None:
            return BgmProbe.files.get(bgm_id, "audio/bgm/__missing__/%s.ogg" % bgm_id)
        t = BGM_BY_ID[bgm_id]
        return "audio/bgm/%s/bgm_%s.ogg" % (t[1], bgm_id)

    def bgm_play_name(path, bgm_id=None):
        # 반복 시작 지점이 있으면 Ren'Py 부분 재생 문법으로 앞부분(인트로)을 반복에서 뺀다.
        t = BGM_BY_ID.get(bgm_id)
        if t and t[5]:
            return "<loop %.3f>%s" % (t[5], path)
        return path

    def bgm_resolve(bgm_id, legacy=None):
        # 정식 곡 → 임시곡 → None 순서. 재생 이름(반복 지점 포함)을 돌려준다.
        if bgm_id in BGM_BY_ID:
            path = bgm_file(bgm_id)
            if renpy.loadable(path):
                return bgm_play_name(path, bgm_id)
        if legacy and renpy.loadable(legacy):
            return legacy
        return None

    def bgm_menu_music():
        return bgm_resolve("main_title", "audio/bgm/title.ogg") or "audio/bgm/title.ogg"

    # ── 장소 분위기(예전 체계, 임시곡과 1:1) ──────────────────────
    SILK_BGM = {
        "title": "audio/bgm/title.ogg",
        "office": "audio/bgm/office.ogg",
        "cafe": "audio/bgm/cafe.ogg",
        "evening": "audio/bgm/evening.ogg",
        "night": "audio/bgm/night.ogg",
        "nightout": "audio/bgm/night.ogg",
        "home": "audio/bgm/home.ogg",
        "pitch": "audio/bgm/pitch.ogg",
        "ending": "audio/bgm/ending.ogg",
        "ending_closed": "audio/bgm/ending.ogg",
    }
    SILK_MOOD_TO_BGM = {
        "title": "main_title",
        "office": "office_work",
        "cafe": "lunch_cafe",
        "evening": "after_work",
        "night": "late_night",
        "nightout": "night_out",
        "home": "home",
        "pitch": "pitch_tension",
        "ending": "epilogue",
        "ending_closed": "ending_closed",
    }

    # 위에서부터 먼저 맞는 규칙을 쓴다. 장소 문자열의 '·' 뒤쪽(장소)만 본다.
    SILK_MOOD_RULES = (
        ("nightout", ("회식", "포차")),
        ("night", ("모텔", "숙소")),
        ("evening", ("집 앞",)),
        ("cafe", ("카페", "찻집", "서점", "책방", "전시", "식당", "가게")),
        ("home", ("집", "작업실")),
        ("evening", ("퇴근", "옥상", "횡단보도", "계단", "역", "골목", "산책", "공원", "벤치", "정류장", "길", "앞", "강변")),
    )

    def silk_bgm_mood(location, ending):
        if ending in SILK_ENDINGS:
            return "ending_closed" if ending.endswith("_relationship_closed") else "ending"
        location = location or ""
        if any(w in location for w in ("메시지", "연락")):
            return None
        when, _, place = location.rpartition("·")
        place = place.strip()
        if "피칭 당일" in when and ("클라이언트사" in place or "회의" in place):
            return "pitch"
        mood = "office"
        for name, words in SILK_MOOD_RULES:
            if any(w in place for w in words):
                mood = name
                break
        if "밤" in when and mood in ("evening", "cafe"):
            mood = "night"
        return mood

    def silk_is_morning(location, mood):
        # 아침 출근 장면. 정식 출근 곡이 있을 때만 바꾸고, 없으면 원래 분위기의 임시곡을 쓴다.
        when = (location or "").rpartition("·")[0]
        return mood in ("office", "evening") and any(w in when for w in ("아침", "출근"))

    # ── 장면 지정(정식 곡 파일이 있을 때만 적용) ──────────────────
    # 키는 라벨 이름. 값이 None이면 장소 분위기를 따른다.
    # 초안: 실제 곡이 들어오면 장면을 들으며 조정한다(Docs/audio/BGM_오디오시스템_v1.md).
    BGM_SCENE_CUES = {"prologue": "morning", "spring_story": "morning"}
    for _h in ("ria", "jihyun", "yujin", "seoyun"):
        BGM_SCENE_CUES.update({
            _h + "_r01": "theme_" + _h,
            _h + "_r02": "date",
            _h + "_r04": "heartbeat",
            _h + "_r13": "conflict",
            _h + "_r14": "serious_talk",
            _h + "_sp1": "theme_" + _h,
            _h + "_sp2": "theme_" + _h,
            _h + "_x01": "christmas",
            _h + "_e01": "epilogue",
            _h + "_breakup": "ending_closed",
        })
    del _h

    # 장면 경계로 보는 라벨. 여기에 들어가면 이전 장면 지정이 풀린다.
    BGM_SCENE_RE = re.compile(
        r"^(?:(?:ria|jihyun|yujin|seoyun)_(?:r\d\d|o\d\d|e01|x0\d|n0\d|sp\d|breakup)"
        r"|c0\d|prologue|spring_story|work_(?:verify|coord|test)\d\d)$")

    # 정확한 장소 문자열에 붙는 지정. 장면 지정보다 우선한다.
    BGM_LOCATION_CUES = {
        "피칭 전날 밤 · 사무실": "pitch_tension",
        "피칭 당일 저녁 · 회사 옥상": "confession",
        "피칭 당일 저녁 · 회사 비상계단": "confession",
        "피칭 당일 저녁 · 회사 앞 횡단보도": "confession",
        "피칭 당일 저녁 · 클라이언트사 엘리베이터 앞": "confession",
    }

    def silk_sfx(name):
        path = "audio/sfx/%s.ogg" % name
        if renpy.is_skipping() or not renpy.loadable(path):
            return
        renpy.play(path, channel="audio")

init -5 python:
    # 환경음 채널. 음량은 효과음 막대를 따르되 대사와 배경음을 가리지 않게 30%로 낮춰 깐다.
    renpy.music.register_channel("ambience", mixer="sfx", loop=True)
    renpy.music.set_volume(0.30, channel="ambience")

    AMBIENCE_NIGHT_WORDS = ("밤", "야근", "자정", "열한 시", "열 시", "아홉 시", "깊은")

    def silk_auto_ambience(location):
        loc = location or ""
        if not loc or any(w in loc for w in ("메시지", "연락", "전화")):
            return None
        if any(w in loc for w in ("지하철", "기차")):
            return "subway_car"
        if any(w in loc for w in ("비 ", "비가", "비 오", "빗소리", "우산")):
            if any(w in loc for w in ("집", "작업실", "방", "거실")):
                return "rain_glass"
            return "rain_awning"
        if any(w in loc for w in ("횡단보도", "정류장", "회사 앞", "역 앞", "퇴근길", "출근길")):
            return "crosswalk"
        if any(w in loc for w in ("카페", "북카페", "찻집")):
            return "cafe_room"
        if any(w in loc for w in ("집", "작업실")) and any(w in loc for w in ("저녁",) + AMBIENCE_NIGHT_WORDS):
            return "room_evening"
        if any(w in loc for w in ("사무실", "회의", "디자인 작업 공간", "공용 테이블", "탕비실", "휴게 라운지", "GY브랜딩")):
            if any(w in loc for w in AMBIENCE_NIGHT_WORDS):
                return "office_late"
            return "office_day"
        return None

init 8 python:
    def bgm(bgm_id):
        """대본에서 곡을 직접 지정한다. 다음 장면 라벨이나 bgm_auto()까지 유지.
        "silence"는 배경음을 천천히 멈춘다. 정식 곡 파일이 없으면 장소 분위기를 따른다."""
        if bgm_id != "silence" and bgm_id not in BGM_BY_ID:
            if config.developer:
                raise Exception("알 수 없는 BGM ID: %r" % (bgm_id,))
            return
        renpy.store.bgm_cue = bgm_id
        renpy.store.bgm_cue_manual = True
        silk_audio_check()

    def bgm_auto():
        renpy.store.bgm_cue = None
        renpy.store.bgm_cue_manual = False
        silk_audio_check()

    def amb(name=None):
        """환경음을 직접 켜거나("rain_glass"), 무음으로 끄거나("silence"), 자동(None)으로 돌린다."""
        if name is None:
            renpy.store.bgm_ambience = None
            renpy.store.bgm_ambience_manual = False
        else:
            renpy.store.bgm_ambience = None if name in ("silence", "off", "") else name
            renpy.store.bgm_ambience_manual = True
        bgm_ambience_check()

    def bgm_target():
        """지금 재생해야 할 곡. 재생 이름, ""(멈춤), None(지금 곡 유지)."""
        st = renpy.store
        if getattr(st, "event_cut_active", False):
            path = bgm_resolve("intimate")
            if path:
                return path
        cue = st.bgm_cue
        if cue == "silence" and st.bgm_cue_manual:
            return ""
        if cue and st.bgm_cue_manual:
            path = bgm_resolve(cue)
            if path:
                return path
        location = getattr(st, "location", "") or ""
        if location in BGM_LOCATION_CUES:
            path = bgm_resolve(BGM_LOCATION_CUES[location])
            if path:
                return path
        if cue and not st.bgm_cue_manual:
            path = bgm_resolve(cue)
            if path:
                return path
        mood = silk_bgm_mood(location, getattr(st, "ending", ""))
        if mood is None:
            return None
        if silk_is_morning(location, mood):
            path = bgm_resolve("morning")
            if path:
                return path
        return bgm_resolve(SILK_MOOD_TO_BGM[mood], SILK_BGM[mood])

    def bgm_ambience_check():
        st = renpy.store
        if getattr(st, "bgm_ambience_manual", False):
            name = st.bgm_ambience
        else:
            name = None if getattr(st, "ending", "") in SILK_ENDINGS else silk_auto_ambience(getattr(st, "location", ""))
        path = "audio/ambience/%s.ogg" % name if name else None
        playing = renpy.music.get_playing("ambience")
        if path and renpy.loadable(path):
            if playing != path:
                renpy.music.play(path, channel="ambience", loop=True, fadein=1.5, fadeout=1.5)
        elif playing:
            renpy.music.stop("ambience", fadeout=1.5)

    def silk_audio_check():
        st = renpy.store
        if st.main_menu:
            return
        target = bgm_target()
        if target == "":
            if renpy.music.get_playing("music"):
                renpy.music.stop("music", fadeout=1.4)
        elif target:
            playing = renpy.music.get_playing("music")
            looping = renpy.music.get_loop("music") or []
            if playing != target:
                renpy.music.play(target, channel="music", loop=True, fadeout=1.5, fadein=1.6, if_changed=True)
            elif looping and target not in looping:
                # 페이드아웃 중인 같은 곡 뒤에 다른 곡(예: 메인 메뉴 곡)이 대기 중이면
                # get_playing만으로는 같아 보인다. 대기열까지 보고 다시 맞춘다(불러오기 직후).
                renpy.music.play(target, channel="music", loop=True, fadeout=1.5, fadein=1.6)
        bgm_ambience_check()

    config.start_interact_callbacks.append(silk_audio_check)

    def bgm_label_callback(name, abnormal):
        # 장면 라벨에 들어가면 그 장면의 지정으로 바꾼다(없으면 장소 분위기).
        if name in BGM_SCENE_CUES or BGM_SCENE_RE.match(name):
            renpy.store.bgm_cue = BGM_SCENE_CUES.get(name)
            renpy.store.bgm_cue_manual = False
            renpy.store.bgm_ambience = None
            renpy.store.bgm_ambience_manual = False

    config.label_callbacks.append(bgm_label_callback)

init 9 python:
    # OST 감상 모드용. 게임에서 한 번 들은 정식 곡만 열린다(renpy.seen_audio).
    # 감상 화면은 아직 없다. 화면을 만들 때 bgm_room.Play(...) 등을 사용한다.
    bgm_room = MusicRoom(channel="music", fadeout=1.0, fadein=0.5, loop=True, single_track=True)
    for _t in BGM_TRACKS:
        if renpy.loadable(bgm_file(_t[0])):
            bgm_room.add(bgm_file(_t[0]))
    del _t
