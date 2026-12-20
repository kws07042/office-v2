# 업무 시간(시제품).
# 사내 PC 'GY톡'으로 네 동료의 업무 요청이 들어온다. 퇴근 시각 전까지 무엇을, 누구 것을 먼저 처리할지 고른다.
#   카피 줄이기(서윤) · 시안 검수(유진: 포스터, 리아: 현장 안내판) · 일정 맞추기(지현)
# 문제는 매번 새로 만든다(정답을 외울 수 없다). 처리할 때마다 게임 속 시계가 흐르고, 실수하면 시간이 더 든다.
# 잘 처리한 사람은 호감도가 오르고, 여섯 시를 넘기면 야근이 된다.
# 기존 업무 장면(work_minis.rpy)의 라벨·진행 기록·기억 값은 그대로 두고, 그 앞에 끼워 넣는다.
# 설정에서 끌 수 있고, 시작할 때 '빠르게 넘기기'를 고르면 결과 없이 이야기로 넘어간다.
# 자동 회귀 시험 중에는 work_shift_in_test가 켜진 경우에만 나온다.

default persistent.work_shift_on = True
default work_shift_in_test = False
default ws = None
default ws_off = set()
default ws_assign = {}

init -1 python:
    WS_START = {1: 16 * 60 + 30, 2: 16 * 60 + 20}
    WS_END = 18 * 60
    WS_QUICK = 15
    WS_ORDER = ("seoyun", "yujin", "jihyun", "ria")
    WS_KIND = {"seoyun": "copy", "yujin": "review", "jihyun": "schedule", "ria": "review"}
    WS_TITLE = {"copy": "카피 줄이기", "review": "시안 검수", "schedule": "일정 맞추기"}
    WS_TITLE_RIA = "현장 안내판 검수"

    def work_shift_should_run():
        if not persistent.work_shift_on or renpy.is_skipping():
            return False
        return (not renpy.is_in_test()) or bool(renpy.store.work_shift_in_test)

    def ws_clock_text(m):
        h, mm = divmod(int(m), 60)
        ap = "오전" if h < 12 else "오후"
        h12 = h - 12 if h > 12 else h
        return "%s %d:%02d" % (ap, h12, mm)

    # ---------- 카피 줄이기 ----------
    WS_ROLE_NAME = {"when": "날짜", "time": "시간", "where": "장소", "what": "무엇", "verb": "끝맺음", "who": "대상", "price": "혜택"}
    WS_COPY = [
        [("이번 주말", "when"), ("오전 10시부터", "time"), ("시청 앞 광장에서", "where"), ("누구나 부담 없이", "filler"),
         ("즐길 수 있는", "filler"), ("향기 체험 팝업이", "what"), ("드디어", "filler"), ("열립니다", "verb")],
        [("퇴근길", "when"), ("성수역 2번 출구 앞", "where"), ("오늘 하루도", "filler"), ("수고한 당신을 위한", "filler"),
         ("무료 시향 부스", "what"), ("단 사흘만", "time"), ("운영합니다", "verb")],
        [("12월 한 달간", "when"), ("3층 라운지에서", "where"), ("따뜻한 분위기 속", "filler"), ("직원 전용", "who"),
         ("연말 사진전이", "what"), ("조용히", "filler"), ("열려요", "verb")],
        [("금요일 저녁 7시", "time"), ("루프탑 정원에서", "where"), ("바쁜 한 주 끝에", "filler"), ("가볍게 한잔하는", "filler"),
         ("팀 회식이", "what"), ("진행됩니다", "verb")],
        [("이번 달 말까지", "when"), ("온라인 예약 고객께", "who"), ("모든 음료", "what"), ("정말 놀랍게도", "filler"),
         ("20% 할인", "price"), ("해 드려요", "verb")],
        [("내일 오전 11시", "time"), ("본사 대회의실에서", "where"), ("모두가 기다려 온", "filler"), ("신제품 발표회가", "what"),
         ("드디어", "filler"), ("시작됩니다", "verb")],
        [("주말 이틀 동안", "when"), ("반려견과 함께라면", "who"), ("입장료 없이", "price"), ("한강 공원에서", "where"),
         ("마음껏 뛰노는", "filler"), ("가을 산책 축제가", "what"), ("열립니다", "verb")],
    ]

    def ws_new_copy(rnd, stage):
        tpl = list(rnd.choice(WS_COPY))
        roles = [r for _, r in tpl]
        optional = [r for r in roles if r not in ("filler", "what", "verb")]
        k = rnd.randint(1, max(1, len(optional) - (0 if stage > 1 else 1)))
        need = ["what", "verb"] + rnd.sample(optional, min(k, len(optional)))
        need_len = sum(len(t.replace(" ", "")) for t, r in tpl if r in need)
        slack = 0 if stage > 1 else rnd.randint(0, 3)
        names = [WS_ROLE_NAME[r] for r in roles if r in need]
        return dict(chips=[t for t, _ in tpl], roles=roles, need=need, limit=need_len + slack,
                    brief="꼭 남길 것: " + "·".join(names) + " · %d자 이내(띄어쓰기 제외)" % (need_len + slack))

    def ws_copy_text(data, off):
        return " ".join(c for i, c in enumerate(data["chips"]) if i not in off)

    def ws_copy_len(data, off):
        return len(ws_copy_text(data, off).replace(" ", ""))

    # ---------- 시안 검수 ----------
    # 요소: (이름, (x, y, w, h), 종류, 글자 후보, 색 후보, 글자 크기). 종류 badge·block은 색이 바탕색이다.
    WS_POSTER = [
        ("head", (30, 36, 360, 84), "text", ["퇴근길 향기", "저녁의 향기", "오늘의 향기"], ["#B3123F", "#2F6E8F", "#3B7A3F"], 46),
        ("sub", (30, 126, 360, 40), "text", ["하루 끝에 한 모금", "오늘 끝에 한 모금", "퇴근 후 한 모금"], ["#3B0B22", "#8A5A6B"], 24),
        ("img", (30, 186, 240, 220), "block", ["향수병"], ["#F2C14E", "#9AD0EC", "#F4A6B8"], 24),
        ("badge", (290, 186, 100, 46), "badge", ["NEW", "EVENT", "SALE"], ["#E5484D", "#3B7A3F", "#3E6FD8"], 20),
        ("arrow", (290, 248, 100, 84), "arrow", ["→", "←", "↑"], ["#3B0B22"], 54),
        ("date", (290, 346, 100, 60), "text", ["11.24 토", "11.25 토", "11.24 일"], ["#3B0B22"], 22),
        ("time", (30, 424, 360, 40), "text", ["오후 6시부터", "오후 7시부터", "오후 6시까지"], ["#3B0B22", "#B3123F"], 24),
        ("logo", (30, 478, 360, 40), "text", ["ONBIT", "ONBIT STUDIO", "ONBIT LAB"], ["#6E4553", "#2F6E8F"], 22),
    ]
    WS_SIGN = [
        ("head", (30, 32, 360, 76), "text", ["체험 부스 입구", "시향 부스 입구", "체험 부스 출구"], ["#1C1D22", "#B3123F"], 38),
        ("arrow", (30, 126, 160, 150), "arrow", ["→", "←", "↑"], ["#E5484D", "#3E6FD8"], 96),
        ("floor", (210, 136, 180, 46), "text", ["1층 광장", "2층 광장", "1층 로비"], ["#1C1D22"], 26),
        ("badge", (210, 200, 180, 56), "badge", ["무료 체험", "선착순", "사전 예약"], ["#3B7A3F", "#E5484D", "#F0A020"], 24),
        ("line", (30, 298, 360, 48), "text", ["대기 줄은 오른쪽", "대기 줄은 왼쪽", "대기 줄은 계단 쪽"], ["#1C1D22", "#3E6FD8"], 28),
        ("hours", (30, 358, 360, 48), "text", ["11:00 – 19:00", "11:00 – 18:00", "10:00 – 19:00"], ["#1C1D22"], 28),
        ("qr", (30, 426, 96, 96), "block", ["QR"], ["#1C1D22", "#3E6FD8", "#8A5A6B"], 26),
        ("logo", (146, 452, 244, 44), "text", ["GY브랜딩", "GY 브랜딩", "GY브랜딩 현장"], ["#6E4553", "#1C1D22"], 24),
    ]

    def ws_new_review(rnd, stage, theme):
        spec = WS_SIGN if theme == "sign" else WS_POSTER
        base = {}
        for key, box, kind, texts, colors, size in spec:
            base[key] = (rnd.randrange(len(texts)), rnd.randrange(len(colors)))
        edit = dict(base)
        n = 4 if stage > 1 else 3
        keys = rnd.sample([e[0] for e in spec], n)
        for key in keys:
            _, _, kind, texts, colors, _ = [e for e in spec if e[0] == key][0]
            ti, ci = base[key]
            choices = []
            if len(texts) > 1:
                choices.append("t")
            if len(colors) > 1:
                choices.append("c")
            if rnd.choice(choices) == "t":
                ti = rnd.choice([i for i in range(len(texts)) if i != ti])
            else:
                ci = rnd.choice([i for i in range(len(colors)) if i != ci])
            edit[key] = (ti, ci)
        return dict(theme=theme, base=base, edit=edit, diffs=sorted(keys), found=[])

    def ws_review_spec(data):
        return WS_SIGN if data["theme"] == "sign" else WS_POSTER

    # ---------- 일정 맞추기 ----------
    WS_JOBS = ["자재 반입", "부스 설치", "조명 점검", "리허설", "인쇄물 검수", "SNS 공지", "시향지 포장", "거래처 통화"]
    WS_SLOTS = {1: ["10:00", "13:00", "15:30"], 2: ["10:00", "11:30", "14:00", "16:00"]}

    def ws_sched_ok(clue, order):
        kind = clue[0]
        if kind == "before":
            return order.index(clue[1]) < order.index(clue[2])
        if kind == "not":
            return order[clue[2]] != clue[1]
        return order[clue[2]] == clue[1]

    def ws_sched_count(clues, jobs):
        import itertools
        return sum(1 for p in itertools.permutations(jobs) if all(ws_sched_ok(c, list(p)) for c in clues))

    def ws_new_schedule(rnd, stage):
        slots = WS_SLOTS[stage]
        jobs = rnd.sample(WS_JOBS, len(slots))
        order = list(jobs)
        rnd.shuffle(order)
        cands = []
        for a in order:
            for b in order:
                if order.index(a) < order.index(b):
                    cands.append(("before", a, b))
            for si in range(len(slots)):
                if order[si] != a:
                    cands.append(("not", a, si))
        rnd.shuffle(cands)
        cands += [("at", order[si], si) for si in range(len(slots))]
        clues = []
        for c in cands:
            if ws_sched_count(clues, jobs) == 1:
                break
            if ws_sched_count(clues + [c], jobs) < ws_sched_count(clues, jobs):
                clues.append(c)
        for c in list(clues):
            rest = [x for x in clues if x != c]
            if ws_sched_count(rest, jobs) == 1:
                clues = rest
        return dict(slots=slots, jobs=sorted(jobs), answer=order, clues=clues)

    def ws_clue_text(data, c):
        if c[0] == "before":
            return "%s 먼저, %s 나중" % (c[1], c[2])
        if c[0] == "not":
            return "%s: %s 불가" % (c[1], data["slots"][c[2]])
        return "%s: %s 고정" % (c[1], data["slots"][c[2]])

    # ---------- 업무 시간 전체 ----------
    WS_REQUEST = {
        "seoyun": "도현 씨~ 이 카피 한 줄로 줄여 줘. 클라이언트가 또 '짧게'래.",
        "yujin": "수정 시안 올렸어요…! 원래 시안이랑 달라진 데가 맞는지 봐 주실 수 있어요?",
        "jihyun": "내일 현장 일정표 빈칸 채워서 보내. 조건은 아래에 적어 뒀어.",
    }

    def ws_request_line(who):
        if who == "ria":
            return ri("현장 안내판 수정본이야! 원래 거랑 바뀐 데 맞는지 봐 줘~", "현장 안내판 수정본이에요! 원래 거랑 바뀐 데 맞는지 봐 주세요~")
        return WS_REQUEST[who]

    WS_BASE = {"copy": 20, "review": 20, "schedule": 25}
    WS_PENALTY = {"copy": 10, "review": 5, "schedule": 10}

    def ws_new(stage, seed=None, free=False):
        rnd = renpy.random.Random(seed)
        tasks = []
        for who in WS_ORDER:
            kind = WS_KIND[who]
            if kind == "copy":
                data = ws_new_copy(rnd, stage)
            elif kind == "review":
                data = ws_new_review(rnd, stage, "sign" if who == "ria" else "poster")
            else:
                data = ws_new_schedule(rnd, stage)
            base = WS_BASE[kind] + (5 if stage > 1 and kind != "copy" else 0)
            tasks.append(dict(who=who, kind=kind, data=data, status="open", mistakes=0, base=base))
        return dict(stage=stage, clock=WS_START[stage], end=WS_END, tasks=tasks, sel=None, free=free,
                    msg=None, overtime=False)

    def ws_task(i=None):
        st = renpy.store.ws
        i = st["sel"] if i is None else i
        return st["tasks"][i] if i is not None else None

    def ws_say(who, text, mood="neutral"):
        renpy.store.ws["msg"] = (who, text, mood)

    def ws_open(i):
        renpy.store.ws["sel"] = i
        renpy.store.ws_off = set()
        renpy.store.ws_assign = {}
        t = ws_task(i)
        ws_say(t["who"], ws_request_line(t["who"]))
        silk_sfx("click")

    def ws_spend(minutes):
        renpy.store.ws["clock"] = renpy.store.ws["clock"] + minutes

    def ws_mistake(text):
        t = ws_task()
        t["mistakes"] += 1
        ws_spend(WS_PENALTY[t["kind"]])
        ws_say(t["who"], text, "pout")

    def ws_finish(text):
        t = ws_task()
        t["status"] = "good" if t["mistakes"] == 0 else "ok"
        ws_spend(t["base"])
        ws_say(t["who"], text, "smile")
        silk_sfx("pick")

    def ws_quick():
        t = ws_task()
        t["status"] = "quick"
        ws_spend(WS_QUICK)
        ws_say(t["who"], {"seoyun": "음… 글자 수만 맞췄네. 일단 받을게.", "yujin": "아, 대충 보신 거죠…? 괜찮아요, 제가 다시 볼게요.",
                          "jihyun": "칸은 찼네. 맞는지는 내가 다시 볼게.", "ria": ri("훑어만 봤지? 다 티 나~", "훑어만 보셨죠? 다 티 나요~")}[t["who"]], "neutral")

    def ws_copy_toggle(i):
        off = set(renpy.store.ws_off)
        if i in off:
            off.discard(i)
        else:
            off.add(i)
        renpy.store.ws_off = off

    def ws_copy_submit():
        t = ws_task()
        d = t["data"]
        lost = [WS_ROLE_NAME[d["roles"][i]] for i in renpy.store.ws_off if d["roles"][i] in d["need"]]
        if lost:
            ws_mistake(("'%s' 정보는 꼭 남겨야지. 그거 빼면 손님이 못 와." % lost[0]) if lost[0] != "끝맺음" else "끝맺음이 없잖아. 문장이 안 끝났어~")
        elif ws_copy_len(d, renpy.store.ws_off) > d["limit"]:
            ws_mistake("아직 %d자야. %d자 안으로 줄여 줘." % (ws_copy_len(d, renpy.store.ws_off), d["limit"]))
        else:
            ws_finish("오, 깔끔하다. 이대로 클라이언트한테 보낼게~" if t["mistakes"] == 0 else "좋아, 이 정도면 통과!")

    def ws_review_pick(key):
        t = ws_task()
        d = t["data"]
        if key in d["found"]:
            ws_say(t["who"], "거긴 아까 찾으셨어요!" if t["who"] == "yujin" else ri("거긴 아까 찾았잖아~", "거긴 아까 찾으셨어요~"))
            return
        if key in d["diffs"]:
            d["found"] = d["found"] + [key]
            silk_sfx("pick")
            if len(d["found"]) == len(d["diffs"]):
                ws_finish("다 찾으셨어요! 바로 고쳐서 올릴게요." if t["who"] == "yujin" else ri("완벽해! 이대로 인쇄 넘긴다~", "완벽해요! 이대로 인쇄 넘길게요~"))
            else:
                ws_say(t["who"], "맞아요, 거기예요! %d군데 남았어요." % (len(d["diffs"]) - len(d["found"])) if t["who"] == "yujin"
                       else ri("맞아, 거기! %d군데 남았어." % (len(d["diffs"]) - len(d["found"])), "맞아요, 거기! %d군데 남았어요." % (len(d["diffs"]) - len(d["found"]))), "smile")
        else:
            ws_mistake("음… 거긴 그대로예요. 다시 비교해 보세요." if t["who"] == "yujin" else ri("거긴 안 바뀌었어. 다시 봐 봐!", "거긴 안 바뀌었어요. 다시 봐 주세요!"))

    def ws_sched_pick(si, job):
        a = dict(renpy.store.ws_assign)
        for k in [k for k, v in a.items() if v == job]:
            del a[k]
        a[si] = job
        renpy.store.ws_assign = a

    def ws_sched_submit():
        t = ws_task()
        d = t["data"]
        a = renpy.store.ws_assign
        if len(a) < len(d["slots"]):
            ws_say("jihyun", "빈칸 남았어. 전부 채우고 보내.", "serious")
            return
        order = [a[i] for i in range(len(d["slots"]))]
        bad = [c for c in d["clues"] if not ws_sched_ok(c, order)]
        if bad:
            ws_mistake("'%s' 조건 다시 봐." % ws_clue_text(d, bad[0]))
        else:
            ws_finish("확인했어. 이대로 내일 돌린다." if t["mistakes"] == 0 else "이제 맞네. 다음엔 조건부터 읽어.")

    def ws_all_handled():
        return all(t["status"] != "open" for t in renpy.store.ws["tasks"])

    def ws_status_text(t):
        return {"open": "대기", "good": "깔끔하게 처리", "ok": "처리", "quick": "대충 처리", "left": "못 함"}[t["status"]]

    def ws_status_color(t):
        return {"open": "#80838D", "good": "#2F8A4A", "ok": "#3E6FD8", "quick": "#C77700", "left": "#E5484D"}[t["status"]]

    def ws_settle():
        st = renpy.store.ws
        for t in st["tasks"]:
            if t["status"] == "open":
                t["status"] = "left"
        st["overtime"] = st["clock"] > st["end"]
        if st["free"]:
            return
        for t in st["tasks"]:
            if t["status"] in ("good", "ok"):
                award_once("work_shift%d_%s" % (st["stage"], t["who"]), t["who"], 2 if t["status"] == "good" else 1)
        remember("work_shift_%d" % st["stage"], {"overtime": st["overtime"], "end": st["clock"],
                                                 "done": dict((t["who"], t["status"]) for t in st["tasks"])})

