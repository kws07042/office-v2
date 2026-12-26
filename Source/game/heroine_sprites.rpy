default date_outfit = set()
# 히로인 입상: 말하는 히로인을 무대 가운데에 세운다.
# 의상은 장소 문구(location)로, 포즈는 장면마다 하나로, 표정은 대사 내용으로 고른다.
# 의상은 리깅하는 것만 쓴다: 업무복(office)·사복(casual)·특별복(special)·속옷(underwear).
# 장소 규칙이 맞지 않는 장면(성인 장면 등)은 맥락으로 직접 정한다:
#                                  $ wear("ria", "underwear")   (같은 장면이 이어지는 동안 유지)
#                                  $ wear("ria")                (장소 규칙으로 되돌림)
# 대본에서 표정을 직접 정하려면:  $ face("ria", "sad")   (다음 장소가 바뀔 때까지 유지)
#                                  $ face("ria")          (자동으로 되돌림)

default heroine_face_lock = {}
default heroine_face_auto = {}
default heroine_face_lock_location = {}
default stage_closeup = None
default stage_closeup_location = None
# 히로인마다 마지막으로 보여 준 의상과 그때의 장소. 같은 장면 안에서 옷이 갑자기 바뀌지 않게 한다.
default heroine_outfit_memory = {}
# 대본에서 직접 정한 의상과 그때의 장소(wear). 장소 규칙보다 먼저 쓴다.
default heroine_outfit_wear = {}

