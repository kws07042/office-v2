# 일정 선택 — 공통 구간에서 세 번(C04 뒤 점심, C05 뒤 야근, C06 뒤 퇴근길) 누구와 보낼지 고른다.
# 고른 사람은 x_sched_<n>에 남고, 크리스마스 '마음 점수'에 1점씩 더해진다. 기존 호감도는 건드리지 않는다.
# 고르지 않은 사람 중 한 명이 그날 밤 짧은 메시지를 보낸다.

init python:
    SCHED_ORDER = ("ria", "jihyun", "yujin", "seoyun")
    SCHED_NAMES = {"ria": "리아", "jihyun": "지현", "yujin": "유진", "seoyun": "서윤"}

    def sched_count(who):
        mem = renpy.store.memory
        return sum(1 for n in (1, 2, 3) if mem.get("x_sched_%d" % n) == who)

    def sched_most():
        counts = [(sched_count(w), w) for w in SCHED_ORDER]
        best = max(counts)
        if best[0] < 2:
            return None
        return best[1]

    def sched_next_other(who):
        i = SCHED_ORDER.index(who)
        return SCHED_ORDER[(i + 1) % 4]

label schedule_pick(slot):
    $ chapter = ["", "C04 · 점심, 누구와", "C05 · 야근, 누구와", "C06 · 퇴근길, 누구와"][slot]
    if slot == 1:
        $ location = "그 주 목요일 · 점심시간"
        "점심시간. 사무실이 반쯤 비었다. 오늘은 누구와 밥을 먹을까."
        menu:
            "강리아와 점심 — 현장 벤치에서 김밥":
                $ remember("x_sched_1", "ria")
            "백지현과 점심 — 모니터 앞 샌드위치":
                $ remember("x_sched_1", "jihyun")
            "차유진과 점심 — 계단참 창가":
                $ remember("x_sched_1", "yujin")
            "한서윤과 점심 — 서윤이 고른 식당":
                $ remember("x_sched_1", "seoyun")
    elif slot == 2:
        $ location = "다음 주 화요일 · 밤 아홉 시의 사무실"
        "밤 아홉 시. 불 꺼진 자리 사이로 아직 켜진 모니터가 몇 개 남아 있었다. 누구 쪽으로 가 볼까."
        menu:
            "강리아의 야근 — 현장 지도 다시 그리기":
                $ remember("x_sched_2", "ria")
            "백지현의 야근 — 마지막까지 켜진 스탠드":
                $ remember("x_sched_2", "jihyun")
            "차유진의 야근 — 같은 아이콘 스무 번":
                $ remember("x_sched_2", "yujin")
            "한서윤의 야근 — 늦은 클라이언트 전화":
                $ remember("x_sched_2", "seoyun")
    else:
        $ location = "다음 주 금요일 · 퇴근길"
        "금요일 퇴근길. 엘리베이터 앞에 네 사람이 다 있었다. 누구와 같은 방향으로 걸을까."
        menu:
            "강리아와 퇴근 — 빵집 앞에서 느려지는 걸음":
                $ remember("x_sched_3", "ria")
            "백지현과 퇴근 — 같은 버스 정류장":
                $ remember("x_sched_3", "jihyun")
            "차유진과 퇴근 — 별표 친 골목으로":
                $ remember("x_sched_3", "yujin")
            "한서윤과 퇴근 — 같은 칸 지하철":
                $ remember("x_sched_3", "seoyun")
    $ sched_who = memory["x_sched_%d" % slot]
    call expression ("sched_%s_%d" % (sched_who, slot))
    $ bond_moment(sched_who, 1, SCHED_NAMES[sched_who] + "와 함께한 시간이 마음에 남았어요.")
    $ sched_other = sched_next_other(sched_who)
    $ location = "그날 밤 · 개인 메시지"
    call expression ("sched_msg_%s_%d" % (sched_other, slot))
    call sched_night_reply(sched_other, slot)
    return