# ---------------- 화면 ----------------

style ws_text is default:
    font "fonts/Pretendard-Regular.otf"
    color "#222226"
    outlines []
    size 24
    language "korean-with-spaces"
style ws_small is ws_text:
    size 19
    color "#80838D"
style ws_blue_button is button:
    padding (26, 13)
    background pc_glass("#3E6FD8", 1.0, 8)
    hover_background pc_glass("#2F59B5", 1.0, 8)
    insensitive_background pc_glass("#B9C6E6", 1.0, 8)
style ws_blue_button_text is ws_text:
    color "#FFFFFF"
    size 23
style ws_line_button is button:
    padding (24, 12)
    background pc_glass("#FFFFFF", 1.0, 8)
    hover_background pc_glass("#ECEEF3", 1.0, 8)
style ws_line_button_text is ws_text:
    size 21
    color "#4A4F5C"

screen ws_window(title):
    # GY톡 창 틀(pc_messenger.rpy와 같은 그림). 안쪽 1500 x 800.
    frame:
        xalign 0.5 ypos 104 xysize (1592, 922) padding (46, 20, 46, 44)
        background gx_pc_window
        frame:
            xysize (1500, 57) padding (118, 0, 24, 0) background None
            text title style "pc_text" size 21 color "#F2F3F6" yalign 0.5
        add Solid("#E2E2E6") ypos 57 xysize (1500, 2)
        fixed:
            ypos 59 xysize (1500, 800)
            transclude

