# 히로인 표정 파츠: 몸 입상(neutral) 한 장 위에 얼굴 파츠만 겹쳐 표정을 바꾼다.
# 몸·머리카락·고개 기울기는 그대로 두고 눈썹·눈·입·볼 홍조만 바뀐다.
#
# 파일 (포즈마다 같은 크롭 상자, 모두 투명 PNG):
#   images/characters/<인물>/face/<인물>_<의상>_<포즈>_<표정>.png        표정 (눈썹·눈·입·홍조)
#   images/characters/<인물>/face/<인물>_<의상>_<포즈>_<표정>_blink.png  눈 감음 (눈 부분만 불투명)
#   images/characters/<인물>/face/<인물>_<의상>_<포즈>_<표정>_talk.png   입 벌림 (입 부분만 불투명)
# 상자 위치: images/characters/FACE_PARTS.json  {"<인물>_<의상>_<포즈>": [x, y], ...}  (neutral 입상 픽셀 좌표)
#
# 파츠가 없는 포즈는 예전처럼 표정별 전신 입상을 쓴다.

default heroine_speaking = None

init -3 python:
    import json as _fp_json
    import random as _fp_random

    try:
        with renpy.file("images/characters/FACE_PARTS.json") as _fp_file:
            FACE_PARTS = _fp_json.load(_fp_file)
    except Exception:
        FACE_PARTS = {}

    FACE_BLINK_GAP = (2.2, 5.5)     # 깜빡임 사이 시간(초)
    FACE_BLINK_CLOSED = 0.11        # 눈을 감고 있는 시간
    FACE_TALK_STEP = 0.11           # 입을 여닫는 한 박자

    def face_part_path(who, outfit, pose, expression, suffix=""):
        return "images/characters/%s/face/%s_%s_%s_%s%s.png" % (who, who, outfit, pose, expression, suffix)

    def face_parts_ready(who, outfit, pose):
        return ("%s_%s_%s" % (who, outfit, pose)) in FACE_PARTS and renpy.loadable(face_part_path(who, outfit, pose, "neutral"))

    def face_parts_expressions(who, outfit, pose):
        names = ("neutral", "smile", "laugh", "blush", "sad", "serious", "pout", "surprise", "teary")
        return {name for name in names if renpy.loadable(face_part_path(who, outfit, pose, name))}

    class _FaceBlink(renpy.Displayable):
        """정해진 간격으로 눈 감음 파츠를 잠깐 보여 준다. 간격은 매번 조금씩 다르다."""
        def __init__(self, path, **kwargs):
            super(_FaceBlink, self).__init__(**kwargs)
            self.child = renpy.displayable(path)
            self.rng = _fp_random.Random(hash(path))
            self.next_blink = self.rng.uniform(*FACE_BLINK_GAP)

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            if st < self.next_blink:
                renpy.redraw(self, self.next_blink - st)
            elif st < self.next_blink + FACE_BLINK_CLOSED:
                rv.blit(renpy.render(self.child, width, height, st, at), (0, 0))
                renpy.redraw(self, self.next_blink + FACE_BLINK_CLOSED - st)
            else:
                self.next_blink = st + self.rng.uniform(*FACE_BLINK_GAP)
                renpy.redraw(self, self.next_blink - st)
            return rv

        def visit(self):
            return [self.child]

    def _face_talk_display(who, path):
        child = renpy.displayable(path)
        def show(st, at):
            if renpy.store.heroine_speaking != who:
                return Null(), 0.1
            return (child if int(st / FACE_TALK_STEP) % 2 == 0 else Null()), FACE_TALK_STEP
        return DynamicDisplayable(show)

    def heroine_face_composite(who, outfit, pose, expression):
        base = "images/characters/%s/%s_%s_%s_neutral.png" % (who, who, outfit, pose)
        xy = tuple(FACE_PARTS["%s_%s_%s" % (who, outfit, pose)])
        layers = [(0, 0), base, xy, face_part_path(who, outfit, pose, expression)]
        blink = face_part_path(who, outfit, pose, expression, "_blink")
        if renpy.loadable(blink):
            layers += [xy, _FaceBlink(blink)]
        talk = face_part_path(who, outfit, pose, expression, "_talk")
        if renpy.loadable(talk):
            layers += [xy, _face_talk_display(who, talk)]
        return Composite(renpy.image_size(base), *layers)

    def heroine_speaking_callback(person, event, **kwargs):
        # 대사 글자가 찍히는 동안만 입을 움직인다.
        if event == "show" and person in HEROINES:
            renpy.store.heroine_speaking = person
        elif event in ("slow_done", "end"):
            renpy.store.heroine_speaking = None
            renpy.restart_interaction()