init -4 python:
    import re as _hs_re
    import zlib as _hs_zlib

    HEROINES = ("ria", "jihyun", "yujin", "seoyun")
    HEROINE_HOME = {
        "ria": ("리아의 집",),
        "jihyun": ("지현의 집",),
        "yujin": ("유진의 집",),
        "seoyun": ("서윤의 집",),
    }
    # 서윤은 작업실에서 지낸다. 작업실에서는 사복으로 둔다.
    HEROINE_HOME_MORNING = {"seoyun": ("서윤의 작업실",)}
    # 게임 폴더의 입상 파일을 보고 (인물, 의상, 포즈)별로 있는 표정을 모은다.
    def _hs_scan_sprites():
        found = {}
        for path in renpy.list_files():
            m = _hs_re.match(r"images/characters/(ria|jihyun|yujin|seoyun)/(?:ria|jihyun|yujin|seoyun)_(office|casual|special|underwear)_(pose\d\d)_([a-z]+)\.png$", path)
            if m:
                found.setdefault((m.group(1), m.group(2), m.group(3)), set()).add(m.group(4))
        # 리깅 파츠가 있는 포즈는 모든 표정을 얼굴 파츠로 바꿀 수 있다.
        for key in RIG_PARTS:
            who, outfit, pose = key.split("_")
            if rig_ready(who, outfit, pose):
                found.setdefault((who, outfit, pose), set()).update(rig_expressions(who, outfit, pose))
        # 옷만 바꾼 실시간 리그 의상(정지 입상·파츠 없이 live 폴더만 있는 것)도 쓸 수 있는 의상으로 센다.
        for (who, key) in LIVE_RIG_BASE:
            outfit, pose = key.split("_", 1)
            if outfit in ("office", "casual", "special", "underwear") and live_rig_ready(who, outfit, pose):
                found.setdefault((who, outfit, pose), set()).update(live_rig_expressions(who, outfit, pose))
        return found
    SPRITE_SET = _hs_scan_sprites()

    # 그 포즈에 없는 표정은 가장 가까운 표정으로 바꾼다.
    SPRITE_FALLBACK = {
        "teary": ("sad", "serious", "neutral"),
        "laugh": ("smile",),
        "surprise": ("blush", "neutral"),
        "pout": ("serious", "neutral"),
        "sad": ("serious", "neutral"),
        "serious": ("neutral",),
        "blush": ("smile",),
        "smile": ("neutral",),
    }
    # 표정 이름은 기존 리아 표정 변수와도 맞춘다.
    RIA_LEGACY_FACE = {"smile": "smile", "shy": "blush", "serious": "serious"}

    WEEKEND_WORDS = ("토요일", "일요일", "휴일", "쉬는 날", "주말")
    # 예전 생활복·겨울옷은 리깅하지 않는다. 집에서는 사복, 겨울 퇴근길·행사장은 업무복으로 보여 준다.
    OUTFIT_ALIAS = {"home": "casual", "winter": "office"}
    # 그림이 아직 없는 의상은 가까운 의상으로 대신한다(속옷·특별복 리깅 전에는 사복).
    OUTFIT_FALLBACK = {"underwear": ("casual", "office"), "special": ("casual", "office"), "casual": ("office",)}
    WORKPLACE_WORDS = ("회사", "사무실", "회의", "탕비실", "GY브랜딩", "클라이언트사", "작업 공간", "공용",
        "협업", "옥상", "비상계단", "복도", "엘리베이터", "현장", "행사장", "출장", "피칭", "검토", "출근",
        "퇴근", "회식", "리허설", "야근", "안내 공간", "숙소", "점심")
    INDOOR_WORK_WORDS = ("사무실", "회의", "탕비실", "작업 공간", "공용", "복도", "협업", "안내 공간")
    HIDDEN_PLACE_WORDS = ("메시지", "각자의", "연락", "전화")

    # 이별·사과·아픔이 분명한 말은 다른 단어보다 먼저 슬픈 얼굴로 둔다("좋아하지만 그만 만나자" 같은 줄).
    STRONG_SAD_WORDS = ("그만 만나", "여기까지 하자", "여기까지 해요", "여기서 멈추자", "헤어지", "끝내자", "끝내겠",
        "아파", "속상", "눈물", "울고", "울었", "미안해", "죄송해요")
    FACE_RULES = (
        ("laugh", ("하하", "푸핫", "ㅋㅋ", "크크", "웃겨", "깔깔")),
        ("blush", ("좋아해", "사랑해", "보고 싶", "설레", "부끄", "키스", "입맞", "안아", "같이 있고 싶", "두근", "예뻐", "귀여")),
        ("surprise", ("어?", "에?", "뭐?", "네?", "헉", "엇", "앗", "?!", "!?", "깜짝", "진짜?", "정말?")),
        ("sad", ("미안", "죄송", "서운", "슬프", "힘들", "무서", "외로", "걱정")),
        ("pout", ("흥", "치사", "몰라", "됐거든", "너무해", "삐졌", "반칙")),
        ("serious", ("확인", "일정", "마감", "자료", "보고", "검토", "결정", "문제", "위험", "설명", "이유", "솔직히", "진지", "결론")),
        ("smile", ("고마", "다행", "좋아", "좋네", "좋았", "재밌", "재미있", "ㅎㅎ", "후후", "맛있", "합격", "최고", "~", "♪", "!")),
    )
    # 갈등 장면이 아닐 때만 적용하는 은근한 설렘·유혹 표현(무표정 고백·첫밤 제안 방지).
    ROMANTIC_BLUSH_WORDS = (
        "사귀자", "사귀어", "사귀고 싶", "사귈래", "사귀는 거", "연인으로", "연애하고 싶",
        "같이 밤", "밤 보내", "밤을 보내", "자고 가", "집에 가지 마", "그냥 가지 마",
        "내일 아침까지", "얼굴이 너무 가까", "귀까지 새빨개", "얼굴 빨개", "볼이 붉",
        "심장", "떨려", "떨리네", "떨리는데", "떨릴 줄", "잠깐 기대도", "기대고 싶", "손 잡고 싶",
        "그 말에 약한", "탐나지만",
    )
    ROMANTIC_SMILE_WORDS = (
        "더 있다", "조금만 더 있", "일찍 가자", "얼굴 한 번 더", "얼굴 보니까", "팔짱",
        "기다렸어", "기다렸는데", "내 옆자리", "오래 볼 사람",
    )
    # 갈등·이별 장면(장 제목으로 판별)에서는 "!"·"~"만으로 웃지 않고, 크게 웃음·삐짐도 쓰지 않는다.
    TENSE_CHAPTER_MARKERS = ("R13 ·", "R14 ·", "재미없는 날의 대답", "결론부터 말할게", "제 말로 할게요", "농담 없이 하는 말")
    TENSE_IGNORED_MARKS = ("~", "♪", "!")

    def _hs_place():
        return getattr(renpy.store, "location", "") or ""

    def heroine_has_outfit(who, outfit):
        return any(w == who and o == outfit for (w, o, p) in SPRITE_SET)

    def heroine_available_outfit(who, outfit):
        outfit = OUTFIT_ALIAS.get(outfit, outfit)
        for name in (outfit,) + OUTFIT_FALLBACK.get(outfit, ()):
            if heroine_has_outfit(who, name):
                return name
        return outfit

    def wear(who, outfit=None):
        """장면 맥락으로 의상을 정한다. 같은 장면이 이어지는 동안 장소 규칙·데이트 옷보다 먼저 쓴다."""
        st = renpy.store
        table = dict(st.heroine_outfit_wear)
        if outfit:
            table[who] = (OUTFIT_ALIAS.get(outfit, outfit), _hs_place(), getattr(st, "chapter", ""))
        else:
            table.pop(who, None)
        st.heroine_outfit_wear = table
        memory = dict(st.heroine_outfit_memory)
        memory.pop(who, None)
        st.heroine_outfit_memory = memory

    def heroine_worn(who, place):
        # 장(chapter)이 바뀌면 끝난다. 같은 장 안에서는 장소가 같거나 장면이 이어질 때만 쓴다.
        worn = getattr(renpy.store, "heroine_outfit_wear", {}).get(who)
        if worn and worn[2] == getattr(renpy.store, "chapter", "") and (worn[1] == place or heroine_scene_continues(place)):
            return worn[0]
        return None

    def date_outfit_on(who):
        """R12 데이트: 그날을 위해 고른 옷(special) 입상을 보여 준다. 다음 날 아침이 되면 저절로 꺼진다."""
        renpy.store.date_outfit = set(renpy.store.date_outfit) | {who}

    def date_outfit_off(who):
        renpy.store.date_outfit = set(renpy.store.date_outfit) - {who}

    # 날짜·때를 말하는 낱말. 장소 문구에 이런 말이 없거나 "같은"으로 시작하면 앞 장면에서 이어진다고 본다.
    TIME_MARKERS = _hs_re.compile(r"(다음 |요일|아침|오전|오후|점심|저녁|밤|새벽|다음 날|다음날|주말|당일|전날|평일|휴일|[0-9]+월|[0-9]+일)")

    def heroine_scene_continues(place):
        place = (place or "").strip()
        return place.startswith("같은") or not TIME_MARKERS.search(place)

    def heroine_outfit(who, place=None):
        place = _hs_place() if place is None else place
        return heroine_available_outfit(who, heroine_wanted_outfit(who, place))

    def heroine_wanted_outfit(who, place):
        worn = heroine_worn(who, place)
        if worn:
            return worn
        # R12 데이트 옷이 켜져 있으면 장면이 이어져도 데이트 옷을 먼저 쓴다.
        if who in renpy.store.date_outfit and "아침" not in place and "다음 날" not in place and heroine_has_outfit(who, "special"):
            return "special"
        # 같은 장면이 이어지면(예: "회사 앞" 다음 "둘이 앉은 자리", "같은 날 저녁 · 카페 밖 골목") 입던 옷을 그대로 둔다.
        memory = getattr(renpy.store, "heroine_outfit_memory", {}).get(who)
        if memory and (memory[1] == place or heroine_scene_continues(place)):
            return memory[0]
        return heroine_outfit_rule(who, place)

    def heroine_scene_anchor(who, place):
        # 장면이 시작된 장소 문구. 포즈는 이것으로 골라 같은 장면 안에서 자세가 바뀌지 않게 한다.
        memory = getattr(renpy.store, "heroine_outfit_memory", {}).get(who)
        if memory and len(memory) > 2 and (memory[1] == place or heroine_scene_continues(place)):
            return memory[2]
        return place

    def heroine_outfit_rule(who, place):
        # 히로인의 집 안은 사복. "유진의 집 앞"처럼 집 밖이면 집으로 보지 않는다.
        if any(word in place and (word + " 앞") not in place for word in HEROINE_HOME.get(who, ())):
            return "casual"
        own_studio = any(word in place for word in HEROINE_HOME_MORNING.get(who, ()))
        at_work = any(word in place for word in WORKPLACE_WORDS)
        indoor_work = any(word in place for word in INDOOR_WORK_WORDS) or "회사 회의실" in place
        if any(word in place for word in WEEKEND_WORDS):
            return "office" if indoor_work or any(word in place for word in ("맡은 행사장", "현장")) else "casual"
        if own_studio:
            return "casual"
        if at_work or "평일" in place or any(day in place for day in ("월요일", "화요일", "수요일", "목요일", "금요일")):
            return "office"
        return "casual"

    def heroine_poses(who, outfit):
        return sorted(pose for (w, o, pose) in SPRITE_SET if w == who and o == outfit) or ["pose01"]

    def heroine_pose(who, outfit, place=None, face=None):
        place = _hs_place() if place is None else place
        poses = heroine_poses(who, outfit)
        # 직접 정한 표정(예: 울먹)이 이 의상의 어느 포즈에만 있으면 그 포즈를 쓴다.
        if face:
            with_face = [p for p in poses if face in SPRITE_SET.get((who, outfit, p), ())]
            if with_face:
                return with_face[0]
        # 같은 장면 안에서는 몸이 바뀌지 않게 장소 문구로 포즈를 하나 고른다(업무복은 절반이 기본 포즈).
        roll = _hs_zlib.crc32((who + "|" + place).encode("utf-8"))
        if outfit == "office" and len(poses) >= 3:
            return ("pose01", "pose01", poses[1], poses[2])[roll % 4]
        return poses[roll % len(poses)]

    def heroine_tense_scene(chapter=None):
        chapter = getattr(renpy.store, "chapter", "") if chapter is None else chapter
        return any(marker in (chapter or "") for marker in TENSE_CHAPTER_MARKERS)

    def heroine_text_face(what, chapter=None):
        text = _hs_re.sub(r"\{[^}]*\}", "", what or "")
        tense = heroine_tense_scene(chapter)
        if any(word in text for word in STRONG_SAD_WORDS) and not text.rstrip().endswith("~"):
            return "sad"
        if not tense and any(word in text for word in ROMANTIC_BLUSH_WORDS):
            return "blush"
        for face, words in FACE_RULES:
            if tense and face == "smile":
                words = tuple(word for word in words if word not in TENSE_IGNORED_MARKS)
            if any(word in text for word in words):
                if tense and face in ("laugh", "pout"):
                    return "neutral"
                return face
        if not tense and any(word in text for word in ROMANTIC_SMILE_WORDS):
            return "smile"
        return "neutral"

    def heroine_resolve_face(face, outfit, pose, who="ria"):
        allowed = SPRITE_SET.get((who, outfit, pose), {"neutral"})
        seen = set()
        while face not in allowed and face not in seen:
            seen.add(face)
            face = next((alt for alt in SPRITE_FALLBACK.get(face, ()) if alt in allowed), SPRITE_FALLBACK.get(face, ("neutral",))[0])
        return face if face in allowed else "neutral"

    def heroine_face(who):
        st = renpy.store
        lock = st.heroine_face_lock.get(who)
        if lock and st.heroine_face_lock_location.get(who) == _hs_place():
            return lock
        if who == "ria" and RIA_LEGACY_FACE.get(getattr(st, "ria_expression", "base")):
            return RIA_LEGACY_FACE[st.ria_expression]
        return st.heroine_face_auto.get(who, "neutral")

    def face(who, expression=None):
        st = renpy.store
        if expression:
            st.heroine_face_lock[who] = expression
            st.heroine_face_lock_location[who] = _hs_place()
        else:
            st.heroine_face_lock.pop(who, None)

    def closeup(mode="close"):
        """리깅·파츠 합성과 충돌하지 않는 무대 카메라 거리 조절('close' 반 걸음, 'intimate' 바스트업, None 기본)."""
        st = renpy.store
        if mode in ("close", "intimate"):
            st.stage_closeup = mode
            st.stage_closeup_location = _hs_place()
        else:
            st.stage_closeup = None
            st.stage_closeup_location = None

    def current_closeup():
        st = renpy.store
        mode = getattr(st, "stage_closeup", None)
        if mode and getattr(st, "stage_closeup_location", None) == _hs_place():
            return mode
        return "normal"

    # Limit the live outfit to the lines immediately after a completed event.
    # Keep the regular wardrobe, pose history, and replay screens untouched.
    def begin_after_rig(who, slot, variant):
        st = renpy.store
        pose = {"r07": "pose01", "r12": "pose02"}.get(slot)
        key = who + "_" + slot + ":" + variant
        if (pose and st.event_main_reached and st.dialogue_cg_mode
                and st.event_presentations.get(key, {}).get("status") == "completed"
                and live_rig_ready(who, "underwear", pose)):
            st.after_rig = (who, pose, st.location, st.chapter)
            st.dialogue_cg_mode = False

    def end_after_rig():
        st = renpy.store
        if st.after_rig:
            st.dialogue_cg_mode = st.dialogue_cg_location == st.location
            st.after_rig = None

    def heroine_sprite_path(who, place=None):
        active = renpy.store.after_rig
        if (active and active[0] == who and active[2] == (_hs_place() if place is None else place)
                and active[3] == renpy.store.chapter and live_rig_ready(who, "underwear", active[1])):
            expression = heroine_resolve_face(heroine_face(who), "underwear", active[1], who)
            return "images/characters/%s/%s_underwear_%s_%s.png" % (who, who, active[1], expression)
        outfit = heroine_outfit(who, place)
        wanted = heroine_face(who)
        locked = renpy.store.heroine_face_lock.get(who) == wanted
        pose = heroine_pose(who, outfit, heroine_scene_anchor(who, _hs_place() if place is None else place), wanted if locked else None)
        expression = heroine_resolve_face(wanted, outfit, pose, who)
        return "images/characters/%s/%s_%s_%s_%s.png" % (who, who, outfit, pose, expression)

    def heroine_sprite_visible():
        st = renpy.store
        who = st.cream_focus
        if who not in HEROINES or st.dialogue_cg_mode or st.event_cut_active:
            return False
        if not cream_focus_current():
            return False
        if art_cg_path():
            return False
        if any(word in _hs_place() for word in HIDDEN_PLACE_WORDS):
            return False
        path = heroine_sprite_path(who)
        if renpy.loadable(path):
            return True
        _, outfit, pose, _ = path.split("/")[-1][:-4].split("_")
        return rig_ready(who, outfit, pose) or live_rig_ready(who, outfit, pose)

    def heroine_note_line(who):
        # 말풍선이 열리기 직전에 불린다. 이번 대사 내용으로 자동 표정을 정한다.
        what = getattr(renpy.store, "_last_raw_what", "") or ""
        renpy.store.heroine_face_auto[who] = heroine_text_face(what)
        # 이번 대사에서 보여 줄 의상을 기억해 둔다(다음 장소가 같은 장면이면 이 옷을 이어 입는다).
        place = _hs_place()
        memory = dict(renpy.store.heroine_outfit_memory)
        memory[who] = (heroine_outfit(who, place), place, heroine_scene_anchor(who, place))
        renpy.store.heroine_outfit_memory = memory
        # 직접 정한 의상은 장면이 이어지는 동안 장소 문구를 따라가고, 장면이 바뀌면 끝난다.
        table = dict(renpy.store.heroine_outfit_wear)
        if who in table:
            if heroine_worn(who, place):
                table[who] = (table[who][0], place, table[who][2])
            else:
                table.pop(who)
            renpy.store.heroine_outfit_wear = table

    # 무대에 놓는 크기: 전신을 자르지 않고 그려 다리는 대화창 뒤·아래로 이어지게 한다.
    # 184장 중 손이 가장 낮은 그림(리아 생활복 pose02)의 손끝이 569px이라, 92%로 줄이고 ypos 2에 두면
    # 모든 히로인의 손이 대화창 윗선(536) 위에 보인다. 게임용 사본은 676×1014.
    # (위 숫자는 1280x720 기준. 1920x1080 전환 뒤 화면 좌표는 LAYOUT_SCALE배: 대화창 윗선 804.)
    SPRITE_SIZE = (676, 1014)

    # 고해상도 입상(예: 1024×1536)은 같은 배치를 그대로 키운 그림이다. 픽셀 좌표로 자르는 곳은 이 배율을 곱한다.
    def sprite_scale(path):
        try:
            return renpy.image_size(path)[0] / float(SPRITE_SIZE[0])
        except Exception:
            return 1.0
    SPRITE_ZOOM = 0.92
    SPRITE_YPOS = 3

    # 입상 크기 맞추기: 그림마다 인물이 캔버스를 채우는 높이가 조금씩 달라(936~989px) 옷을 갈아입으면
    # 눈높이가 바뀌고, 네 명의 키도 모두 같아 보였다. 그림마다 실제 머리끝·발끝(SPRITE_METRICS.json)을 재서
    # 발끝을 같은 선에 두고, 키는 히로인별 비율과 신발(생활복 슬리퍼)로 정한다. 그림 파일은 그대로다.
    import json as _sp_json
    try:
        with renpy.file("images/characters/SPRITE_METRICS.json") as _sp_file:
            SPRITE_METRICS = _sp_json.load(_sp_file)
    except Exception:
        SPRITE_METRICS = {}
    # 리깅 몸 입상의 머리끝·발끝도 같은 방식으로 맞춘다.
    for _rig_key, _rig_rec in RIG_PARTS.items():
        if _rig_rec.get("metrics"):
            SPRITE_METRICS[rig_body_path(*_rig_key.split("_"))] = _rig_rec["metrics"]
    SPRITE_BASE_HEIGHT = 960 * SPRITE_ZOOM * LAYOUT_SCALE          # 기준 키(화면 px): 지금까지 평균 크기
    SPRITE_FEET_Y = SPRITE_YPOS + (27 + 960) * SPRITE_ZOOM * LAYOUT_SCALE
    HEROINE_HEIGHT = {"seoyun": 1.0, "jihyun": 0.985, "ria": 0.97, "yujin": 0.955}
    OUTFIT_SHOE = {}

    def heroine_sprite_fit(path, who, outfit):
        box = SPRITE_METRICS.get(path)
        if not box:
            return SPRITE_ZOOM * LAYOUT_SCALE, 0
        top, bottom = box
        zoom = SPRITE_BASE_HEIGHT * HEROINE_HEIGHT.get(who, 1.0) * OUTFIT_SHOE.get(outfit, 1.0) / float(bottom - top)
        return zoom, int(round(SPRITE_FEET_Y - bottom * zoom - SPRITE_YPOS))

    def heroine_sprite_display(st, at):
        if not heroine_sprite_visible():
            return Null(), None
        who = renpy.store.cream_focus
        path = heroine_sprite_path(who)
        _, outfit, pose, expression = path.split("/")[-1][:-4].split("_")
        if live_rig_ready(who, outfit, pose):
            # 실시간 리그가 있으면 호흡·고개·머리카락·깜빡임·입 모양을 매 프레임 움직인다(live_rig.rpy).
            # 리그 좌표는 몸 입상의 두 배 크기라 맞춤 배율을 절반으로 쓴다.
            # 옷만 바꾼 의상은 빌려 쓰는 포즈의 몸 크기로 맞춘다.
            fit_outfit, fit_pose = live_rig_base(who, outfit, pose)
            fit_path = rig_body_path(who, fit_outfit, fit_pose) if rig_ready(who, fit_outfit, fit_pose) else path
            zoom, dy = heroine_sprite_fit(fit_path, who, outfit)
            return Transform(live_rig_for(who, outfit, pose, expression), zoom=zoom / 2.0, yoffset=dy), None
        if rig_ready(who, outfit, pose):
            # 리깅이 있으면 몸 입상 위에 대사에 맞는 얼굴 파츠를 겹치고, 깜빡임·입 모양을 움직인다.
            body = rig_body_path(who, outfit, pose)
            zoom, dy = heroine_sprite_fit(body, who, outfit)
            return Transform(heroine_rig_composite(who, outfit, pose, expression), zoom=zoom, yoffset=dy), None
        # 리깅이 없는 의상·포즈는 표정별 정지 입상을 그대로 쓴다.
        zoom, dy = heroine_sprite_fit(path, who, outfit)
        return Transform(path, zoom=zoom, yoffset=dy), None

image heroine stage sprite = DynamicDisplayable(heroine_sprite_display)

default after_rig = None