# ── 점심 ──────────────────────────────────────────────
label sched_ria_1:
    $ cream_focus = "ria"
    "리아는 팝업 현장 뒤편 벤치에 앉아 편의점 김밥을 두 줄 뜯었다. 하나를 도현 쪽으로 밀었다."
    r "[ri('현장 점심은 오 분이야. 행사 시작하면 그것도 없어~', '현장 점심은 오 분이에요. 행사 시작하면 그것도 없어요~')]"
    d "[ri('오 분 안에 먹는 법도 있어?', '오 분 안에 먹는 법도 있어요?')]"
    r "[ri('있지! 꼬리부터 먹고, 말은 나중에.', '있죠! 꼬리부터 먹고, 말은 나중에요.')]"
    "리아는 정말로 말없이 먹었다. 김밥을 다 먹고 나서야 휴대폰을 봤는데, 화면을 보는 얼굴이 잠깐 웃지 않았다."
    "도현과 눈이 마주치자 리아가 반사적으로 휴대폰을 주머니에 찔러 넣으며 평소처럼 웃었다."
    r "[ri('왜 그렇게 쳐다봐~ 김밥 하나 더 줄까?', '왜 그렇게 쳐다보세요~ 김밥 하나 더 드릴까요?')]"
    dn "김밥은 됐다고 고개를 저었다. 무슨 연락이었냐고 물어보기엔, 아직 거기까지 들어가도 되는 사이인지 모르겠다."
    $ cream_focus = None
    return

label sched_jihyun_1:
    $ cream_focus = "jihyun"
    "지현은 자리에서 샌드위치를 한 손에 들고 다른 손으로 자료를 넘기고 있었다. 도현이 커피 두 잔을 들고 갔다."
    d "팀장님, 점심시간에도 일하세요?"
    j "점심시간은 오후 회의 준비 시간이야."
    d "자료는 식사하고 봐도 되지 않아요? 커피 가져왔는데 아직 뜨거워요."
    "지현이 도현을 봤다가, 시계를 봤다가, 모니터 전원을 껐다."
    j "십 분. 정확히."
    "십 분 동안 지현은 샌드위치를 천천히 먹었다. 도현이 오는 길에 본 고양이 얘기를 하자, 끝까지 들었다."
    j "십 분이 생각보다 기네."
    "지현은 정확히 십 분 뒤에 모니터를 켰다. 다만 켜기 전에, 커피를 한 모금 더 마셨다."
    dn "다음엔 샌드위치도 같이 사 올까. 커피는 오늘이랑 같은 걸로."
    $ cream_focus = None
    return

label sched_yujin_1:
    $ cream_focus = "yujin"
    "유진은 계단참 창가에 혼자 앉아 도시락을 먹고 있었다. 도현이 계단을 내려오는 소리에 어깨가 움찔했다."
    y "아, 도현 씨... 여기 아무도 안 오는 데라서요."
    d "방해되면 갈게요."
    y "아뇨! ...앉으세요. 대신 말 안 해도 돼요. 저 밥 먹을 땐 말을 잘 못 해서요."
    "둘은 정말로 말없이 밥을 먹었다. 창으로 들어온 빛이 계단 세 칸을 건너 유진의 도시락통 뚜껑에 닿았다."
    "유진이 젓가락으로 그 빛을 가리켰다. 도현도 젓가락을 내려놓고 유진이 가리킨 곳을 봤다."
    y "...열두 시 반엔 여기가 제일 밝아요. 아무한테도 안 알려 줬는데."
    dn "내일도 열두 시 반이면 저기까지 햇빛이 들까. 내일 또 와도 되냐고 묻고 싶었다."
    $ cream_focus = None
    return

label sched_seoyun_1:
    $ cream_focus = "seoyun"
    "서윤은 회사 뒷골목의 작은 백반집으로 도현을 데려갔다. 메뉴판도 보지 않고 두 사람 몫을 시켰다."
    s "여기 제육이 맛있어. 싫으면 지금 말해~ 아니면 영원히 침묵하고."
    d "제육 좋아해요."
    s "알아. 얼굴에 쓰여 있어. 고기 좋아하는 얼굴."
    "밥이 나오는 동안 서윤이 턱을 괴고 물었다."
    s "도현 씨는 이 회사 왜 왔어? 진짜 이유."
    $ silk_sfx("phone_desk")
    "도현이 대답하려는데 서윤의 휴대폰이 울렸다. 서윤은 화면도 보지 않고 휴대폰을 뒤집었다."
    s "...아니다. 그 대답도 아껴 둬. 질문은 하나씩만 쓰는 거야."
    dn "대답하다 말았는데 제육이 나왔다. 다음에 물으면 이번엔 바로 말해야지."
    $ cream_focus = None
    return