screen ws_bubble(msg):
    if msg:
        $ who, body, mood = msg
        hbox:
            spacing 14
            add pc_avatar(who, 56) yalign 0.0
            frame:
                padding (20, 13) background pc_glass("#FFFFFF", 1.0, 12) xmaximum 860
                text body style "ws_text" size 22

screen ws_poster(data, which, px, py, clickable=False):
    $ spec = ws_review_spec(data)
    $ state = data[which]
    fixed:
        xpos px ypos py xysize (420, 540)
        add pc_glass("#FFFDF8" if data["theme"] == "poster" else "#F4F5F7", 1.0, 10)
        if clickable:
            button:
                id "ws_spot_miss"
                xysize (420, 540) background None
                action Function(ws_review_pick, "__miss__")
        for key, box, kind, texts, colors, size in spec:
            $ bx, by, bw, bh = box
            $ ti, ci = state[key]
            $ col = colors[ci]
            $ found = clickable and key in data["found"]
            fixed:
                xpos bx ypos by xysize (bw, bh)
                if kind in ("badge", "block"):
                    add pc_glass(col, 1.0, 8)
                if kind == "arrow":
                    add mg_arrow(texts[ti], size, col) align (0.5, 0.5)
                else:
                    text texts[ti] style "ws_text" size size bold (kind != "text" or size >= 38) color ("#FFFFFF" if kind in ("badge", "block") else col) align (0.5, 0.5) text_align 0.5
                if clickable:
                    button:
                        id "ws_spot_" + key
                        xysize (bw, bh)
                        background (pc_glass("#F2C14E", 0.45, 8) if found else None)
                        hover_background pc_glass("#3E6FD8", 0.16, 8)
                        action Function(ws_review_pick, key)

