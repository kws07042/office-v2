# 미니게임 5종. 대본 속 장면을 직접 해 보는 짧은 놀이(각 1~3분).
#   sign   안내판 옮기기        리아  C01 첫 출근 행사장
#   cards  빵·차 카드게임       지현  R11 거실
#   photo  기록집 사진          공통  데이트에서 도현의 사진
#   trim   한 줄로 줄이기       서윤  C04 카피 요청
#   spot   어디가 달라졌어요?   유진  C03 시안 비교
# 이야기 중에는 시작 전에 할지 묻고, 건너뛰어도 이야기는 그대로 이어진다(성공하면 마음 +1, 반응 한 줄).
# 자동 검사(테스트) 중이거나 스킵 중이거나 설정에서 끄면 나오지 않는다. 메인 화면 "미니게임"에서 다시 할 수 있다.

default persistent.minigames_on = True
default persistent.minigame_best = {}
default persistent.album = []
default mg_result = None
default persistent.mg_pending = None
default mg_pick = None
default mg_dir = "→"
default mg_cell = (1, 1)
default mg_off = set()

init -2 python:
    MG_INFO = {
        "sign": ("안내판 옮기기", "리아", "손님 줄이 갈라지지 않게, 화살표 안내판을 놓을 자리와 방향을 정하세요."),
        "cards": ("빵·차 카드게임", "지현", "빵과 어울리는 차를 짝지어 모으세요. 다섯 장씩 가져가고, 점수가 높은 쪽이 이깁니다."),
        "photo": ("기록집 사진", "도현", "뷰파인더를 옮겨 오늘의 한 장을 고르세요. 기록집에 남습니다."),
        "trim": ("한 줄로 줄이기", "서윤", "꼭 남겨야 할 말은 지키고, 글자 수 안으로 줄이세요."),
        "spot": ("어디가 달라졌어요?", "유진", "왼쪽 원래 시안과 오른쪽 수정 시안에서 달라진 곳 세 군데를 찾으세요."),
    }

    def mg_should_offer():
        return bool(persistent.minigames_on) and not renpy.is_in_test() and not renpy.is_skipping()

    def mg_record(game, score):
        best = dict(persistent.minigame_best or {})
        best[game] = max(best.get(game, 0), score)
        persistent.minigame_best = best

    # ---------- 1. 안내판 옮기기 ----------
    # 6x4 칸. E 입구, B 부스, P 기둥, 숫자 = 안내판을 놓을 수 있는 자리.
    SIGN_ROUNDS = [
        dict(rows=["E..1.B", "..P...", "2.....", "...3.."], answer=("1", "→"),
             hints={"2": "거긴 입구 바로 옆이라 줄 서는 사람한테 가려.", "3": "거기선 반대쪽 줄에서도 보여. 아까 그 문제야!", "1": "자리는 맞아! 방향만 다시 보자."},
             goal="입구로 들어온 손님이 처음 보는 곳에, 부스 쪽을 가리키게."),
        dict(rows=["......", "E.P1.B", "..2...", "3....."], answer=("2", "↗\uFE0E"),
             hints={"1": "기둥 바로 뒤라 입구에선 안 보여.", "3": "거긴 출구 쪽이야. 들어오는 사람은 못 봐.", "2": "자리는 좋아. 부스가 어느 쪽인지 다시 봐 봐."},
             goal="기둥에 가리지 않게. 부스는 오른쪽 위."),
        dict(rows=["B....E", "..P...", ".1..2.", "....3."], answer=("2", "←"),
             hints={"1": "너무 안쪽이라 손님이 이미 헤매고 난 뒤야.", "3": "거긴 바닥 짐 옆이라 사람들이 안 지나가.", "2": "자리 정답! 입구가 오른쪽이니까 방향은..."},
             goal="이번엔 입구가 오른쪽. 처음 갈림길에서 바로 보이게."),
    ]
    SIGN_DIRS = ["←", "↑", "→", "↓", "↗\uFE0E", "↖\uFE0E"]

    # ---------- 2. 빵·차 카드게임 ----------
    BREADS = ["크루아상", "소금빵", "메론빵"]
    TEAS = ["홍차", "녹차", "유자차"]
    PAIRS = {"크루아상": "홍차", "소금빵": "녹차", "메론빵": "유자차"}
    CARD_ART = {"크루아상": "croissant", "소금빵": "saltbread", "메론빵": "melonbread", "홍차": "blacktea", "녹차": "greentea", "유자차": "yuzutea"}

    def cards_score(hand):
        score = 0
        kinds = 0
        for bread, tea in PAIRS.items():
            n = min(hand.count(bread), hand.count(tea))
            score += 3 * n
            if n:
                kinds += 1
        if kinds == 3:
            score += 2
        return score

    def cards_new_game(seed=None):
        rnd = renpy.random.Random(seed)
        deck = (BREADS + TEAS) * 3
        rnd.shuffle(deck)
        return dict(deck=deck[4:], market=deck[:4], me=[], rival=[], turn="me", log="먼저 가져가. 손님이니까.", rnd=rnd)

    def cards_rival_pick(g):
        best = None
        for i, c in enumerate(g["market"]):
            gain = cards_score(g["rival"] + [c]) - cards_score(g["rival"])
            # 상대에게 필요한 카드를 막는 값도 조금 본다.
            block = cards_score(g["me"] + [c]) - cards_score(g["me"])
            value = gain * 2 + block + g["rnd"].random() * 0.5
            if best is None or value > best[0]:
                best = (value, i)
        return best[1]

    def cards_take(g, i, who):
        card = g["market"].pop(i)
        g[who].append(card)
        if g["deck"]:
            g["market"].append(g["deck"].pop(0))
        return card

    class CardsPick(Action):
        def __init__(self, g, i):
            self.g, self.i = g, i
        def __call__(self):
            g = self.g
            if g["turn"] != "me" or len(g["me"]) >= 5:
                return
            mine = cards_take(g, self.i, "me")
            if len(g["rival"]) < 5:
                j = cards_rival_pick(g)
                theirs = cards_take(g, j, "rival")
                g["log"] = "%s 가져갔네. 나는 %s." % (mine, theirs)
            if len(g["me"]) >= 5:
                g["turn"] = "done"
            renpy.restart_interaction()

    # ---------- 3. 기록집 사진 ----------
    PHOTO_SPOTS = {
        "ria_r15": ("images/bg/bg_park.jpg", (0, 1), "긴 의자에 길게 드리운 빛"),
        "jihyun_r05": ("images/bg/bg_cafe.jpg", (0, 0), "창가로 들어오는 오후 빛"),
        "yujin_r07": ("images/bg/bg_bookcafe.jpg", (1, 0), "책장 사이로 떨어지는 조명"),
        "seoyun_r11": ("images/bg/bg_park.jpg", (2, 0), "강 건너 다리와 하늘"),
        "free": ("images/bg/bg_street.jpg", (1, 1), "퇴근길 가로수 사이"),
    }

    def photo_score(spot, cell):
        # cell은 뷰파인더 왼쪽 위 위치(칸 단위, 0~2, 소수 가능). 목표와 가까울수록 높은 점수.
        tx, ty = PHOTO_SPOTS[spot][1]
        d = ((tx - cell[0]) ** 2 + (ty - cell[1]) ** 2) ** 0.5
        return 3 if d <= 0.35 else (2 if d <= 1.1 else 1)

    # 뷰파인더: 사진 위에서 잡고 끌어 앵글을 고른다. 안쪽은 움직이는 동안 그 자리의 밝은 사진을 그린다.
    PHOTO_W, PHOTO_H = 1440, 810         # 화면에 깔린 사진 크기(1080p)
    VIEW_W, VIEW_H = 720, 405            # 뷰파인더 크기
    PHOTO_STEP_X, PHOTO_STEP_Y = 360.0, 202.5   # 칸 1개 = 이만큼(px)

    class PhotoWindow(renpy.Displayable):
        def __init__(self, path, **kwargs):
            super(PhotoWindow, self).__init__(**kwargs)
            self.path = path
            self.drag = None

        def render(self, width, height, st, at):
            x = getattr(self.drag, "x", None)
            y = getattr(self.drag, "y", None)
            x = PHOTO_STEP_X if x is None else x
            y = PHOTO_STEP_Y if y is None else y
            r = renpy.Render(VIEW_W, VIEW_H)
            r.blit(renpy.render(Transform(photo_crop_at(self.path, x, y), xysize=(VIEW_W, VIEW_H)), VIEW_W, VIEW_H, st, at), (0, 0))
            for (bx, by, bw, bh) in ((0, 0, VIEW_W, 6), (0, VIEW_H - 6, VIEW_W, 6), (0, 0, 6, VIEW_H), (VIEW_W - 6, 0, 6, VIEW_H)):
                r.blit(renpy.render(Solid("#FFFDFB"), bw, bh, st, at), (bx, by))
            mark = renpy.render(Text("+", size=51, color="#FFFDFB", outlines=[]), VIEW_W, VIEW_H, st, at)
            r.blit(mark, (VIEW_W // 2 - mark.width // 2, VIEW_H // 2 - mark.height // 2))
            renpy.redraw(self, 0)
            return r

        def visit(self):
            return []

    def photo_make_viewfinder(path, cell=(1, 1)):
        win = PhotoWindow(path)
        drag = Drag(d=win, drag_name="viewfinder", draggable=True, droppable=False, drag_offscreen=False,
                    xpos=int(cell[0] * PHOTO_STEP_X), ypos=int(cell[1] * PHOTO_STEP_Y))
        win.drag = drag
        return drag

    def photo_view_cell(drag):
        x = getattr(drag, "x", None)
        y = getattr(drag, "y", None)
        x = PHOTO_STEP_X if x is None else x
        y = PHOTO_STEP_Y if y is None else y
        return (round(x / PHOTO_STEP_X, 2), round(y / PHOTO_STEP_Y, 2))

    def photo_move(drag, x, y, delay=0.15):
        x = max(0, min(PHOTO_W - VIEW_W, int(x)))
        y = max(0, min(PHOTO_H - VIEW_H, int(y)))
        drag.snap(x, y, delay)

    class PhotoNudge(Action):
        def __init__(self, drag, dx, dy):
            self.drag, self.dx, self.dy = drag, dx, dy
        def __call__(self):
            cx, cy = photo_view_cell(self.drag)
            photo_move(self.drag, cx * PHOTO_STEP_X + self.dx, cy * PHOTO_STEP_Y + self.dy, 0.1)

    class PhotoJump(Action):
        # 사진의 다른 곳을 누르면 뷰파인더 가운데가 그 자리로 온다.
        def __init__(self, drag, ox, oy):
            self.drag, self.ox, self.oy = drag, ox, oy
        def __call__(self):
            mx, my = renpy.get_mouse_pos()
            photo_move(self.drag, mx - self.ox - VIEW_W / 2, my - self.oy - VIEW_H / 2)

    class PhotoShoot(Action):
        def __init__(self, drag):
            self.drag = drag
        def __call__(self):
            silk_sfx("photo_shutter")
            return photo_view_cell(self.drag)

    def photo_crop(spot, cell):
        # 실제 그림 크기에 맞춰 뷰파인더가 덮던 영역을 잘라낸다(배경 그림은 1280×720보다 클 수 있다).
        path = PHOTO_SPOTS[spot][0]
        return photo_crop_at(path, cell[0] * PHOTO_STEP_X, cell[1] * PHOTO_STEP_Y)

    def photo_crop_at(path, x, y):
        iw, ih = renpy.image_size(path)
        sx, sy = iw / float(PHOTO_W), ih / float(PHOTO_H)
        return Crop((int(x * sx), int(y * sy), int(VIEW_W * sx), int(VIEW_H * sy)), path)

    # ---------- 4. 한 줄로 줄이기 ----------
    TRIM_ROUNDS = [
        dict(chips=["이번 주말", "오전 10시부터", "시청 앞 광장에서", "누구나 부담 없이", "즐길 수 있는", "향기 체험 팝업이", "드디어", "열립니다"],
             keep=["이번 주말", "시청 앞 광장에서", "향기 체험 팝업이", "열립니다"], limit=26,
             brief="언제·어디서·무엇은 빼지 말고, 26자 안으로."),
        dict(chips=["바쁜 하루 끝에", "오늘도 정말", "고생 많으셨어요.", "따뜻한 차 한 잔은", "저희가", "준비해 둘게요."],
             keep=["고생 많으셨어요.", "따뜻한 차 한 잔은", "준비해 둘게요."], limit=24,
             brief="인사와 약속은 남기고, 24자 안으로."),
    ]

    def trim_text(chips, off):
        return " ".join(c for c in chips if c not in off)

    def trim_len(chips, off):
        return len(trim_text(chips, off).replace(" ", ""))

    # ---------- 5. 어디가 달라졌어요? ----------
    # 블록: (이름, x, y, w, h)  /  원래·수정 시안의 내용
    SPOT_BLOCKS = [
        ("head", 45, 45, 495, 135), ("sub", 45, 195, 495, 60), ("img", 45, 270, 300, 255),
        ("arrow", 368, 270, 172, 120), ("date", 368, 405, 172, 120), ("logo", 45, 540, 495, 60),
    ]
    SPOT_ORIG = {"head": ("퇴근길 향기", "#B3123F", 60), "sub": ("오늘의 끝에 한 모금", "#3B0B22", 30), "img": ("병 사진", "#F2C14E", 33),
                 "arrow": ("→", "#3B0B22", 66), "date": ("11.24\n토", "#3B0B22", 33), "logo": ("ONBIT", "#6E4553", 27)}
    SPOT_EDIT = dict(SPOT_ORIG, head=("퇴근길 향기", "#2F6E8F", 60), arrow=("←", "#3B0B22", 66), date=("11.24", "#3B0B22", 33))
    SPOT_ANSWERS = {"head", "arrow", "date"}
    # 그림 시안 2쌍. 칸 번호(3x4, 왼쪽 위부터 1~12)가 어느 '달라진 곳'에 속하는지.
    SPOT_PAIRS = [
        dict(img="spot_pair1", groups={1: "title", 2: "title", 3: "title", 8: "arrow", 7: "leaf", 10: "leaf"}),
        dict(img="spot_pair2", groups={5: "steam", 6: "candle", 10: "time"}),
    ]
    def spot_art_ready():
        return all(renpy.loadable("images/minigame/%s_%s.png" % (p["img"], k)) for p in SPOT_PAIRS for k in ("orig", "edit"))

    # ---------- 공통: 함께하는 히로인과 무대 ----------
    # 놀이마다 그 장면의 히로인이 오른쪽에 서서 말풍선으로 반응한다(정답이면 웃고, 틀리면 시무룩).
    MG_HOST = {
        "hub": (None, "images/bg/bg_office.jpg"),
        "sign": ("ria", "images/bg/bg_popup.jpg"),
        "cards": ("jihyun", "images/bg/bg_jihyun_home.jpg"),
        "photo": (None, "images/bg/bg_street.jpg"),
        "trim": ("seoyun", "images/bg/bg_office.jpg"),
        "spot": ("yujin", "images/bg/bg_meeting.jpg"),
    }
    MG_NAME = {"ria": "리아", "jihyun": "지현", "yujin": "유진", "seoyun": "서윤"}
    MG_HELLO = {
        "sign": "입구로 들어온 손님 눈으로 봐 줘! 처음 보이는 데가 어디일까?",
        "cards": "손님이니까 먼저 골라. ...봐주진 않을 거야.",
        "trim": "꼭 남길 말만 남기는 게 요령이야~ 나머진 과감하게!",
        "spot": "저, 저도 처음엔 한참 찾았어요. 천천히 보세요.",
    }
    # 화살표 글자는 윈도에서 파란 그림 글자로 바뀌므로, 같은 → 를 돌려서 그린다.
    MG_ARROW_ANGLE = {"←": 180, "↑": -90, "→": 0, "↓": 90, "↗︎": -45, "↖︎": -135}

    def mg_arrow(d, size=39, color="#3B0B22"):
        return Transform(Text("→", font="fonts/Pretendard-Regular.otf", size=size, color=color, outlines=[]), rotate=MG_ARROW_ANGLE.get(d, 0), rotate_pad=False)

    def mg_portrait(who, face="neutral"):
        face = heroine_resolve_face(face, "office", "pose01", who)
        return "images/characters/%s/%s_office_pose01_%s.png" % (who, who, face)

    def mg_face_thumb(who):
        path = mg_portrait(who, "smile")
        k = sprite_scale(path)
        return Transform(Crop(tuple(int(round(v * k)) for v in (218, 0, 240, 240)), path), xysize=(144, 144))

    def mg_stars(score, top):
        if not top:
            return 1
        ratio = float(score) / top
        return 3 if ratio >= 0.85 else (2 if ratio >= 0.5 else 1)

# ---------------- 공통 화면 ----------------

style mg_title is default:
    font "fonts/GowunDodum-Regular.ttf"
    bold True
    size 51
    color "#3B0B22"
style mg_text is default:
    font "fonts/GowunDodum-Regular.ttf"
    size 30
    color "#3B0B22"
style mg_small is mg_text:
    size 24
    color "#6E4553"
style mg_button is default:
    background silk("flat", "#FFF8F2", 24)
    hover_background silk("flat", "#F6D9DF", 24)
    selected_background silk("flat", "#3B0B22", 24)
    insensitive_background silk("flat", "#EDE6E1", 24)
    padding (33, 17)
style mg_button_text is mg_text:
    hover_color "#B3123F"
    insensitive_color "#B5A8AC"
    selected_color "#FFF8F2"
    selected_hover_color "#FFF8F2"
style mg_accent_button is mg_button:
    background silk("flat", "#9A2144", 24)
    hover_background silk("flat", "#741430", 24)
    insensitive_background silk("flat", "#C9B4BB", 24)
style mg_accent_button_text is mg_button_text:
    color "#FFFDFB"
    hover_color "#FFFDFB"

transform mg_host_in:
    on show:
        alpha 0.0 xoffset 60
        easein 0.35 alpha 1.0 xoffset 0
    on replace:
        alpha 1.0 xoffset 0

transform mg_stamp_anim:
    on show:
        alpha 0.0 zoom 0.4 rotate -8
        easein_back 0.28 alpha 1.0 zoom 1.0 rotate -4
        pause 0.55
        linear 0.3 alpha 0.0

screen mg_stamp(stamp, cx, cy):
    if stamp == "good":
        # 맞히면 결재 도장(approval_stamp.png)을 찍는다.
        fixed:
            at mg_stamp_anim
            xpos cx ypos cy xanchor 0.5 yanchor 0.5 xysize (240, 240)
            add Transform(gx("approval_stamp"), zoom=1.15) align (0.5, 0.5)
            text "정답!" font "fonts/Jua-Regular.ttf" size 44 color "#FFFFFF" outlines [(5, "#C2416A", 0, 0)] align (0.5, 0.92)
    elif stamp:
        text "다시!":
            at mg_stamp_anim
            font "fonts/Jua-Regular.ttf" size 117
            color "#FFF8F2"
            outlines [(8, "#3B0B22", 0, 0), (3, "#00000040", 0, 6)]
            xpos cx ypos cy xanchor 0.5 yanchor 0.5

transform mg_pop:
    on show:
        alpha 0.0 zoom 0.85
        easein_back 0.3 alpha 1.0 zoom 1.0

screen mg_frame(title, subtitle="", game=None, msg="", face="neutral", host=True, panel=False, close=None):
    modal True
    zorder 150
    $ host_who, host_bg = MG_HOST.get(game, (None, None))
    add Solid("#F6EFE9")
    if host_bg and renpy.loadable(host_bg):
        add Transform(host_bg, blur=24, xysize=(1920, 1080))
        add Solid("#F6EFE9") alpha 0.78
    # 목업 스타일: 밝은 아이보리 머리 띠 + 아래 가는 선.
    add Solid("#FBF7F2") alpha 0.97 xysize (1920, 135)
    add Solid("#E3DAD2") xysize (1920, 2) ypos 134
    if panel:
        # 공용 대형 메뉴판: 흰 판 + 가는 선 + 부드러운 그림자. 오른쪽 위 X(gui_close)는 돌아가기와 같다.
        add gx_soft("#FFFFFF", 0.96, "#E3DAD2", 1.5, r=28) xpos 24 ypos 150 xysize (1872, 912)
        if close is not None:
            imagebutton:
                idle gx_panel_close
                hover Transform(gx_panel_close, matrixcolor=TintMatrix("#C2416A"))
                xanchor 1.0 xpos 1884 ypos 156
                action close
                alt "닫기"
    if host_who and host:
        add mg_portrait(host_who, face) zoom 0.58 xanchor 0.5 xpos 1650 ypos 321
        frame:
            xpos 1350 ypos 156 xsize 534 padding (30, 18, 30, 24)
            background silk_surface("panel")
            vbox:
                spacing 6
                text MG_NAME[host_who] font "fonts/Jua-Regular.ttf" size 30 color cream_speaker_color(MG_NAME[host_who], history=True)
                text (msg or MG_HELLO.get(game, "")) style "mg_text" size 27 line_spacing 6
    vbox:
        xpos 60 ypos 21 spacing 3
        text title font silk_title_font(title) size 48 color "#2B2F38"
        if subtitle:
            text subtitle style "mg_small" color "#8A8F9A" xmaximum 1770
    transclude

screen mg_bubble(who, msg, px=60, py=960):
    # 화면이 넓게 필요한 놀이에서는 아래쪽 말풍선 한 줄로 반응한다.
    if msg:
        frame:
            xpos px ypos py padding (27, 15)
            background silk_surface("panel")
            hbox:
                spacing 15
                text MG_NAME[who] font "fonts/Jua-Regular.ttf" size 27 color cream_speaker_color(MG_NAME[who], history=True) yalign 0.5
                text msg style "mg_text" size 27 yalign 0.5

screen mg_offer(game):
    modal True
    zorder 200
    $ info = MG_INFO[game]
    $ host_who = MG_HOST.get(game, (None, None))[0]
    add Solid("#3B0B2299")
    frame:
        at mg_pop
        xalign 0.5 yalign 0.45 xsize 1020 padding (54, 45)
        background silk_surface("panel")
        hbox:
            spacing 33
            if host_who:
                add mg_face_thumb(host_who) yalign 0.0
            vbox:
                spacing 21
                text "미니게임 · " + info[0] style "mg_title"
                text info[2] style "mg_text"
                text "건너뛰어도 이야기는 그대로 이어집니다." style "mg_small"
                hbox:
                    spacing 21 xalign 1.0
                    textbutton "건너뛰기" id "mg_skip" style "mg_button" action Return(False)
                    textbutton "해 보기" id "mg_go" style "mg_accent_button" action Return(True)

# 결과 카드: C 묶음 gui_result_card + 사진 틀·막대 홈·버튼 SVG(custom_gui.rpy의 gx_result_card). 사진 칸에 하트, 두 줄에 결과, 막대에 점수 비율,
# 버튼 두 칸에 최고 기록과 '계속'. 하트 셋이면 결재 도장(approval_stamp.png)을 찍는다.
screen mg_result_card(game, score, top=None, verdict="", face="smile", detail="", line=""):
    $ stars = (3 if verdict == "win" else (2 if verdict == "draw" else 1)) if top is None else mg_stars(score, top)
    $ lines = {3: "완벽해요!", 2: "잘했어요!", 1: "다음엔 더 잘할 수 있어요."}
    $ ratio = (max(0.0, min(1.0, float(score) / top)) if top else stars / 3.0)
    $ fill_w = max(22, int(round(148 * ratio)))
    use mg_frame(MG_INFO[game][0], "결과", game, line, face):
        fixed:
            at mg_pop
            xpos 469 ypos 214 xysize (412, 558)
            add gx_result_card
            hbox:
                xalign 0.5 ypos 190 yanchor 0.5 spacing 6
                for k in range(3):
                    add silk("heart", k < stars, size=(46, 46))
            text lines[stars] font "fonts/Jua-Regular.ttf" size (32 if stars > 1 else 25) color "#2B2F38" xalign 0.5 ypos 314 yanchor 0.5
            text (detail or ("점수 %d / %d" % (score, top))) style "mg_text" size 21 color "#5A606C" xalign 0.5 ypos 350 yanchor 0.5
            add silk("gxbarfill", size=(2 * fill_w, 22)) xpos 60 ypos 383
            add silk("gxthumb", size=(40, 40)) xpos (60 + 2 * fill_w - 20) ypos 374
            text ("최고 %s" % persistent.minigame_best.get(game, "-")) style "mg_small" size 19 color "#5A606C" xpos 127 xanchor 0.5 ypos 475 yanchor 0.5
            button:
                id "mg_result_ok"
                xpos 216 ypos 450 xysize (136, 50) padding (0, 0)
                background None
                hover_background Transform(silk("flat", "#C2416A", 10), alpha=0.18)
                action Return(True)
                alt "계속"
                text "계속" font "fonts/Jua-Regular.ttf" size 26 color "#2B2F38" hover_color "#8E1C3D" align (0.5, 0.5)
            if stars == 3:
                add Transform(gx("approval_stamp"), zoom=0.72, rotate=-12) xpos 290 ypos -64 at mg_pop
    key "dismiss" action Return(True)

# ---------------- 1. 안내판 ----------------

screen mg_sign(rnd=0, tries=0, msg="", face="neutral", stamp=None):
    $ R = SIGN_ROUNDS[rnd]
    $ picked, d = mg_pick, mg_dir
    use mg_frame("안내판 옮기기", "%d / %d판 · %s" % (rnd + 1, len(SIGN_ROUNDS), R["goal"]), "sign", msg, face):
        add silk("flat", "#FFF8F2C8", 20) xpos 39 ypos 156 xysize (1032, 702)
        fixed:
            xpos 60 ypos 177 xysize (990, 660)
            for y, row in enumerate(R["rows"]):
                for x, ch in enumerate(row):
                    $ cx, cy = x * 165, y * 165
                    if ch == "E":
                        frame xpos cx ypos cy xysize (159, 159) background silk("flat", "#3B0B22", 14):
                            text "입구" style "mg_text" color "#FFFDFB" align (0.5, 0.5)
                    elif ch == "B":
                        frame xpos cx ypos cy xysize (159, 159) background silk("flat", "#F2C14E", 14):
                            text "부스" style "mg_text" align (0.5, 0.5)
                    elif ch == "P":
                        frame xpos cx ypos cy xysize (159, 159) background silk("flat", "#9C8C91", 14):
                            text "기둥" style "mg_text" color "#FFFDFB" align (0.5, 0.5)
                    elif ch.isdigit():
                        button xpos cx ypos cy xysize (159, 159) id ("sign_slot_" + ch):
                            background silk("flat", ("#9A2144" if picked == ch else "#FFFFFF"), 14)
                            hover_background silk("flat", "#F6D9DF", 14)
                            action SetVariable("mg_pick", ch)
                            if picked == ch:
                                add mg_arrow(d, 69, "#FFFDFB") align (0.5, 0.5)
                            else:
                                text "자리 " + ch style "mg_text" size 27 color "#6E4553" align (0.5, 0.5)
                    else:
                        add silk("flat", "#E8DCD3", 14) xpos cx ypos cy xysize (159, 159)
        hbox:
            xpos 60 ypos 876 spacing 9
            text "방향" style "mg_text" yalign 0.5
            null width 9
            for dd in SIGN_DIRS:
                button:
                    style "mg_button" xysize (84, 75) id ("sign_dir_" + str(SIGN_DIRS.index(dd)))
                    action SetVariable("mg_dir", dd) selected (d == dd)
                    add mg_arrow(dd, 39, ("#FFFDFB" if d == dd else "#3B0B22")) align (0.5, 0.5)
        hbox:
            xpos 60 ypos 969 spacing 18
            textbutton "여기에 놓기" id "sign_place" style "mg_accent_button" sensitive (picked is not None) action Return(("place", picked, d))
            textbutton "그만하기" id "sign_quit" style "mg_button" action Return(("quit", None, None))
        use mg_stamp(stamp, 555, 507)

label mg_sign_game:
    $ sign_score = 0
    $ rnd = 0
    $ msg = ""
    $ face_now = "neutral"
    $ stamp_now = None
    while rnd < len(SIGN_ROUNDS):
        $ tries = 0
        $ solved = False
        while not solved and tries < 3:
            $ mg_pick, mg_dir = None, "→"
            $ act, slot, d = renpy.call_screen("mg_sign", rnd=rnd, tries=tries, msg=msg, face=face_now, stamp=stamp_now)
            $ stamp_now = None
            if act == "quit":
                $ mg_result = sign_score
                return
            $ R = SIGN_ROUNDS[rnd]
            if (slot, d) == R["answer"]:
                $ solved = True
                $ sign_score += 3 - tries
                $ msg = ["좋아, 바로 거기! 손님들이 줄 서서 들어오겠다.", "딱 맞아! 이제 안내판 감 잡았네?", "역시! 다음 것도 부탁해~"][tries]
                $ face_now = "smile" if tries else "laugh"
                $ stamp_now = "good"
            else:
                $ tries += 1
                $ msg = R["hints"].get(slot, "음... 다른 데 놔 볼까?")
                $ face_now = "serious" if R["hints"].get(slot, "").startswith("자리") else "pout"
                $ stamp_now = "bad"
        if not solved:
            $ msg = "괜찮아, 정답은 자리 %s에 %s 방향이었어. 다음 거 가 보자!" % (R["answer"][0], {"←": "왼쪽", "↑": "위", "→": "오른쪽", "↓": "아래", "↗︎": "오른쪽 위", "↖︎": "왼쪽 위"}[R["answer"][1]])
            $ face_now = "sad"
        $ rnd += 1
    $ mg_record("sign", sign_score)
    $ mg_result = sign_score
    $ renpy.call_screen("mg_result_card", game="sign", score=sign_score, top=3 * len(SIGN_ROUNDS), face=("laugh" if sign_score >= 7 else "smile"), line=("첫날부터 안내 감각 최고! 합격 도장 꾹!" if sign_score >= 7 else "괜찮아, 나도 첫날엔 화살표 거꾸로 붙였어."))
    return

# ---------------- 2. 카드 ----------------

screen mg_card(c, button_id=None, action=None):
    $ bread = c in BREADS
    $ img = "images/minigame/card_" + CARD_ART[c] + ".png"
    button:
        xysize (225, 300)
        id button_id
        background None
        action action
        at mg_card_hover
        fixed:
            xysize (225, 300)
            if renpy.loadable(img):
                add Transform(img, xysize=(225, 300))
            else:
                add Solid("#FBE7C8" if bread else "#DDEFD8")
            add Solid("#E0A84B" if bread else "#8DBF8A") xysize (225, 6) ypos 294
            vbox:
                xalign 0.5 ypos 192 spacing 3
                text c style "mg_text" size 33 xalign 0.5
                text ("짝: " + (PAIRS[c] if bread else [b for b, t in PAIRS.items() if t == c][0])) style "mg_small" size 20 xalign 0.5

transform mg_card_hover:
    on idle:
        ease 0.12 yoffset 0
    on hover:
        ease 0.12 yoffset -15

screen mg_hand(cards, label):
    vbox:
        spacing 9
        text label style "mg_text"
        hbox:
            spacing 9
            for c in cards:
                $ img = "images/minigame/card_" + CARD_ART[c] + ".png"
                fixed:
                    xysize (108, 144)
                    if renpy.loadable(img):
                        add Transform(img, xysize=(108, 144))
                    else:
                        add Solid("#FBE7C8" if c in BREADS else "#DDEFD8")
                        text c style "mg_small" size 18 align (0.5, 0.5)
            for k in range(5 - len(cards)):
                add Solid("#FFFDFB88") xysize (108, 144)

screen mg_cards(g):
    use mg_frame("빵·차 카드게임", "짝 하나 3점 · 세 가지 짝을 모두 모으면 +2 · 각자 다섯 장", "cards", g["log"], g.get("face", "neutral")):
        add silk("flat", "#FFF8F2C8", 20) xpos 39 ypos 156 xysize (1035, 879)
        vbox:
            xpos 66 ypos 174 spacing 18
            use mg_hand(g["rival"], "지현 (%d점)" % cards_score(g["rival"]))
            text "가운데 카드 · 한 장을 고르세요" style "mg_small"
            hbox:
                spacing 21
                for i, c in enumerate(g["market"]):
                    use mg_card(c, "card_market_%d" % i, CardsPick(g, i) if g["turn"] == "me" else None)
            use mg_hand(g["me"], "내 카드 (%d점)" % cards_score(g["me"]))
        hbox:
            xpos 1110 ypos 960 spacing 18
            if g["turn"] == "done":
                textbutton "결과 보기" id "cards_done" style "mg_accent_button" action Return("done")
            textbutton "그만하기" id "cards_quit" style "mg_button" action Return("quit")

label mg_cards_game:
    $ g = cards_new_game()
    $ act = renpy.call_screen("mg_cards", g=g)
    $ me, rival = cards_score(g["me"]), cards_score(g["rival"])
    if act == "quit":
        $ mg_result = None
        return
    $ mg_record("cards", me)
    $ mg_result = (me, rival)
    $ cards_verdict = "win" if me > rival else ("draw" if me == rival else "lose")
    $ renpy.call_screen("mg_result_card", game="cards", score=me, top=None, verdict=cards_verdict, face={"win": "pout", "draw": "serious", "lose": "smile"}[cards_verdict], detail="나 %d점 : 지현 %d점" % (me, rival), line={"win": "...졌네. 다음 판은 진지하게 한다.", "draw": "동점이라. 결론은 다음으로 미루자.", "lose": "내가 이겼네. 다시 붙어 볼래?"}[cards_verdict])
    return

# ---------------- 3. 사진 ----------------

screen mg_photo(spot):
    $ path, target, hint = PHOTO_SPOTS[spot]
    default vf = photo_make_viewfinder(path, mg_cell)
    use mg_frame("기록집 사진", "오늘 남기고 싶은 것: " + hint, "photo"):
        frame:
            xpos 51 ypos 162 padding (9, 9, 9, 9)
            background silk("flat", "#2A1420", 10)
            fixed:
                xysize (PHOTO_W, PHOTO_H)
                add Transform(path, xysize=(PHOTO_W, PHOTO_H))
                add Solid("#000000A0") xysize (PHOTO_W, PHOTO_H)
                button:
                    id "photo_area"
                    xysize (PHOTO_W, PHOTO_H)
                    background None
                    action PhotoJump(vf, 60, 171)
                add vf
        vbox:
            xpos 1545 ypos 180 spacing 21 xsize 330
            text "뷰파인더를 잡고 끌어 앵글을 고르세요. 사진을 누르면 그 자리로 옮겨지고, 방향키로도 움직일 수 있어요." style "mg_small"
            textbutton "찰칵" id "photo_shoot" style "mg_accent_button" text_size 42 action PhotoShoot(vf)
            textbutton "그만하기" id "photo_quit" style "mg_button" action Return(None)
    key "K_LEFT" action PhotoNudge(vf, -60, 0)
    key "K_RIGHT" action PhotoNudge(vf, 60, 0)
    key "K_UP" action PhotoNudge(vf, 0, -45)
    key "K_DOWN" action PhotoNudge(vf, 0, 45)

transform mg_flash:
    alpha 0.9
    linear 0.35 alpha 0.0

screen mg_photo_result(spot, cell, score):
    use mg_frame("기록집 사진", ("좋은 사진!" if score == 3 else ("괜찮은 사진" if score == 2 else "흔들린 한 장도 기록")), "photo"):
        frame:
            at mg_pop
            xalign 0.5 ypos 156 padding (18, 18, 18, 60)
            background Solid("#FFFDFB")
            add Transform(photo_crop(spot, cell), xysize=(1140, 642))
        hbox:
            xalign 0.5 ypos 840 spacing 15
            for k in range(3):
                add silk("heart", k < score, size=(45, 45))
        text ["", "다음엔 " + PHOTO_SPOTS[spot][2] + " 쪽을 노려 보자.", "조금만 옮기면 더 좋았겠다.", "딱 그 장면이다."][score] style "mg_text" xalign 0.5 ypos 900
        textbutton "기록집에 넣기" id "photo_keep" style "mg_accent_button" xalign 0.5 ypos 960 action Return(True)
    add Solid("#FFFFFF") at mg_flash

label mg_photo_game(spot="free"):
    $ mg_cell = (1, 1)
    $ cell = renpy.call_screen("mg_photo", spot=spot)
    if cell is None:
        $ mg_result = None
        return
    $ score = photo_score(spot, cell)
    $ renpy.call_screen("mg_photo_result", spot=spot, cell=cell, score=score)
    $ persistent.album = (persistent.album or []) + [dict(spot=spot, cell=list(cell), score=score)]
    $ mg_record("photo", score)
    $ mg_result = score
    return

# ---------------- 4. 한 줄로 줄이기 ----------------

screen mg_trim(rnd=0, msg="", face="neutral", stamp=None):
    $ off = mg_off
    $ R = TRIM_ROUNDS[rnd]
    $ n = trim_len(R["chips"], off)
    use mg_frame("한 줄로 줄이기", "%d / %d · %s" % (rnd + 1, len(TRIM_ROUNDS), R["brief"]), "trim", msg, face):
        vbox:
            xpos 60 ypos 165 spacing 24 xsize 1230
            text "낱말 조각을 눌러 빼거나 다시 넣으세요." style "mg_small"
            hbox:
                box_wrap True spacing 15 xsize 1230
                for i, c in enumerate(R["chips"]):
                    $ gone = c in off
                    button:
                        id "trim_chip_%d" % i
                        padding (21, 15)
                        background Solid("#EDE6E1" if gone else "#FFFDFB")
                        hover_background Solid("#F6D9DF")
                        action SetVariable("mg_off", (off - {c}) if gone else (off | {c}))
                        text c style "mg_text" color ("#B5A8AC" if gone else "#3B0B22") strikethrough gone
            frame background silk_surface("panel") padding (36, 27) xsize 1230:
                vbox:
                    spacing 12
                    text (trim_text(R["chips"], off) or "...") style "mg_text" size 39
                    hbox:
                        spacing 18
                        frame:
                            xsize 600 ysize 15 padding (0, 0)
                            background Solid("#EDE6E1")
                            add Solid("#B3123F" if n > R["limit"] else "#2F7A3B") xsize max(1, int(600 * min(1.0, float(n) / max(1, len("".join(R["chips"]))))))
                        text "%d / %d자 (띄어쓰기 제외)" % (n, R["limit"]) style "mg_small" color ("#B3123F" if n > R["limit"] else "#2F7A3B") yalign 0.5
            hbox:
                spacing 18
                textbutton "이걸로 보내기" id "trim_submit" style "mg_accent_button" action Return(("submit", off))
                textbutton "그만하기" id "trim_quit" style "mg_button" action Return(("quit", off))
        use mg_stamp(stamp, 675, 495)

label mg_trim_game:
    $ trim_score = 0
    $ rnd = 0
    $ msg = ""
    $ face_now = "neutral"
    $ stamp_now = None
    while rnd < len(TRIM_ROUNDS):
        $ R = TRIM_ROUNDS[rnd]
        $ mg_off = set()
        $ attempts = 0
        $ passed = False
        while not passed:
            $ act, off = renpy.call_screen("mg_trim", rnd=rnd, msg=msg, face=face_now, stamp=stamp_now)
            $ stamp_now = None
            if act == "quit":
                $ mg_result = trim_score
                return
            $ attempts += 1
            $ lost = [k for k in R["keep"] if k in off]
            if lost:
                $ msg = "‘%s’ 빼면 손님이 못 와. 그건 살려 줘." % lost[0]
                $ face_now = "serious"
                $ stamp_now = "bad"
            elif trim_len(R["chips"], off) > R["limit"]:
                $ msg = "아직 길어. 클라이언트가 또 ‘짧게’라고 할걸?"
                $ face_now = "pout"
                $ stamp_now = "bad"
            else:
                $ trim_score += 2 if attempts == 1 else 1
                $ msg = "오, 깔끔하다! 이건 바로 보내도 되겠어~" if attempts == 1 else "좋아, 이 정도면 통과!"
                $ face_now = "laugh" if attempts == 1 else "smile"
                $ stamp_now = "good"
                $ passed = True
        $ rnd += 1
    $ mg_record("trim", trim_score)
    $ mg_result = trim_score
    $ renpy.call_screen("mg_result_card", game="trim", score=trim_score, top=2 * len(TRIM_ROUNDS), face=("laugh" if trim_score >= 3 else "smile"), line=("이 정도면 나 오늘 일찍 퇴근해도 되겠다~" if trim_score >= 3 else "줄이는 게 쓰는 것보다 어렵지? 그래도 잘했어."))
    return

# ---------------- 5. 어디가 달라졌어요? ----------------

screen mg_spot_poster(data, px, clickable=False, found=set()):
    fixed:
        xpos px ypos 180 xysize (585, 645)
        add Solid("#FFFDFB")
        for name, bx, by, bw, bh in SPOT_BLOCKS:
            $ label, color, size = data[name]
            if clickable:
                button:
                    xpos bx ypos by xysize (bw, bh)
                    id "spot_" + name
                    background Solid("#F2C14E55" if name in found else "#00000000")
                    hover_background Solid("#F6D9DF88")
                    action Return(name)
                    text label style "mg_text" font ("fonts/Pretendard-Regular.otf" if name == "arrow" else "fonts/GowunDodum-Regular.ttf") color color size size align (0.5, 0.5) text_align 0.5
            else:
                text label style "mg_text" font ("fonts/Pretendard-Regular.otf" if name == "arrow" else "fonts/GowunDodum-Regular.ttf") color color size size xpos bx + bw // 2 ypos by + bh // 2 xanchor 0.5 yanchor 0.5 text_align 0.5
        if not clickable:
            add Solid("#EDE3DC") xpos 45 ypos 270 xysize (300, 6)

screen mg_spot(found=set(), misses=0, rnd=0, msg="", stamp=None):
    if spot_art_ready():
        $ P = SPOT_PAIRS[rnd]
        use mg_frame("어디가 달라졌어요?", "%d / %d · 오른쪽 수정 시안에서 달라진 곳을 누르세요" % (rnd + 1, len(SPOT_PAIRS)), "spot", host=False):
            hbox:
                xanchor 1.0 xpos 1860 ypos 51 spacing 27
                hbox:
                    spacing 6
                    for k in range(3):
                        add silk("heart", k < len(found), size=(39, 39))
                text "남은 기회 %d" % (3 - misses) style "mg_text" color "#FFF8F2" yalign 0.5
            text "원래 시안" style "mg_small" xpos 210 ypos 162
            text "수정 시안" style "mg_small" xpos 1035 ypos 162
            add ("images/minigame/%s_orig.png" % P["img"]) xpos 210 ypos 198 xysize (675, 750)
            fixed:
                xpos 1035 ypos 198 xysize (675, 750)
                add ("images/minigame/%s_edit.png" % P["img"]) xysize (675, 750)
                for n in range(1, 13):
                    $ g = P["groups"].get(n)
                    button:
                        xpos ((n - 1) % 3) * 225 ypos int(((n - 1) // 3) * 187.5) xysize (225, 188)
                        id "spot_cell_%d" % n
                        background (Solid("#F2C14E66") if g in found else None)
                        hover_background Solid("#F6D9DF55")
                        action Return(g or "miss")
            textbutton "그만하기" id "spot_quit" style "mg_button" xpos 60 ypos 975 action Return("quit")
            use mg_bubble("yujin", msg or MG_HELLO["spot"], 285, 969)
            use mg_stamp(stamp, 1373, 570)
    else:
        use mg_frame("어디가 달라졌어요?", "오른쪽 수정 시안에서 달라진 곳을 누르세요 · 찾은 곳 %d / 3 · 남은 기회 %d" % (len(found), 3 - misses), "spot", host=False):
            text "원래 시안" style "mg_small" xpos 180 ypos 144
            text "수정 시안" style "mg_small" xpos 1080 ypos 144
            use mg_spot_poster(SPOT_ORIG, 180)
            use mg_spot_poster(SPOT_EDIT, 1080, True, found)
            textbutton "그만하기" id "spot_quit" style "mg_button" xpos 60 ypos 975 action Return("quit")
            use mg_bubble("yujin", msg or MG_HELLO["spot"], 285, 969)

label mg_spot_game:
    $ spot_total = 0
    $ rounds = len(SPOT_PAIRS) if spot_art_ready() else 1
    $ rnd = 0
    $ msg = ""
    $ stamp_now = None
    while rnd < rounds:
        $ found = set()
        $ misses = 0
        $ answers = set(SPOT_PAIRS[rnd]["groups"].values()) if spot_art_ready() else SPOT_ANSWERS
        while len(found) < 3 and misses < 3:
            $ pick = renpy.call_screen("mg_spot", found=found, misses=misses, rnd=rnd, msg=msg, stamp=stamp_now)
            $ stamp_now = None
            if pick == "quit":
                $ mg_result = spot_total + len(found)
                return
            if pick in found:
                $ msg = "거긴 아까 찾으셨어요!"
            elif pick in answers:
                $ found = found | {pick}
                $ msg = ["맞아요, 거기예요!", "와, 또 찾으셨네요!", "다 찾으셨어요! 다음 시안으로 가요."][len(found) - 1]
                $ stamp_now = "good"
            else:
                $ misses += 1
                $ msg = "음... 거긴 그대로예요. 다시 한번 비교해 보세요."
                $ stamp_now = "bad"
        $ spot_total += len(found)
        $ rnd += 1
    $ mg_record("spot", spot_total)
    $ mg_result = spot_total
    $ renpy.call_screen("mg_result_card", game="spot", score=spot_total, top=3 * rounds, face=("laugh" if spot_total >= 3 * rounds - 1 else "smile"), line=("다 찾으셨어요? ...저 이거 회의 때 써먹어도 돼요?" if spot_total >= 3 * rounds - 1 else "괜찮아요. 저도 어제 한참 걸렸어요."))
    return

# ---------------- 이야기 속 호출 ----------------

label minigame(game, spot="free"):
    if not mg_should_offer():
        return
    if not renpy.call_screen("mg_offer", game):
        return
    $ mg_result = None
    if game == "photo":
        call mg_photo_game(spot)
    else:
        call expression ("mg_" + game + "_game")
    call minigame_reaction(game)
    return

label minigame_reaction(game):
    if mg_result is None:
        return
    if game == "sign":
        if mg_result >= 7:
            $ award_once("mg_sign", "ria", 2)
            r "[ri('와, 이 감각 뭐야? 다음 현장도 무조건 내 파트너 예약이야. 거절 못 해~', '와, 첫날부터 감각 장난 아닌데요? 다음 현장도 무조건 제 파트너 예약이에요!')]"
        else:
            r "[ri('괜찮아, 나도 첫날엔 화살표 거꾸로 붙였어. 진짜로! 이따 커피 한 잔 마시면서 복습하자~', '괜찮아요, 저도 첫날엔 화살표 거꾸로 붙였어요. 진짜로요!')]"
    elif game == "cards":
        $ me, rival = mg_result
        if me > rival:
            $ award_once("mg_cards", "jihyun", 2)
            j "...졌네. 방금 그 웃음 뭐야, 이겼다고 여유 부리지 마. 다음 판엔 커피 내기 걸고 다시 해."
        elif me == rival:
            j "동점이네. 봐준 거 아니야. 다음 판엔 그 차 카드부터 내가 집을 거야."
        else:
            j "내가 이겼네. 한 점 차이도 아니고. ...뭐, 다음에 한 번 더 기회는 줄게."
    elif game == "photo":
        if mg_result == 3:
            $ _who = cream_focus if cream_focus in ("ria", "jihyun", "yujin", "seoyun") else "ria"
            $ award_once("mg_photo_" + (chapter or ""), _who, 2)
            if _who == "ria":
                r "[ri('헐, 이거 진짜 잘 나왔다! 나 프사 해도 돼? 오늘 저녁 내가 쏠게!', '우와, 진짜 잘 찍으셨어요! 저 이거 프사 해도 돼요?')]"
            elif _who == "jihyun":
                j "...내 표정이 원래 저랬어? 의외로 잘 나왔네. 이따 내 휴대폰으로 보내 줘."
            elif _who == "yujin":
                y "와... 제가 좋아하는 빛 그대로 찍혔어요. 저도 한 장만 보내 주실 수 있어요?"
            elif _who == "seoyun":
                s "어머, 모델이 좋은 건지 찍은 사람이 좋은 건지~ 내 폰에도 보내 줘, 배경화면 후보야."
        else:
            dn "이건 기록집 후보에 넣자. 다음에 같은 자리에서 한 장 더 찍어 보고."
    elif game == "trim":
        if mg_result >= 3:
            $ award_once("mg_trim", "seoyun", 2)
            s "오, 이걸 한 번에? 이러다 나 일자리 뺏기겠네~ 오늘 커피는 내가 살게, 도현 씨."
        else:
            s "줄이는 게 쓰는 것보다 어렵지. 그래서 내가 월급 받는 거야~ 다음엔 같이 줄여 보자."
    elif game == "spot":
        if mg_result >= (5 if spot_art_ready() else 3):
            $ award_once("mg_spot", "yujin", 2)
            y "다 찾으셨어요? 저도 마지막 하나에서 막혔는데… 도현 씨랑 같이 보면 놓칠 게 없겠어요."
        else:
            y "괜찮아요. 저도 어제 찾는 데 한참 걸렸어요. 다른 데를 먼저 보셨네요."
    return

# ---------------- 메인 화면: 미니게임 모음 ----------------

screen minigame_hub():
    tag menu
    use mg_frame("미니게임", "이야기 속 장면을 다시 해 볼 수 있습니다.", "hub", panel=True, close=Return()):
        grid 3 2:
            xpos 60 ypos 174 spacing 27
            for key in ("sign", "cards", "photo", "trim", "spot"):
                $ info = MG_INFO[key]
                $ who = MG_HOST[key][0]
                $ best = persistent.minigame_best.get(key)
                button:
                    id ("hub_" + key)
                    xysize (576, 294) padding (30, 27)
                    background gx_row_frame
                    hover_background silk_surface("hover")
                    action [SetField(persistent, "mg_pending", key), Start("minigame_free")]
                    at mg_card_hover
                    hbox:
                        spacing 24
                        if who:
                            add mg_face_thumb(who)
                        else:
                            add Transform(Crop((320, 180, 640, 360), "images/bg/bg_street.jpg"), xysize=(144, 144))
                        vbox:
                            spacing 9
                            text info[0] font silk_title_font(info[0]) size 39 color "#3B0B22" hover_color "#FFFDFB"
                            text "함께: " + info[1] style "mg_small" hover_color "#F3E7EA"
                            text ("최고 기록 %s" % best if best is not None else "아직 기록 없음") style "mg_small" hover_color "#F3E7EA"
            button:
                id "hub_work_shift"
                xysize (576, 294) padding (30, 27)
                background gx_row_frame
                hover_background silk_surface("hover")
                action Start("work_shift_free")
                at mg_card_hover
                hbox:
                    spacing 24
                    add Transform(Crop((320, 180, 640, 360), "images/bg/bg_office.jpg"), xysize=(144, 144))
                    vbox:
                        spacing 9
                        text "업무 시간" font silk_title_font("업무 시간") size 39 color "#3B0B22" hover_color "#FFFDFB"
                        text "함께: 네 동료" style "mg_small" hover_color "#F3E7EA"
                        text "연습 · 기록과 호감도는 남지 않음" style "mg_small" hover_color "#F3E7EA"
        hbox:
            xpos 60 ypos 840 spacing 24
            textbutton ("이야기 중 미니게임 제안: " + ("켜짐" if persistent.minigames_on else "꺼짐")) id "hub_toggle" style "mg_button" action ToggleField(persistent, "minigames_on")
            textbutton ("이야기 중 업무 시간: " + ("켜짐" if persistent.work_shift_on else "꺼짐")) id "hub_work_toggle" style "mg_button" action ToggleField(persistent, "work_shift_on")
            text "기록집 사진 %d장" % len(persistent.album or []) style "mg_small" yalign 0.5
        textbutton "돌아가기" id "hub_back" style "mg_button" xpos 60 ypos 960 action Return()

label minigame_free:
    $ game = persistent.mg_pending or "sign"
    $ chapter = "미니게임"
    $ location = "미니게임"
    $ cream_focus = None
    if game == "photo":
        call mg_photo_game("free")
    else:
        call expression ("mg_" + game + "_game")
    return