# ── 야근 ──────────────────────────────────────────────
label sched_ria_2:
    $ cream_focus = "ria"
    "리아는 행사장 동선도를 처음부터 다시 그리고 있었다. 책상 위에 구겨 놓은 종이가 세 장이었다."
    r "[ri('어? 아직 안 갔어? 나 이거 금방 끝나~', '어? 아직 안 가셨어요? 저 이거 금방 끝나요~')]"
    d "[ri('세 장째인데 금방이야?', '세 장째인데 금방이에요?')]"
    $ silk_sfx("pen_down")
    "리아가 펜을 내려놓았다. 웃으려다 말고, 한숨을 쉬었다."
    r "[ri('...나 원래 늦게까지 안 남는 척해. 사람들이 보면 리아는 힘든 것도 재밌게 하는 줄 아니까.', '...저 원래 늦게까지 안 남는 척해요. 사람들이 보면 리아는 힘든 것도 재밌게 하는 줄 아니까요.')]"
    d "[ri('오늘은 내가 봤으니까 그 척 안 해도 돼.', '오늘은 제가 봤으니까 그 척 안 하셔도 돼요.')]"
    "도현이 자를 들고 입구 쪽 선을 잡아 주었다. 네 번째 종이는 한 번에 끝났다."
    dn "세 장이나 다시 그릴 동안 한 번도 불러 주지 않았다. 다음엔 퇴근 전에 먼저 가 봐야지."
    $ cream_focus = None
    return

label sched_jihyun_2:
    $ cream_focus = "jihyun"
    "층 전체에 지현의 스탠드 하나만 켜져 있었다. 지현은 도현을 보고 미간을 좁혔다."
    j "왜 안 갔어."
    d "팀장님이 안 가셔서요."
    j "그건 이유가 아니야. 이왕 남았으면 이거 숫자 맞는지 봐 줘. 세 번 봐서 눈에 안 들어와."
    "도현이 숫자를 맞추는 동안 지현은 다음 장을 넘겼다. 열 시가 되자 지현이 노트북을 닫았다."
    j "가. 내일 늦으면 안 돼."
    d "팀장님은요?"
    j "나도 가. 네가 숫자 봐 줘서 오늘은 일찍 끝났어. 고마워."
    "엘리베이터 앞에서 지현이 덧붙였다. ‘혼자였으면 그 장만 또 보고 있었겠다.’"
    dn "지하철 앱을 켜서 시계를 봤다. 밤 열 시. 이 사람 사전에 '일찍'은 도대체 몇 시부터일까."
    $ cream_focus = None
    return

label sched_yujin_2:
    $ cream_focus = "yujin"
    "유진의 모니터에는 같은 화살표 아이콘이 스무 개 나란히 있었다. 선의 두께와 끝의 각도가 조금씩 달랐다."
    y "어느 게 제일 잘 보여요? 솔직하게요. 저는 이제 다 똑같아 보여요."
    "도현이 한참 들여다보다가 일곱 번째를 가리켰다."
    d "이거요. 멀리서 봐도 방향이 먼저 보여요."
    "유진이 눈을 크게 떴다. 그러고는 책상 서랍에서 포스트잇을 꺼냈다. '7'이라고 적혀 있었다."
    y "...저도 일곱 번째였어요. 근데 확신이 없어서 열세 개를 더 그렸어요."
    d "그럼 처음 고른 게 맞았던 거네요."
    y "네. 저도 멀리서 봤을 때 저 끝이 제일 잘 보였어요."
    dn "유진 씨는 남은 열아홉 개를 숨겼다. 일곱 번째 표시는 그대로 뒀다."
    $ cream_focus = None
    return