screen ws_task_copy(t):
    $ d = t["data"]
    $ n = ws_copy_len(d, ws_off)
    vbox:
        spacing 22
        text d["brief"] style "ws_text" size 24 color "#2B2B33"
        text "조각을 누르면 빠지고, 다시 누르면 돌아옵니다." style "ws_small"
        hbox:
            box_wrap True spacing 12 xsize 1000
            for i, c in enumerate(d["chips"]):
                $ gone = i in ws_off
                button:
                    id "ws_chip_%d" % i
                    padding (20, 13)
                    background pc_glass("#EEEFF3" if gone else "#FFFFFF", 1.0, 10)
                    hover_background pc_glass("#E3E9F7", 1.0, 10)
                    action Function(ws_copy_toggle, i)
                    text c style "ws_text" size 24 color ("#B5B8C2" if gone else "#222226") strikethrough gone
        frame:
            xsize 1000 padding (28, 22) background pc_glass("#FFFFFF", 1.0, 12)
            vbox:
                spacing 12
                text (ws_copy_text(d, ws_off) or "…") style "ws_text" size 30
                hbox:
                    spacing 16
                    frame:
                        xsize 520 ysize 12 padding (0, 0) background Solid("#E7E8ED")
                        add Solid("#E5484D" if n > d["limit"] else "#2F8A4A") xsize max(1, int(520 * min(1.0, float(n) / max(1, d["limit"] * 2))))
                    text "%d / %d자" % (n, d["limit"]) style "ws_small" size 21 color ("#E5484D" if n > d["limit"] else "#2F8A4A") yalign 0.5
        hbox:
            spacing 14
            textbutton "이대로 보내기 · %d분" % t["base"] id "ws_copy_submit" style "ws_blue_button" action Function(ws_copy_submit)
            textbutton "빠르게 처리 · %d분" % WS_QUICK id "ws_quick" style "ws_line_button" action Function(ws_quick)
        text "보낼 때 조건이 안 맞으면 %d분이 더 듭니다." % WS_PENALTY["copy"] style "ws_small"

