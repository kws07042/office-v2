# 히로인 리깅 표정: 리깅으로 뽑은 몸 입상 한 장 위에 얼굴 파츠만 겹쳐 표정·깜빡임·입 모양을 바꾼다.
# 몸·머리카락·포즈는 그대로 두고 눈썹·눈·입·홍조만 바뀐다. 대사가 나오는 동안 입이 움직인다(립싱크).
#
# 파일 (원본: CharacterRigs의 WebGL 리그, 2080x3120을 절반으로 줄인 1040x1560 기준):
#   images/characters/<인물>/rig/<인물>_<의상>_<포즈>_body.png                  몸 입상(기본 얼굴)
#   images/characters/<인물>/rig/face/<인물>_<의상>_<포즈>_<표정>.png           표정 (기본 얼굴과 다른 곳만 불투명)
#   ..._<표정>_blink1.png / _blink.png    반쯤 감음 / 다 감음 (그 표정과 다른 눈 부분만)
#   ..._<표정>_talk1.png  / _talk2.png    입 조금 / 크게 벌림 (그 표정과 다른 입 부분만)
# 상자 위치·키 측정: images/characters/RIG_PARTS.json
#
# 리깅이 없는 의상·포즈(집옷·겨울옷·데이트복 등)는 예전처럼 표정별 정지 입상을 쓴다.

