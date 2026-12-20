# 가상 게이머 플레이테스트 봇. 배포판에는 들어가지 않는다(options.rpy의 *_tests.rpyc 제외 규칙).
#
# 실제 엔진 안에서 게임을 처음부터 끝까지 "플레이"하면서 플레이어가 겪는 일을 전부 기록한다.
#   - 선택지와 폰 답장은 페르소나의 취향대로 고른다.
#   - 미니게임·업무 시간은 페르소나의 실력과 성향대로 하거나 넘긴다.
#   - 대사·이벤트 컷·폰 메시지·배경·입상·음악 변화를 JSONL로 남긴다.
# 재미 평가는 Source/tools/playtest_report.py가 이 기록을 읽어서 한다.
#
# 실행:  renpy.sh Source test playtest_bot   (출력: PLAYTEST_OUT 또는 Source/playtest-output)
init python:
    import json as _pt_json
    import os as _pt_os
    import sys as _pt_sys
    import time as _pt_time
    import types as _pt_types
    import hashlib as _pt_hashlib

    # 새 게임을 시작해도 되돌려지지 않도록 상태는 store 밖의 모듈에 둔다(세이브에도 섞이지 않는다).
    _pt = _pt_sys.modules.get("_office_playtest_state")
    if _pt is None:
        _pt = _pt_types.ModuleType("_office_playtest_state")
        _pt.active = False
        _pt.orig = {}
        _pt_sys.modules["_office_playtest_state"] = _pt

    PT_NAMES = {
        "ria": ("리아", "강리아"),
        "jihyun": ("지현", "백지현", "팀장"),
        "yujin": ("유진", "차유진"),
        "seoyun": ("서윤", "한서윤"),
    }

    # 엔진 쪽 성향(무엇을 고르고 어떻게 하는지). 재미를 느끼는 기준은 분석기 쪽 페르소나에 있다.
    PT_PERSONAS = {
        "minji": dict(route="ria", style="romance", minigames=True, work=True, mistake=0.30, adult=True, seed=101),
        "taeho": dict(route="jihyun", style="bold", minigames=True, work=True, mistake=0.12, adult=True, seed=202),
        "sua": dict(route="yujin", style="careful", minigames=True, work=True, mistake=0.18, adult=True, seed=303),
        "jun": dict(route="seoyun", style="romance", minigames=False, work=False, mistake=0.0, adult=True, seed=404),
    }

    PT_AVOID = ("관계 종료", "관계를 끝", "동료로 지낸다", "동료 결말", "다시 고른다", "이번에 읽지 않음", "본편 결말에서 마치기")
    PT_STYLE_WORDS = {
        "romance": ("보고 싶", "먼저", "솔직", "손", "안아", "키스", "입술", "같이", "함께", "마음", "좋아", "고백", "데려다", "기다", "옆에", "따뜻"),
        "bold": ("대담", "장난", "놀리", "당장", "바로", "먼저", "키스", "만지", "끌어", "도발", "세게", "독차지", "밤새", "잠그"),
        "careful": ("묻", "물어", "확인", "천천히", "배려", "괜찮", "기다", "조용", "정리", "들어", "챙기", "나누"),
    }
    PT_COLD_WORDS = ("거절", "미루", "나중에", "그만", "모른 척", "넘긴다", "혼자 ", "피한", "쿨한 척", "선을 긋")

    def _pt_from_game(depth=2):
        try:
            fn = _pt_sys._getframe(depth).f_code.co_filename.replace("\\", "/")
        except Exception:
            return False
        return fn.endswith(".rpy") and "/renpy/common/" not in fn and not fn.endswith("_tests.rpy")

    def _pt_is_in_test():
        # 게임 대본에는 "시험 중이 아님"으로 보여서, 실제 플레이어와 같은 장면(성인 장면, 이벤트 대사 등)을 보게 한다.
        if _pt.active and _pt_from_game():
            return False
        return _pt.orig["is_in_test"]()

    def _pt_is_skipping():
        # 봇은 빠르게 넘기며 읽지만, 게임 대본에는 "넘기는 중이 아님"으로 보여서 미니게임·업무 시간도 나오게 한다.
        if _pt.active and _pt_from_game():
            return False
        return _pt.orig["is_skipping"]()

    def pt_write(kind, **row):
        if not _pt.active:
            return
        st = renpy.store
        row["t"] = kind
        row["n"] = _pt.seq
        row["chapter"] = getattr(st, "chapter", "")
        row["location"] = getattr(st, "location", "")
        row["route"] = getattr(st, "active_route", None)
        _pt.seq += 1
        _pt.last_event = _pt_time.time()
        _pt.fh.write(_pt_json.dumps(row, ensure_ascii=False, default=str) + "\n")
        _pt.fh.flush()

    def _pt_state_hash():
        st = renpy.store
        try:
            mem = sorted((k, repr(v)) for k, v in st.memory.items())
        except Exception:
            mem = []
        raw = repr((sorted(st.affinity.items()), mem, len(st.completed), st.dating, st.active_route))
        return _pt_hashlib.md5(raw.encode("utf-8")).hexdigest()[:8]

    def _pt_where():
        try:
            fn, line = renpy.get_filename_line()
            return fn.replace("\\", "/").split("/")[-1], line
        except Exception:
            return None, None

    def _pt_scene():
        # 이 게임은 배경·CG·히로인 입상을 대화창 화면이 store 값으로 그린다. 화면이 쓰는 함수를 그대로 불러 본다.
        st = renpy.store
        out = dict(bg=None, cg=None, focus=None, sprite=None, music=None, closeup=None)
        for key, fn in (("bg", "art_bg_path"), ("cg", "art_cg_path"), ("music", "bgm_target"), ("closeup", "current_closeup")):
            try:
                out[key] = getattr(st, fn)()
            except Exception:
                pass
        try:
            out["focus"] = st.cream_focus
            if st.heroine_sprite_visible():
                out["sprite"] = st.heroine_sprite_path(st.cream_focus).split("/")[-1][:-4]
        except Exception:
            pass
        for key in ("bg", "cg"):
            if out[key]:
                out[key] = str(out[key]).replace("\\", "/").split("/")[-1]
        return out

    def _pt_say_args(who, *args, **kwargs):
        _pt.last_who = who
        return args, kwargs

    def _pt_history(h):
        if not _pt.active or h.kind not in ("adv", "nvl"):
            return
        who_obj = getattr(_pt, "last_who", None)
        mono = bool(who_obj is not None and getattr(who_obj, "what_prefix", "") == "『")
        fn, line = _pt_where()
        try:
            text = renpy.substitute(h.what)
        except Exception:
            text = h.what
        pt_write("say", who=h.who, mono=mono, text=text, file=fn, line=line, sh=_pt_state_hash(), **_pt_scene())

    def _pt_label(name, abnormal):
        if _pt.active and not name.startswith("_"):
            pt_write("label", name=name)

    def _pt_interact():
        # "fast" 넘김은 대사를 아예 띄우지 않아 화자·표정 콜백이 돌지 않는다. 한 번씩 띄우는 "slow" 넘김을 쓴다.
        if _pt.active:
            renpy.config.skipping = "slow"
            renpy.store._skipping = True

    # ---------- 고르기 ----------
    def pt_score(caption, extra_avoid=()):
        p = _pt.persona
        c = caption
        s = 0.0
        if any(w in c for w in PT_AVOID + tuple(extra_avoid)):
            s -= 100
        if "후일담 읽기" in c:
            s += 60
        if "친밀한 장면" in c or "(선택 일상)" in c:
            s += 30 if p["adult"] else -30
        mine = PT_NAMES[p["route"]]
        if any(n in c for n in mine):
            s += 12
        for other, names in PT_NAMES.items():
            if other != p["route"] and any(n in c for n in names) and not any(n in c for n in mine):
                s -= 8
        s += 3 * sum(1 for w in PT_STYLE_WORDS[p["style"]] if w in c)
        s -= 3 * sum(1 for w in PT_COLD_WORDS if w in c)
        return s

    def pt_pick(captions, extra_avoid=()):
        sig = tuple(captions)
        seen = _pt.menu_seen.get(sig, 0)
        _pt.menu_seen[sig] = seen + 1
        scored = [(pt_score(c, extra_avoid) + _pt.rnd.random() * 1.5, i) for i, c in enumerate(captions)]
        scored.sort(reverse=True)
        if seen >= 3:
            # 같은 선택지가 계속 돌아오면(되돌아가는 선택) 다른 걸 골라 고리를 끊는다.
            return scored[min(seen - 2, len(scored) - 1)][1]
        return scored[0][1]

    def pt_menu(items):
        caps, vals = [], []
        for label, value in items:
            if value is None:
                continue
            if getattr(value, "sensitive", True) is False:
                continue
            caps.append(renpy.substitute(label))
            vals.append(value)
        if not vals:
            return None
        i = pt_pick(caps)
        fn, line = _pt_where()
        if any("이야기를 마쳤습니다" in c for c in caps):
            st = renpy.store
            pt_write("finish", aff=dict(st.affinity), dating=getattr(st, "dating", None), ending=getattr(st, "ending", None),
                     memory=dict((k, repr(v)[:80]) for k, v in getattr(st, "memory", {}).items()))
        pt_write("menu", options=caps, chosen=i, file=fn, line=line, sh=_pt_state_hash(),
                 aff=dict(renpy.store.affinity), pc=bool(renpy.exports.menu_kwargs.get("pc")))
        v = vals[i]
        return getattr(v, "value", v)

    # ---------- 화면 ----------
    def _pt_log_new_phone():
        st = renpy.store
        for contact, rows in (getattr(st, "phone_threads", {}) or {}).items():
            for row in rows:
                key = (contact, row.get("id"))
                if key in _pt.phone_seen:
                    continue
                _pt.phone_seen.add(key)
                pt_write("phone", contact=contact, sender=row.get("sender"), text=row.get("text"), media=row.get("media"))

    def _pt_cut(event_id, variant, cursor):
        st = renpy.store
        page = st.event_pages(event_id, variant)[cursor]
        lines = []
        if page["kind"] == "main":
            scene = st.event_main_text.get(st.event_main_key(event_id, variant))
            if scene and page["part_index"] <= len(scene["main"]):
                for who, text in scene["main"][page["part_index"] - 1]["lines"]:
                    lines.append([who, st.ri(*text) if isinstance(text, (list, tuple)) else text])
        elif page["story_index"] is not None:
            beat = st.event_story[event_id][variant][page["story_index"]]
            lines.append(["narration", beat.get("narration", "")])
            her = beat["heroine"] if "heroine" in beat else st.ri(*beat["ria"])
            lines.append(["heroine", her])
            lines.append(["dohyun", st.ri(*beat["dohyun"])])
        try:
            art = bool(st.event_intro_asset(event_id, variant, False)) if page["kind"] != "main" else True
        except Exception:
            art = None
        pt_write("cut", event=event_id, variant=variant, page=page["kind"], part=page["part_index"], lines=lines, art=art)
        return "next"

    def _pt_cards():
        st = renpy.store
        g = st.cards_new_game(_pt.rnd.randint(0, 10 ** 6))
        while g["turn"] == "me" and len(g["me"]) < 5 and g["market"]:
            if _pt.rnd.random() < 0.6:
                gains = [st.cards_score(g["me"] + [c]) - st.cards_score(g["me"]) for c in g["market"]]
                i = gains.index(max(gains))
            else:
                i = _pt.rnd.randrange(len(g["market"]))
            st.cards_take(g, i, "me")
            if len(g["rival"]) < 5 and g["market"]:
                st.cards_take(g, st.cards_rival_pick(g), "rival")
            if len(g["me"]) >= 5:
                g["turn"] = "done"
        # 화면 대신 봇이 둔 판을 라벨이 쓰도록 store의 g를 바꿔 둔다.
        st.g = g
        pt_write("mini", game="cards", step="play", me=st.cards_score(g["me"]), rival=st.cards_score(g["rival"]))
        return "done"

    def _pt_work_shift():
        st = renpy.store
        p = _pt.persona
        ws = st.ws
        order = sorted(range(len(ws["tasks"])), key=lambda i: (ws["tasks"][i]["who"] != p["route"], _pt.rnd.random()))
        acts = []
        for i in order:
            if ws["clock"] >= ws["end"] - 10 and p["style"] != "careful":
                break
            st.ws_open(i)
            t = st.ws_task()
            d = t["data"]
            tries = 0
            while t["status"] == "open" and tries < 6:
                tries += 1
                wrong = _pt.rnd.random() < p["mistake"] and tries <= 2
                if t["kind"] == "copy":
                    st.ws_off = set() if wrong else set(j for j, r in enumerate(d["roles"]) if r not in d["need"])
                    st.ws_copy_submit()
                elif t["kind"] == "review":
                    if wrong:
                        st.ws_review_pick("__miss__")
                    for key in d["diffs"]:
                        if key not in d["found"]:
                            st.ws_review_pick(key)
                else:
                    if wrong:
                        st.ws_assign = dict((j, job) for j, job in enumerate(reversed(d["answer"])))
                    else:
                        st.ws_assign = dict((j, job) for j, job in enumerate(d["answer"]))
                    st.ws_sched_submit()
            if t["status"] == "open":
                st.ws_quick()
            acts.append([t["who"], t["kind"], t["status"], t["mistakes"]])
        pt_write("work", step="play", stage=ws["stage"], clock=ws["clock"], end=ws["end"], acts=acts)
        return "leave"

    def pt_call_screen(name, *args, **kwargs):
        if not _pt.active:
            return _pt.orig["call_screen"](name, *args, **kwargs)
        st = renpy.store
        p = _pt.persona
        if name == "office_phone":
            _pt_log_new_phone()
            replies = kwargs.get("replies")
            if replies:
                caps = [r[1] for r in replies]
                i = pt_pick(caps)
                pt_write("phone_reply", options=caps, chosen=i, context=getattr(st, "phone_context", None), sh=_pt_state_hash())
                return replies[i][0]
            return "next"
        if name == "event_cut":
            return _pt_cut(*args[:3])
        if name == "pc_chat_screen":
            return None
        if name == "mg_offer":
            game = args[0] if args else kwargs.get("game")
            play = bool(p["minigames"])
            pt_write("mini", game=game, step="offer", played=play)
            return play
        if name == "mg_cards":
            return _pt_cards()
        if name == "mg_photo":
            cell = (round(_pt.rnd.uniform(0, 2), 2), round(_pt.rnd.uniform(0, 2), 2))
            try:
                score = st.photo_score(kwargs.get("spot", "free"), cell)
            except Exception:
                score = None
            pt_write("mini", game="photo", step="play", spot=kwargs.get("spot"), score=score)
            return cell
        if name in ("mg_result_card", "mg_photo_result"):
            pt_write("mini", game=kwargs.get("game", "photo"), step="result", score=kwargs.get("score"), top=kwargs.get("top"))
            return None
        if name == "mg_sign":
            return ("quit", None, None)
        if name == "mg_trim":
            return ("quit", None)
        if name == "mg_spot":
            return "quit"
        if name == "ws_intro":
            pt_write("work", step="offer", stage=kwargs.get("stage"), played=bool(p["work"]))
            return bool(p["work"])
        if name == "work_shift_screen":
            return _pt_work_shift()
        if name == "ws_summary":
            ws = st.ws
            pt_write("work", step="result", stage=ws["stage"], overtime=ws["overtime"], clock=ws["clock"],
                     done=dict((t["who"], t["status"]) for t in ws["tasks"]))
            return True
        if name in ("age_gate",):
            return True
        if name == "employee_card":
            return None
        pt_write("unknown_screen", name=name)
        return None

    # ---------- 시작과 끝 ----------
    def pt_begin(persona):
        if _pt.active:
            pt_end("restarted")
        out = _pt_os.environ.get("PLAYTEST_OUT") or _pt_os.path.join(config.basedir, "playtest-output")
        if not _pt_os.path.isdir(out):
            _pt_os.makedirs(out)
        _pt.persona = dict(PT_PERSONAS[persona], name=persona)
        _pt.rnd = renpy.random.Random(_pt.persona["seed"])
        _pt.seq = 0
        _pt.menu_seen = {}
        _pt.phone_seen = set()
        _pt.last_who = None
        _pt.started = _pt_time.time()
        _pt.last_event = _pt.started
        _pt.done = False
        _pt.fh = open(_pt_os.path.join(out, persona + ".jsonl"), "w", encoding="utf-8")
        ex = renpy.exports
        if not _pt.orig:
            _pt.orig = dict(call_screen=ex.call_screen, is_in_test=ex.is_in_test, is_skipping=ex.is_skipping,
                            menu=renpy.store.menu, skip_delay=config.skip_delay)
        ex.call_screen = pt_call_screen
        ex.is_in_test = _pt_is_in_test
        ex.is_skipping = _pt_is_skipping
        renpy.store.menu = pt_menu
        config.skip_delay = 0
        _pt.orig_skip_unseen = _preferences.skip_unseen
        _preferences.skip_unseen = True
        for lst, fn in ((config.history_callbacks, _pt_history), (config.label_callbacks, _pt_label),
                        (config.start_interact_callbacks, _pt_interact)):
            if fn not in lst:
                lst.append(fn)
        config.say_arguments_callback = _pt_say_args
        persistent.minigames_on = True
        persistent.work_shift_on = True
        persistent.phone_typing_enabled = False
        _pt.active = True
        pt_write("begin", persona=_pt.persona)

    def pt_end(reason):
        if not _pt.active:
            return
        pt_write("end", reason=reason, seconds=round(_pt_time.time() - _pt.started, 1),
                 aff=dict(renpy.store.affinity), dating=getattr(renpy.store, "dating", None),
                 memory_keys=sorted(getattr(renpy.store, "memory", {}).keys()))
        _pt.fh.close()
        _pt.active = False
        _pt.done = True
        ex = renpy.exports
        ex.call_screen = _pt.orig["call_screen"]
        ex.is_in_test = _pt.orig["is_in_test"]
        ex.is_skipping = _pt.orig["is_skipping"]
        renpy.store.menu = _pt.orig["menu"]
        config.skip_delay = _pt.orig["skip_delay"]
        _preferences.skip_unseen = _pt.orig_skip_unseen
        config.say_arguments_callback = None
        renpy.config.skipping = None

    def pt_done():
        return bool(_pt.done)

    def pt_finished():
        # 본편이 끝나 메인 메뉴로 돌아왔거나, 2분 넘게 아무 일도 없으면(막힘) 끝낸다.
        if not _pt.active:
            return True
        if renpy.get_screen("main_menu") is not None and _pt.seq > 5:
            pt_end("main_menu")
            return True
        if _pt_time.time() - _pt.last_event > 120:
            sc = [s for s in ("say", "choice", "office_phone", "event_cut") if renpy.get_screen(s)]
            pt_write("stuck", screens=sc)
            pt_end("stuck")
            return True
        return False

testsuite playtest_bot:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)

    testcase play:
        parameter persona = ["minji", "taeho", "sua", "jun"]
        run Function(pt_begin, persona)
        run Start("start")
        pause 2.0 until eval pt_finished() timeout 3000.0
        assert eval pt_done()

    teardown:
        exit