screen ws_task_review(t):
    $ d = t["data"]
    hbox:
        spacing 18
        vbox:
            spacing 8
            text "원래 시안" style "ws_small" size 21
            use ws_poster(d, "base", 0, 0)
        vbox:
            spacing 8
            text "수정 시안 · 달라진 곳을 누르세요" style "ws_small" size 21
            use ws_poster(d, "edit", 0, 0, True)
        vbox:
            spacing 16 xsize 150
            text "찾은 곳" style "ws_small" size 21
            text "%d / %d" % (len(d["found"]), len(d["diffs"])) style "ws_text" size 44 bold True
            text "헛짚으면 %d분씩 더 듭니다." % WS_PENALTY["review"] style "ws_small"
            null height 20
            textbutton "빠르게 처리\n%d분" % WS_QUICK id "ws_quick" style "ws_line_button" action Function(ws_quick)

screen ws_task_schedule(t):
    $ d = t["data"]
    hbox:
        spacing 36
        frame:
            xsize 330 padding (24, 20) background pc_glass("#FFFFFF", 1.0, 12)
            vbox:
                spacing 14
                text "조건" style "ws_text" size 24 bold True
                for c in d["clues"]:
                    text "· " + ws_clue_text(d, c) style "ws_text" size 22
        vbox:
            spacing 14
            for si, slot in enumerate(d["slots"]):
                hbox:
                    spacing 10
                    frame:
                        xsize 104 ysize 58 padding (0, 0) background pc_glass("#1C1D22", 1.0, 8)
                        text slot style "ws_text" size 23 color "#FFFFFF" align (0.5, 0.5)
                    for job in d["jobs"]:
                        $ on = ws_assign.get(si) == job
                        button:
                            id "ws_slot_%d_%d" % (si, d["jobs"].index(job))
                            xsize 128 ysize 58 padding (0, 0)
                            background pc_glass("#3E6FD8" if on else "#FFFFFF", 1.0, 8)
                            hover_background pc_glass("#2F59B5" if on else "#E3E9F7", 1.0, 8)
                            action Function(ws_sched_pick, si, job)
                            text job style "ws_text" size 19 color ("#FFFFFF" if on else "#222226") align (0.5, 0.5)
            null height 10
            hbox:
                spacing 14
                textbutton "일정표 보내기 · %d분" % t["base"] id "ws_sched_submit" style "ws_blue_button" sensitive (len(ws_assign) == len(d["slots"])) action Function(ws_sched_submit)
                textbutton "빠르게 처리 · %d분" % WS_QUICK id "ws_quick" style "ws_line_button" action Function(ws_quick)
            text "조건이 틀리면 %d분이 더 듭니다." % WS_PENALTY["schedule"] style "ws_small"