label sched_seoyun_2:
    $ cream_focus = "seoyun"
    "회의실 유리벽 너머로 서윤이 통화하고 있었다. 밝고 부드러운 목소리였다. 통화가 끝나자 그 목소리가 같이 꺼졌다."
    "서윤은 의자에 기대 천장을 봤다. 도현이 탕비실에서 따뜻한 차를 들고 들어갔다."
    s "...봤어?"
    d "통화요? 목소리 엄청 친절하시던데요."
    s "그거 내 영업용 목소리야. 하루에 세 시간까지만 나와. 오늘은 네 시간 썼어~"
    "서윤이 차를 받아 두 손으로 감쌌다. 농담은 했지만 손끝이 차가웠다."
    s "오늘 본 거 비밀. 서윤 씨는 늘 여유로운 사람이어야 하거든."
    d "비밀로 할게요. 대신 네 시간 쓴 날은 차 갖다 드릴게요."
    dn "차부터 갖다 드릴걸. 문밖에서 들을 땐 목소리만 듣고 통화 잘 끝난 줄 알았다."
    $ cream_focus = None
    return

# ── 퇴근길 ────────────────────────────────────────────
label sched_ria_3:
    $ cream_focus = "ria"
    "리아는 걸음이 빨랐다. 도현이 반 발짝 늦게 따라가다가, 빵집 앞에서 리아의 걸음이 갑자기 느려졌다."
    r "[ri('여기 다섯 시 반에 소금빵 나와. 지금 딱 냄새 나는 시간!', '여기 다섯 시 반에 소금빵 나와요. 지금 딱 냄새 나는 시간이에요!')]"
    d "[ri('그래서 퇴근 시간 맞춰 나왔구나.', '그래서 퇴근 시간 맞춰 나오셨구나.')]"
    r "[ri('들켰네~ 근데 혼자 오면 좀 웃겨. 빵 냄새 맡고 그냥 가는 사람 같잖아.', '들켰네요~ 근데 혼자 오면 좀 웃겨요. 빵 냄새 맡고 그냥 가는 사람 같잖아요.')]"
    $ silk_sfx("bread_bag")
    "둘은 빵을 하나씩 사서 걸으며 먹었다. 리아는 역 앞에서 손을 크게 흔들었다."
    r "[ri('같이 걸으니까 퇴근길이 짧다! 다음에도 빵 나오는 시간에 맞춰 나와~', '같이 걸으니까 퇴근길이 짧아요! 다음에도 빵 나오는 시간에 맞춰 나오세요~')]"
    dn "다섯 시 반. 빵 나오는 시간 말고도, 내일 한 번 더 걸을 핑계가 생겼다."
    $ cream_focus = None
    return

label sched_jihyun_3:
    $ cream_focus = "jihyun"
    "버스 정류장에서 지현과 마주쳤다. 같은 노선이라는 건 처음 알았다. 지현은 휴대폰으로 내일 일정을 보고 있었다."
    d "내일은 뭐 하세요?"
    j "아홉 시 회의, 열한 시 검토, 두 시 클라이언트, 네 시..."
    d "아니요, 퇴근하고요."
    "지현의 손가락이 화면 위에서 멈췄다. 일정표의 저녁 칸은 비어 있었다."
    j "아직 안 정했어."
    "버스가 왔다. 지현은 먼저 타면서 작게 덧붙였다."
    j "안 정한 칸, 처음 들켰네."
    dn "나도 서둘러 버스에 올라탔다. 그 빈칸에 내 이름 하나 적어 넣어도 되냐는 말은, 조금만 더 아껴 두기로 했다."
    $ cream_focus = None
    return

label sched_yujin_3:
    $ cream_focus = "yujin"
    "유진은 큰길 대신 좁은 골목으로 꺾었다. 첫날 지도에 별표를 쳐 두었던 그 골목이었다."
    y "여기요. 첫날 말씀드린 데. ...진짜 와 보셨어요?"
    d "보고서 올렸잖아요. 오후 다섯 시에 담벼락 그림자가 고양이 모양이 되는 거."
    "유진이 걸음을 멈췄다. 담벼락에는 정말로 고양이 모양 그림자가 드리워져 있었다."
    y "...그거 저 혼자만 아는 줄 알았어요. 보고서로 읽을 때도 놀랐는데, 진짜 시간 맞춰 와 보신 줄은 몰랐어요."
    "골목을 빠져나와 역 앞에서, 유진이 처음으로 먼저 손을 흔들었다. 아주 작게."
    dn "유진 씨가 먼저 손을 흔들었다. 이미 뒤돌아 가던 중이라, 나도 인사를 한 번 더 했다."
    $ cream_focus = None
    return