init -5 python:
    import json as _fp_json
    import random as _fp_random
    import time as _fp_time

    # 리깅 입상을 끄려면 False로 바꾼다. 그러면 모든 포즈가 예전 정지 입상으로 돌아간다.
    HEROINE_RIG_ON = True

    try:
        with renpy.file("images/characters/RIG_PARTS.json") as _fp_file:
            RIG_PARTS = _fp_json.load(_fp_file).get("poses", {})
    except Exception:
        RIG_PARTS = {}

    FACE_EXPRESSIONS = ("neutral", "smile", "laugh", "blush", "sad", "serious", "surprise", "pout", "teary")
    FACE_BLINK_GAP = (2.4, 5.6)     # 깜빡임 사이 시간(초)
    FACE_BLINK_HALF = 0.05          # 반쯤 감은 시간
    FACE_BLINK_CLOSED = 0.08        # 다 감은 시간
    FACE_TALK_STEP = 0.085          # 입 모양 한 박자
    FACE_TALK_CPS = 13.0            # 글자 즉시 표시일 때 말하는 속도로 보는 글자 수(초당)
    FACE_TALK_LIMIT = (0.45, 4.5)   # 한 대사에서 입을 움직이는 최소·최대 시간

    def rig_key(who, outfit, pose):
        return "%s_%s_%s" % (who, outfit, pose)

    def rig_body_path(who, outfit, pose):
        return "images/characters/%s/rig/%s_body.png" % (who, rig_key(who, outfit, pose))

    def rig_face_path(who, outfit, pose, expression, suffix=""):
        return "images/characters/%s/rig/face/%s_%s%s.png" % (who, rig_key(who, outfit, pose), expression, suffix)

    def rig_ready(who, outfit, pose):
        return (HEROINE_RIG_ON and rig_key(who, outfit, pose) in RIG_PARTS
            and renpy.loadable(rig_body_path(who, outfit, pose))
            and renpy.loadable(rig_face_path(who, outfit, pose, "neutral")))

    def rig_expressions(who, outfit, pose):
        return {name for name in FACE_EXPRESSIONS if renpy.loadable(rig_face_path(who, outfit, pose, name))}

    def rig_metrics(who, outfit, pose):
        rec = RIG_PARTS.get(rig_key(who, outfit, pose), {})
        return rec.get("metrics")

    class _FaceTalkState(object):
        """누가 언제까지 말하는지. 세이브·되감기에 남기지 않는 화면 상태라 store 밖에 둔다."""
        who = None
        until = 0.0

    def heroine_talk_start(who, what):
        text = renpy.filter_text_tags(what or "", allow=[])
        letters = len([ch for ch in text if not ch.isspace()])
        cps = float(getattr(preferences, "text_cps", 0) or 0)
        # 글자가 하나씩 찍히면 그 속도에, 즉시 표시면 말하는 속도에 입을 맞춘다.
        seconds = letters / (cps if cps > 0 else FACE_TALK_CPS)
        seconds = max(FACE_TALK_LIMIT[0], min(FACE_TALK_LIMIT[1], seconds))
        _FaceTalkState.who = who
        _FaceTalkState.until = _fp_time.time() + seconds

    def heroine_talk_stop(who=None):
        if who is None or _FaceTalkState.who == who:
            _FaceTalkState.who = None

    def heroine_talking(who):
        return _FaceTalkState.who == who and _fp_time.time() < _FaceTalkState.until

    def _rig_layer(path):
        return renpy.displayable(path) if renpy.loadable(path) else None

    # 깜빡임 일정은 입상 밖에 둔다. 입상은 다시 그릴 때마다 새로 만들어지므로(DynamicDisplayable),
    # 일정을 입상 안에 두면 매번 처음부터 다시 세어 첫 깜빡임 뒤로는 깜빡이지 않았다.
    _face_blink_next = {}
    _face_blink_rng = {}
    _face_blink_count = {}  # 검사용: 얼굴마다 깜빡임을 마친 횟수

    class _FaceBlink(renpy.Displayable):
        """정해진 간격으로 반쯤 감음 → 다 감음 → 반쯤 감음을 짧게 보여 준다. 간격은 매번 조금씩 다르다."""
        def __init__(self, half, closed, seed, **kwargs):
            super(_FaceBlink, self).__init__(**kwargs)
            self.half = half
            self.closed = closed
            self.seed = seed

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            now = _fp_time.time()
            rng = _face_blink_rng.setdefault(self.seed, _fp_random.Random(self.seed))
            if self.seed not in _face_blink_next:
                _face_blink_next[self.seed] = now + rng.uniform(1.0, FACE_BLINK_GAP[1])
            t = now - _face_blink_next[self.seed]
            steps = (FACE_BLINK_HALF, FACE_BLINK_HALF + FACE_BLINK_CLOSED, 2 * FACE_BLINK_HALF + FACE_BLINK_CLOSED)
            if t < 0:
                renpy.redraw(self, -t)
                return rv
            if t >= steps[2]:
                _face_blink_count[self.seed] = _face_blink_count.get(self.seed, 0) + 1
                _face_blink_next[self.seed] = now + rng.uniform(*FACE_BLINK_GAP)
                renpy.redraw(self, _face_blink_next[self.seed] - now)
                return rv
            child = self.closed if steps[0] <= t < steps[1] else (self.half or self.closed)
            if child is not None:
                rv.blit(renpy.render(child, width, height, st, at), (0, 0))
            renpy.redraw(self, min(s for s in steps if s > t) - t)
            return rv

        def visit(self):
            return [c for c in (self.half, self.closed) if c is not None]

    def _face_talk_display(who, small, big):
        # 닫힘 → 조금 → 크게 → 조금 순서로 입을 여닫는다. 말이 끝나면 표정의 입으로 돌아간다.
        cycle = (None, small, big, small)
        def show(st, at):
            if not heroine_talking(who):
                return Null(), 0.1
            child = cycle[int(st / FACE_TALK_STEP) % len(cycle)]
            return (child if child is not None else Null()), FACE_TALK_STEP
        return DynamicDisplayable(show)

    def heroine_rig_composite(who, outfit, pose, expression):
        rec = RIG_PARTS[rig_key(who, outfit, pose)]
        xy = tuple(rec["box"][:2])
        body = rig_body_path(who, outfit, pose)
        layers = [(0, 0), body, xy, rig_face_path(who, outfit, pose, expression)]
        closed = _rig_layer(rig_face_path(who, outfit, pose, expression, "_blink"))
        if closed is not None:
            half = _rig_layer(rig_face_path(who, outfit, pose, expression, "_blink1"))
            layers += [xy, _FaceBlink(half, closed, rig_key(who, outfit, pose) + expression)]
        small = _rig_layer(rig_face_path(who, outfit, pose, expression, "_talk1"))
        big = _rig_layer(rig_face_path(who, outfit, pose, expression, "_talk2"))
        if small is not None or big is not None:
            layers += [xy, _face_talk_display(who, small or big, big or small)]
        return Composite(renpy.image_size(body), *layers)

    def heroine_speaking_callback(person, event, **kwargs):
        # 대사가 화면에 나올 때부터 입을 움직이고, 다음 대사로 넘어가면 멈춘다.
        if person not in HEROINES:
            if event == "begin":
                heroine_talk_stop()
            return
        if event == "show":
            heroine_talk_start(person, getattr(renpy.store, "_last_raw_what", "") or "")
        elif event == "end":
            heroine_talk_stop(person)