screen work_shift_screen():
    modal True
    $ st = ws
    $ left = st["end"] - st["clock"]
    $ t = ws_task()
    add Solid("#0E0A16A0")
    use ws_window("GY톡 · 업무 요청"):
        # 왼쪽: 시계와 요청 목록
        frame:
          xysize (440, 800) padding (24, 22) background Solid("#FAFAFB")
          fixed:
            vbox:
                spacing 6
                text ws_clock_text(st["clock"]) style "ws_text" size 54 bold True color ("#E5484D" if left < 0 else "#1C1D22")
                text ("칼퇴 오후 6:00 · 남은 시간 %d분" % left if left >= 0 else "야근 중 · %d분 넘김" % (-left)) style "ws_small" size 21 color ("#E5484D" if left < 15 else "#80838D")
                frame:
                    xsize 392 ysize 10 padding (0, 0) background Solid("#E7E8ED")
                    add Solid("#E5484D" if left < 15 else "#3E6FD8") xsize max(1, int(392 * max(0.0, min(1.0, float(left) / (st["end"] - WS_START[st["stage"]])))))
                null height 18
                text "받은 요청 · %d" % len(st["tasks"]) style "ws_small"
                for i, task in enumerate(st["tasks"]):
                    button:
                        id "ws_task_%s" % task["who"]
                        xsize 392 padding (14, 12)
                        background (Solid("#E3E9F7") if st["sel"] == i else None)
                        hover_background Solid("#ECEEF3")
                        sensitive task["status"] == "open"
                        action Function(ws_open, i)
                        hbox:
                            spacing 14
                            add pc_avatar(task["who"], 52) yalign 0.5
                            vbox:
                                spacing 2 yalign 0.5
                                text pu_person_name(task["who"]) + "  " + (WS_TITLE_RIA if task["who"] == "ria" else WS_TITLE[task["kind"]]) style "ws_text" size 22
                                text ("%s · 약 %d분" % (ws_status_text(task), task["base"]) if task["status"] == "open" else ws_status_text(task)) style "ws_small" size 19 color ws_status_color(task)
            textbutton ("모두 처리했어요 · 퇴근하기" if ws_all_handled() else "여기까지 하고 퇴근하기"):
                id "ws_leave" style ("ws_blue_button" if ws_all_handled() else "ws_line_button")
                xalign 0.5 yalign 1.0 xsize 392 text_xalign 0.5
                action Return("leave")
        add Solid("#ECECF0") xpos 440 xysize (2, 800)
        # 오른쪽: 작업 공간
        frame:
            xpos 442 xysize (1058, 800) padding (30, 22) background Solid("#F2F3F6")
            vbox:
                spacing 20
                use ws_bubble(st["msg"])
                if t is not None and t["status"] == "open":
                    if t["kind"] == "copy":
                        use ws_task_copy(t)
                    elif t["kind"] == "review":
                        use ws_task_review(t)
                    else:
                        use ws_task_schedule(t)
                elif t is None:
                    text "왼쪽에서 요청을 골라 처리하세요. 다 하지 못해도 괜찮지만, 누구 일을 먼저 할지는 정해야 합니다." style "ws_text" size 24 color "#4A4F5C"
                    text "· 처리하면 적힌 시간만큼 시계가 갑니다. 실수하면 더 걸립니다.\n· 실수 없이 처리하면 그 사람과 더 가까워집니다.\n· 오후 6시를 넘기면 야근입니다." style "ws_text" size 22 color "#4A4F5C" line_spacing 8
                else:
                    text ("다음 요청을 고르세요." if not ws_all_handled() else "모든 요청을 처리했습니다. 왼쪽 아래에서 퇴근하세요.") style "ws_text" size 24 color "#4A4F5C"

screen ws_intro(stage):
    modal True
    add Solid("#0E0A16A0")
    frame:
        xalign 0.5 yalign 0.45 xsize 980 padding (54, 46) background pc_glass("#FFFFFF", 1.0, 18)
        vbox:
            spacing 22
            text ("업무 시간" if stage == 1 else "업무 시간 · 마감 주간") style "ws_text" size 44 bold True
            text "GY톡으로 동료들의 요청이 들어옵니다. 오후 6시 칼퇴까지 남은 시간은 %d분. 전부 하기는 빠듯하니, 누구 일을 먼저 할지 고르세요." % (WS_END - WS_START[stage]) style "ws_text" size 24 color "#4A4F5C"
            text "실수 없이 처리하면 그 사람과 더 가까워지고, 6시를 넘기면 야근이 됩니다." style "ws_text" size 22 color "#80838D"
            hbox:
                spacing 16
                textbutton "업무 시작" id "ws_start" style "ws_blue_button" action Return(True)
                textbutton "빠르게 넘기기 (결과 없이 진행)" id "ws_skip" style "ws_line_button" action Return(False)
            text "타이틀 화면의 '미니게임' 메뉴에서 업무 시간을 끄거나 연습할 수 있습니다." style "ws_small"