label sched_seoyun_3:
    $ cream_focus = "seoyun"
    "퇴근 지하철에서 서윤과 같은 칸에 탔다. 서윤은 손잡이를 잡은 채 문고본을 펼쳤다."
    "도현이 옆에서 무심코 같은 페이지를 읽었다. 서윤이 페이지를 넘기려다 멈췄다."
    s "다 읽었어?"
    d "아, 죄송해요. 아직요."
    s "그럼 기다려 줄게. 같이 읽는 사람 있으면 다 읽고 넘기는 게 예의야~"
    $ silk_sfx("paperback_turn")
    "도현이 마지막 줄을 읽고 고개를 끄덕이자 서윤이 페이지를 넘겼다. 그렇게 세 정거장을 같이 읽었다."
    "서윤은 내릴 역 하나 전에서 책을 덮었다."
    s "나 여기서 내려서 걸을래. 다음 장은 아껴 두자. 다음에 또 같은 칸 타면."
    dn "책갈피 대신 영수증을 끼워 두는 손이 익숙해 보였다. 다음 퇴근길엔 나도 일부러 이 칸을 타야겠다."
    $ cream_focus = None
    return

# ── 그날 밤, 고르지 않은 사람의 메시지 ─────────────────
label sched_msg_ria_1:
    call phone_deliver("x_sched_m_ria_1", "ria", ri("오늘 점심 누구랑 먹었어? 나 현장에서 김밥 혼자 두 줄 먹었어. 하나 남길 걸 그랬다~", "오늘 점심 누구랑 드셨어요? 저 현장에서 김밥 혼자 두 줄 먹었어요. 하나 남길 걸 그랬다~"), contact="ria")
    return
label sched_msg_ria_2:
    call phone_deliver("x_sched_m_ria_2", "ria", ri("아까 사무실에 불 켜져 있던데 너였어? 다음엔 나도 불러. 야근은 둘이 하면 반만 힘들어!", "아까 사무실에 불 켜져 있던데 도현 씨였어요? 다음엔 저도 불러요. 야근은 둘이 하면 반만 힘들어요!"), contact="ria")
    return
label sched_msg_ria_3:
    call phone_deliver("x_sched_m_ria_3", "ria", ri("오늘 빵집 앞 지나갔는데 너 없더라. 소금빵 하나 남았었는데~", "오늘 빵집 앞 지나갔는데 도현 씨 없더라고요. 소금빵 하나 남았었는데요~"), contact="ria")
    return
label sched_msg_jihyun_1:
    call phone_deliver("x_sched_m_jihyun_1", "jihyun", "점심 먹었어? 업무 확인 아니고\n오늘 내 자리 앞이 좀 조용해서", contact="jihyun")
    return
label sched_msg_jihyun_2:
    call phone_deliver("x_sched_m_jihyun_2", "jihyun", "늦게까지 남은 거 봤어\n다음엔 나한테 먼저 말해. 일을 나눠 주든 집에 보내든 할 테니까", contact="jihyun")
    return
label sched_msg_jihyun_3:
    call phone_deliver("x_sched_m_jihyun_3", "jihyun", "정류장에서 네 버스 번호 봤어. 같은 노선이더라\n...그냥 그렇다고", contact="jihyun")
    return
label sched_msg_yujin_1:
    call phone_deliver("x_sched_m_yujin_1", "yujin", "오늘 계단참에 빛 엄청 좋았어요!!\n...그냥 알려 드리고 싶어서요", contact="yujin")
    return
label sched_msg_yujin_2:
    call phone_deliver("x_sched_m_yujin_2", "yujin", "아이콘 스무 개 그렸는데 아무도 안 골라 줘서 그냥 다 저장했어요 ㅠ\n내일 하나만 골라 주실래요?", contact="yujin")
    return
label sched_msg_yujin_3:
    call phone_deliver("x_sched_m_yujin_3", "yujin", "별표 골목 오늘도 지나왔어요. 고양이 그림자 나왔어요!\n다음엔 같이 봐요", contact="yujin")
    return