screen ws_summary():
    modal True
    $ st = ws
    add Solid("#0E0A16A0")
    frame:
        xalign 0.5 yalign 0.45 xsize 900 padding (50, 42) background pc_glass("#FFFFFF", 1.0, 18)
        vbox:
            spacing 18
            text ("야근 · " if st["overtime"] else "칼퇴 · ") + ws_clock_text(st["clock"]) + " 퇴근" style "ws_text" size 40 bold True color ("#E5484D" if st["overtime"] else "#2F8A4A")
            for task in st["tasks"]:
                hbox:
                    spacing 16
                    add pc_avatar(task["who"], 48) yalign 0.5
                    text pu_person_name(task["who"]) style "ws_text" size 24 yalign 0.5 min_width 110
                    text (WS_TITLE_RIA if task["who"] == "ria" else WS_TITLE[task["kind"]]) style "ws_small" size 21 yalign 0.5 min_width 200
                    text ws_status_text(task) style "ws_text" size 24 color ws_status_color(task) yalign 0.5
            textbutton "확인" id "ws_summary_ok" style "ws_blue_button" action Return(True)

# ---------------- 흐름 ----------------

label work_shift(stage, seed=None):
    if not work_shift_should_run():
        return
    $ _ws_prev_loc = location
    $ location = ("그다음 주 월요일 오후 · 내 자리" if stage == 1 else "마감 주간 오후 · 내 자리")
    if stage == 1:
        "오후 네 시 반이 넘자 GY톡 알림이 연달아 울렸다."
    else:
        "마감 주간. 자리에 앉자마자 GY톡 알림이 줄줄이 쌓였다."
    window hide
    if not renpy.call_screen("ws_intro", stage=stage):
        $ location = _ws_prev_loc
        return
    $ ws = ws_new(stage, seed)
    $ silk_sfx("gy_receive")
    call screen work_shift_screen
    $ ws_settle()
    $ silk_sfx("keyboard_short")
    call screen ws_summary
    call work_shift_reaction
    $ location = _ws_prev_loc
    return

init python:
    # 2차 업무 시간 반응. 1차와 같은 줄이 다시 나오지 않도록 따로 둔다.
    # 리아 줄은 (반말, 존댓말) 쌍이다.
    WS_REACT2_OVERTIME = {
        "ria": ("또 둘이 남았네? 이쯤 되면 야근도 약속 같다~ 엘리베이터까지 같이 가.",
                "또 둘이 남았네요? 이쯤 되면 야근도 약속 같아요~ 엘리베이터까지 같이 가요."),
        "jihyun": "두 번째야. 습관 되면 안 돼. …오늘은 내가 택시 잡아 줄게.",
        "yujin": "또 남으셨네요… 이번엔 제가 따뜻한 차 타 올게요. 잠깐만요.",
        "seoyun": "야근 동지 2회차~ 이번엔 네가 커피 사. 그게 공평하지?",
    }
    WS_REACT2 = {
        ("ria", "good"): ("이번 동선 검수도 깔끔했어! 이제 현장 나갈 때 너 없으면 불안할 것 같아.",
                          "이번 동선 검수도 깔끔했어요! 이제 현장 나갈 때 도현 씨 없으면 불안할 것 같아요."),
        ("ria", "ok"): ("두 번째라 그런가, 지난번보다 빨랐어. 다음엔 한 번에 맞히기다?",
                        "두 번째라 그런지 지난번보다 빨랐어요. 다음엔 한 번에 맞히기예요?"),
        ("ria", "quick"): ("또 대충 넘겼지? 이번엔 진짜 서운하다. 내일 점심 네가 사.",
                           "또 대충 넘기셨죠? 이번엔 진짜 서운해요. 내일 점심 사 주세요."),
        ("ria", "left"): ("이번에도 읽음만 떴어. …바빴던 거 알지만, 나 기다렸단 말이야.",
                          "이번에도 읽음만 떴어요. …바쁘셨던 거 알지만, 저 기다렸단 말이에요."),
        ("jihyun", "good"): "조건 네 개짜리를 한 번에 맞췄네. …솔직히 내가 짠 것보다 낫다.",
        ("jihyun", "ok"): "지난번보다 덜 고쳤어. 늘고 있는 건 알아. 말은 안 할 거지만.",
        ("jihyun", "quick"): "이번에도 조건이 안 맞아. 두 번째부터는 실수가 아니라 습관이야.",
        ("jihyun", "left"): "이번 일정표도 내가 채웠어. 다음엔 못 한다고 먼저 말해. 그게 낫다.",
        ("yujin", "good"): "이번 건 틀린 곳이 더 많았는데… 하나도 안 놓치셨어요. 저 좀 감동했어요.",
        ("yujin", "ok"): "꼼꼼하게 봐 주셔서 고마워요. 헤매시는 거 보고 저만 어려운 게 아니구나 했어요.",
        ("yujin", "quick"): "아, 그… 이번에도 한 군데가 그대로 나갈 뻔했어요. 제가 다시 볼게요.",
        ("yujin", "left"): "괜찮아요, 제가 봤어요! …그래도 다음엔 도현 씨 눈으로 한 번 봐 주세요.",
        ("seoyun", "good"): "이번 카피는 더 짧은데 더 세다. 너 이제 내 경쟁자야, 알지?",
        ("seoyun", "ok"): "돌아오긴 했는데 결국 맞췄네. 지난번보다 덜 돌려보냈어, 나.",
        ("seoyun", "quick"): "또 글자 수만 맞췄지? 두 번은 못 봐준다~ 다음엔 진짜 같이 줄여.",
        ("seoyun", "left"): "내 카피 또 내가 줄였어. 이번엔 저녁에 디저트까지야.",
    }
    def ws_react_line(who, key):
        line = WS_REACT2_OVERTIME[who] if key == "overtime" else WS_REACT2[(who, key)]
        return ri(*line) if isinstance(line, tuple) else line

label work_shift_reaction:
    $ _who = active_route if active_route in ("ria", "jihyun", "yujin", "seoyun") else "jihyun"
    $ _st = dict((t["who"], t["status"]) for t in ws["tasks"])[_who]
    if ws["stage"] >= 2 and (_who, _st) in WS_REACT2:
        if ws["overtime"]:
            $ _line = ws_react_line(_who, "overtime")
            call work_shift_react_say
        $ _line = ws_react_line(_who, _st)
        call work_shift_react_say
        return
    if ws["overtime"]:
        if _who == "ria":
            r "[ri('너 아직 안 갔어? …나도 정리하다 늦었어. 같이 내려가자.', '아직 안 가셨어요? …저도 정리하다 늦었어요. 같이 내려가요.')]"
        elif _who == "jihyun":
            j "야근은 칭찬 안 해. …불은 내가 끄고 갈 테니까, 같이 나가."
        elif _who == "yujin":
            y "도현 씨도 남으셨네요… 사무실에 둘만 있으니까 좀 이상한 기분이에요."
        else:
            s "어머, 야근 동지네~ 편의점 커피 하나 사 줄게. 대신 십 분만 수다 떨다 가."
    if _who == "ria":
        if _st == "good":
            r "[ri('내 안내판 검수 완벽하던데? 현장 나가면 네 덕에 줄 하나도 안 꼬이겠다!', '제 안내판 검수 완벽하던데요? 현장 나가면 도현 씨 덕에 줄 하나도 안 꼬이겠어요!')]"
        elif _st == "ok":
            r "[ri('안내판 봐 줘서 고마워! 조금 헤매던데, 그것도 귀여웠어~', '안내판 봐 주셔서 고마워요! 조금 헤매시던데, 그것도 귀여웠어요~')]"
        elif _st == "quick":
            r "[ri('내 거 대충 본 거 다 티 나거든? …다음엔 제대로 봐 줘야 해.', '제 거 대충 보신 거 다 티 나거든요? …다음엔 제대로 봐 주세요.')]"
        else:
            r "[ri('내 요청은 읽음 표시만 떴더라? 흥, 내일 아침 커피로 갚아.', '제 요청은 읽음 표시만 떴던데요? 흥, 내일 아침 커피로 갚으세요.')]"
    elif _who == "jihyun":
        if _st == "good":
            j "일정표 확인했어. 군더더기 없네. …이런 건 계속 도현 씨한테 맡길게."
        elif _st == "ok":
            j "일정표는 맞게 왔어. 몇 번 고친 건 봤고. 다음엔 한 번에 보내."
        elif _st == "quick":
            j "일정표, 칸은 찼는데 조건이 안 맞아. 다음엔 조건부터 읽어."
        else:
            j "내 일정표는 결국 내가 채웠어. 바빴던 건 알아. 그래도 말은 해 줘."
    elif _who == "yujin":
        if _st == "good":
            y "검수해 주신 거 보고 바로 고쳤어요! 제가 놓친 데까지 다 찾으셨더라고요…"
        elif _st == "ok":
            y "끝까지 봐 주셔서 감사해요. 저도 처음엔 한참 헤맸어요."
        elif _st == "quick":
            y "확인해 주셔서 감사해요…! 그, 혹시 시간 나시면 한 번만 더 봐 주실 수 있을까요?"
        else:
            y "아, 시안은 괜찮아요! 바쁘신 거 알았어요… 다음에 봐 주시면 돼요."
    else:
        if _st == "good":
            s "카피 받았어. 딱 한 줄인데 할 말은 다 있네~ 클라이언트한테 내가 쓴 척해도 돼?"
        elif _st == "ok":
            s "몇 번 돌려받긴 했지만 결과는 좋아. 줄이는 게 쓰는 것보다 어렵지?"
        elif _st == "quick":
            s "글자 수는 맞췄네. 근데 맛이 없어, 도현 씨. 다음엔 나랑 같이 줄이자."
        else:
            s "내 카피는 결국 내가 줄였어~ 대신 오늘 저녁은 도현 씨가 사는 걸로."
    return

label work_shift_react_say:
    if _who == "ria":
        r "[_line!q]"
    elif _who == "jihyun":
        j "[_line!q]"
    elif _who == "yujin":
        y "[_line!q]"
    else:
        s "[_line!q]"
    return

# 메인 화면 '미니게임'에서 연습하기(기록·호감도는 남지 않는다).
label work_shift_free:
    $ chapter = "업무 시간 연습"
    $ location = "업무 시간 연습"
    $ cream_focus = None
    $ ws = ws_new(1, None, free=True)
    call screen work_shift_screen
    $ ws_settle()
    call screen ws_summary
    return