label sched_msg_seoyun_1:
    call phone_deliver("x_sched_m_seoyun_1", "seoyun", "오늘 제육 먹으러 갔는데 혼자라 반찬 남음 ㅋㅋ\n다음엔 데려가야지~", contact="seoyun")
    return
label sched_msg_seoyun_2:
    call phone_deliver("x_sched_m_seoyun_2", "seoyun", "오늘 영업용 목소리 네 시간 씀\n차 사 줄 사람 구함. 농담 반 ㅋㅋ", contact="seoyun")
    return
label sched_msg_seoyun_3:
    call phone_deliver("x_sched_m_seoyun_3", "seoyun", "지하철에서 책 읽는데 아무도 같이 안 읽어 주더라\n너무 빨리 넘겨 버렸어~", contact="seoyun")
    return

label sched_night_reply(other, slot):
    if renpy.is_in_test() and not getattr(store, "dopamine_choices_in_test", False):
        return
    $ phone_active_contact = other
    $ phone_context = "sched_night_%d" % slot
    if other == "ria":
        call screen office_phone(replies=[("next", "다음엔 내가 먼저 부를게!"), ("tease", "나 없으니까 심심했구나?")])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", ri("다음엔 내가 먼저 부를게. 자리 비워 둬!", "다음엔 제가 먼저 부를게요!"), contact="ria")
            call phone_deliver("x_sched_r_h_%d" % slot, "ria", ri("약속했다? 캡처해 뒀어~ 내일 봐!", "약속했어요? 캡처해 뒀어요~ 내일 봬요!"), contact="ria", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", ri("나 없으니까 좀 심심했구나?", "저 없으니까 좀 심심하셨군요?"), contact="ria")
            call phone_deliver("x_sched_r_h_%d" % slot, "ria", ri("뭐래!! ...조금. 아주 조금이야! 잘 자~", "뭐래요!! ...조금요. 아주 조금이에요!"), contact="ria", important=True)
    elif other == "jihyun":
        call screen office_phone(replies=[("next", "내일은 팀장님 쪽으로 먼저 갈게요."), ("warm", "먼저 챙겨 주셔서 기분 좋네요.")])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "내일은 제가 팀장님 쪽으로 먼저 갈게요.", contact="jihyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "jihyun", "...일정 비워 둘 필요까진 없고. 그래도 오면 커피는 사 줄게. 잘 자", contact="jihyun", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "업무 아닌 걸로 먼저 연락 주시니까 기분 좋은데요.", contact="jihyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "jihyun", "의미 부여하지 마. ...늦었으니까 얼른 쉬어", contact="jihyun", important=True)
    elif other == "yujin":
        call screen office_phone(replies=[("next", "내일 꼭 같이 봐요!"), ("warm", "알려 주셔서 지금 상상해 봤어요.")])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "내일은 꼭 제가 먼저 보러 갈게요!", contact="yujin")
            call phone_deliver("x_sched_r_h_%d" % slot, "yujin", "네!! 저 그럼 내일 조금 일찍 정리해 둘게요 :) 안녕히 주무세요!", contact="yujin", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "메시지 읽자마자 어떤 장면인지 바로 떠올랐어요. 알려 줘서 고마워요.", contact="yujin")
            call phone_deliver("x_sched_r_h_%d" % slot, "yujin", "다행이다… 보낼까 말까 세 번 고민했거든요 ㅎㅎ 내일 봬요!", contact="yujin", important=True)
    else:
        call screen office_phone(replies=[("next", "다음 번엔 제가 그 자리 예약할게요."), ("tease", "농담 반 말고 진심 반으로 들을게요.")])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "다음 번엔 그 옆자리 제가 예약할게요.", contact="seoyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "seoyun", "오, 예약금 대신 내일 커피 한 잔으로 받을게~ 잘 자", contact="seoyun", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "농담 반 말고 진심 반 쪽으로 들어도 되죠?", contact="seoyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "seoyun", "…눈치 빠른 건 여전하네. 내일 회사에서 봐~", contact="seoyun", important=True)
    $ phone_context = None
    return
