# 일정 선택 — 공통 구간에서 세 번(점심 땡땡이, 심야 야근, 금요일 밤 귀가) 누구와 단둘이 붙어 있을지 고른다.
# 고른 사람은 x_sched_<n>에 남고 크리스마스 '마음 점수'에 1점씩 더해진다.
# 고르지 않은 사람 중 한 명이 그날 밤 11시 반, 살짝 질투 섞인 견제 DM을 보낸다.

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
    $ chapter = ["", "C04 · 점심시간의 작은 탈출", "C05 · 밤 열 시, 불 꺼진 사무실", "C06 · 금요일 밤의 귀가 본능"][slot]
    if slot == 1:
        $ location = "그 주 목요일 · 점심시간 사무실"
        "점심시간. 다들 우르르 빠져나간 틈을 타, 단둘이 빠져나갈 상대를 고를 시간이다."
        menu:
            "강리아와 점심 — 행사 차량 뒷좌석에서 단둘이":
                $ remember("x_sched_1", "ria")
            "백지현과 점심 — 블라인드 내린 팀장 회의실에서":
                $ remember("x_sched_1", "jihyun")
            "차유진과 점심 — 아무도 안 오는 비상계단 창가에서":
                $ remember("x_sched_1", "yujin")
            "한서윤과 점심 — 커튼 쳐진 뒷골목 다다미 식당에서":
                $ remember("x_sched_1", "seoyun")
    elif slot == 2:
        $ location = "다음 주 화요일 · 밤 열 시의 불 꺼진 사무실"
        "밤 열 시. 복도 센서등마저 꺼진 사무실에 스탠드 불빛 하나만 켜져 있다. 누구의 자리로 먼저 가 볼까."
        menu:
            "강리아의 야근 — 기지개 켜다 기우뚱한 의자":
                $ remember("x_sched_2", "ria")
            "백지현의 야근 — 의자에 걸린 재킷과 지친 눈가":
                $ remember("x_sched_2", "jihyun")
            "차유진의 야근 — 자꾸 떨리는 태블릿 펜 선":
                $ remember("x_sched_2", "yujin")
            "한서윤의 야근 — 영업용 미소가 떨어진 밤":
                $ remember("x_sched_2", "seoyun")
    else:
        $ location = "다음 주 금요일 · 밤 아홉 시 로비"
        "금요일 밤 퇴근길. 선선한 밤바람 속에서 오늘 밤 끝까지 바래다주고 싶은 사람은 누구일까."
        menu:
            "강리아와 퇴근 — 어두운 골목 빵집 앞 시린 손":
                $ remember("x_sched_3", "ria")
            "백지현과 퇴근 — 빗방울 떨어지는 정류장 한 우산 아래":
                $ remember("x_sched_3", "jihyun")
            "차유진과 퇴근 — 가로등 꺼진 별표 골목길":
                $ remember("x_sched_3", "yujin")
            "한서윤과 퇴근 — 만원 지하철 구석, 한 뼘의 거리":
                $ remember("x_sched_3", "seoyun")
    $ sched_who = memory["x_sched_%d" % slot]
    call expression ("sched_%s_%d" % (sched_who, slot))
    $ bond_moment(sched_who, 1, SCHED_NAMES[sched_who] + "와 단둘이 시간을 보냈어요.")
    $ sched_other = sched_next_other(sched_who)
    $ location = "그날 밤 열한 시 반 · 개인 메시지"
    call expression ("sched_msg_%s_%d" % (sched_other, slot))
    call sched_night_reply(sched_other, slot)
    return

# ── 점심 ──────────────────────────────────────────────
label sched_ria_1:
    $ cream_focus = "ria"
    $ closeup("close")
    "외부 시선을 피해 팝업 행사 차량 뒷좌석에 나란히 올라타 문을 닫았다. 좁은 시트라 어깨가 자꾸 부딪혔다."
    r "[ri('아, 밖에서 시달리다 차 문 닫으니까 살 것 같아~ 자, 아 해 봐!', '차 문 닫으니까 단둘이 숨은 것 같아서 좋네요~ 자, 아 해 봐요!')]"
    "리아가 샌드위치 반쪽을 내 입가에 바로 들이밀었다. 얼떨결에 받아먹자, 리아가 자기가 방금 무슨 짓을 했는지 깨닫고 굳었다."
    $ closeup("intimate")
    $ face("ria", "blush")
    r "[ri('…어? 나 방금 너한테 아 해 준 거야? 회사 차 안에서?!', '…어? 저 방금 아 해 드린 거예요? 회사 차 안에서요?!')]"
    d "[ri('응. 맛있네.', '네. 맛있네요.')]"
    r "[ri('…방금 건 없던 일로 해! 좁은 차 안에서 이러는 거 반칙이야!', '…방금 건 없던 일이에요! 좁은 차 안에서 반칙이에요!')]"
    $ face("ria")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_jihyun_1:
    $ cream_focus = "jihyun"
    $ closeup("close")
    "블라인드를 내린 소회의실에 커피와 파니니를 들고 들어가자, 지현이 안쪽에서 문을 잠그며 작게 한숨을 돌렸다."
    $ silk_sfx("door_lock")
    j "…십오 분만 아무도 안 들어오게 잠가 둘게. 밖에서는 팀장이 밥 먹는 모습까지 보고 싶어 하진 않을 테니까."
    "지현은 파니니를 한 입 베어 물고 한참 말이 없었다. 그러다 벽시계를 보고 작게 웃었다."
    j "팀장 되고 나서 점심을 앉아서 먹은 거, 이번 달 처음이야."
    d "그럼 다음 달 몫까지 오늘 천천히 드세요. 문은 잠겨 있으니까요."
    $ closeup("intimate")
    $ face("jihyun", "blush")
    j "…그런 말 하지 마. 잠긴 문 얘기는 이상하게 들려."
    d "아, 그런 뜻은…"
    j "알아. 그래서 더 이상하게 들리는 거야. …밖에 나가면 다시 팀장이야. 지금은 그냥 먹어."
    $ face("jihyun")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_yujin_1:
    $ cream_focus = "yujin"
    $ closeup("close")
    "사람 발길이 닿지 않는 비상계단 꼭대기 창가. 한 계단 위에 앉아 있던 유진이 나를 보더니 치맛자락을 여미며 바로 아래 칸을 가리켰다."
    y "여긴 저만의 비밀 식당인데… 도현 씨니까 특별히 한 칸 아래 앉으셔도 돼요."
    "한 계단 아래에 앉아 고개를 뒤로 기대자, 유진이 내 머리에 붙은 먼지를 떼어 주려다 손을 멈칫했다."
    $ closeup("intimate")
    $ face("yujin", "blush")
    d "위에서 내려다보니까 어때요? 오늘 크로키 구도 나옵니까?"
    y "…네. 위에서 보니까 정수리 가마가 두 개시네요… 이거 그려도 돼요? 아무도 못 보는 구도잖아요."
    $ face("yujin")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_seoyun_1:
    $ cream_focus = "seoyun"
    $ closeup("close")
    "서윤이 데려간 곳은 발이 내려진 다다미 좌식 식당이었다. 자리에 앉자마자 서윤이 자기 계란말이 하나를 내 밥그릇 위에 슬쩍 옮겨 놓았다."
    $ silk_sfx("coat_rustle")
    s "쉿, 놀라지 마~ 누나 거 하나 준 거야. 신입은 많이 먹어야지."
    $ closeup("intimate")
    d "선배, 이거 방금 안 좋아하는 반찬 처리하신 거죠?"
    $ face("seoyun", "smile")
    s "어머, 들켰네? 점심부터 네 표정 구경하니까 반찬 없어도 밥 한 공기 다 비우겠어~"
    "내가 내 접시의 새우튀김 하나를 서윤 앞으로 옮기자, 서윤이 ‘어라?’ 하며 눈을 깜빡였다."
    $ face("seoyun", "blush")
    s "…건방진 연하네, 진짜. 받은 건 바로 갚는 타입이야?"
    $ face("seoyun")
    $ closeup(None)
    $ cream_focus = None
    return

# ── 야근 ──────────────────────────────────────────────
label sched_ria_2:
    $ cream_focus = "ria"
    $ closeup("close")
    "밤 열 시, 텅 빈 사무실에서 리아가 두 팔을 높이 들어 기지개를 켜며 앓는 소리를 내고 있었다."
    r "[ri('으아아~ 허리 끊어지겠… 헉?! 야!! 언제부터 거기 서 있었어!!', '으아아~ 허리야… 헉?! 도현 씨!! 언제부터 보고 계셨어요!!')]"
    "화들짝 놀라 의자를 뒤로 빼던 리아가 중심을 잃고 기우뚱했다. 내가 순식간에 다가가 의자 등받이와 리아의 팔을 붙잡아 세웠다."
    $ silk_sfx("coat_rustle")
    $ closeup("intimate")
    $ face("ria", "blush")
    r "[ri('으악…! 고, 고마워… 아니, 언제부터 보고 있었냐고! 내 앓는 소리 다 들었어?!', '으악…! 고, 고마워요… 아니, 언제부터 보고 계셨냐고요! 제 앓는 소리 다 들으셨어요?!')]"
    d "[ri('허리 끊어지겠다는 소리부터 다 들었어. 늦게까지 혼자 무리하지 말고 이것만 저장하고 나랑 나가자.', '허리야 소리부터 다 들었어요. 늦게까지 무리하지 말고 이것만 저장하고 저랑 같이 나가요.')]"
    r "[ri('…응. 근데 잠깐만, 심장 진정될 때까지 십 초만 팔 잡고 있어 줘…', '…네. 근데 심장 진정될 때까지 십 초만 팔 잡아 주세요…')]"
    $ face("ria")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_jihyun_2:
    $ cream_focus = "jihyun"
    $ closeup("close")
    "밤 열 시의 팀장 자리. 낮에는 단추 하나 흐트러뜨리지 않던 재킷을 의자에 걸어 두고, 지현은 의자에 깊이 기댄 채 눈가를 누르며 모니터를 보고 있었다."
    d "팀장님, 아직 안 가셨네요. 난방 꺼진 지 한참인데."
    $ face("jihyun", "surprise")
    "지현이 놀라 고개를 들더니 반사적으로 자세를 고쳐 앉았다."
    $ closeup("intimate")
    $ face("jihyun", "blush")
    j "…아무도 없는 줄 알고 늘어져 있었어. 너무 빤히 보지 마."
    "내가 정장 재킷을 벗어 지현의 어깨 위에 툭 덮어 주자, 지현이 깃을 붙잡은 채 잠깐 굳었다."
    j "…네 냄새 나네, 이거. 딱 십 분만 덮고 있다가 같이 내려갈게."
    $ face("jihyun")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_yujin_2:
    $ cream_focus = "yujin"
    $ closeup("close")
    "어두운 디자인 구역에 스탠드 하나만 켜 둔 채 유진이 태블릿 펜을 쥐고 손목을 주무르고 있었다."
    y "아, 도현 씨… 선이 자꾸 떨려서 스무 번이나 지웠어요…"
    $ silk_sfx("coat_rustle")
    $ closeup("intimate")
    "나는 유진의 의자 옆에 쪼그려 앉아, 펜을 쥔 유진의 손목 아래에 내 손바닥을 받쳐 주었다."
    $ face("yujin", "blush")
    y "앗…! 도, 도현 씨… 손목 받쳐 주시는 거예요…?"
    d "힘 빼 봐요. 제가 손목 잡아 드릴 테니까 한 번에 그어 봐요."
    "유진이 귀까지 새빨개진 채 숨을 참고 선을 하나 그었다. 이번엔 한 번도 떨리지 않았다."
    y "…됐다. 근데 이 선, 반은 도현 씨가 그은 거라 지우기 아까워요…"
    $ face("yujin")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_seoyun_2:
    $ cream_focus = "seoyun"
    $ closeup("close")
    "진상 클라이언트와의 심야 통화를 끝낸 서윤이 휴대폰을 책상에 툭 던지더니, 하이힐 소리를 내며 내 자리로 성큼성큼 걸어왔다."
    $ silk_sfx("heels_lobby")
    "그러더니 대뜸 내 책상 모서리에 기대 서서 팔짱을 꼈다."
    $ closeup("intimate")
    s "하아… 오늘 영업용 미소 다 떨어졌어. 도현아, 누나 지금 기분 좀 풀어 줘야겠는데."
    d "뭘 해 드리면 됩니까. 커피, 초콜릿, 아니면 클라이언트 흉 같이 보기?"
    $ face("seoyun", "smile")
    s "셋 다. 순서대로~ …농담이야. 그렇게 물어봐 주는 걸로 반은 풀렸어."
    "서윤이 책상에서 몸을 떼며 내 어깨를 손등으로 톡 치고 지나갔다. 웃는 얼굴인데 눈가는 조금 지쳐 보였다."
    $ face("seoyun")
    $ closeup(None)
    $ cream_focus = None
    return

# ── 퇴근길 ──────────────────────────────────────────────
label sched_ria_3:
    $ cream_focus = "ria"
    $ closeup("close")
    $ silk_sfx("bread_bag")
    "금요일 밤 뒷골목 베이커리에서 갓 구운 소금빵 봉투를 들고나오자, 가로등 없는 어두운 골목길이 이어졌다."
    r "[ri('금요일 밤이라 커플들 다 손잡고 다니네… 괜히 손 시리게.', '금요일 밤이라 다들 붙어 다니네요… 괜히 손 시리게요.')]"
    $ silk_sfx("coat_rustle")
    $ closeup("intimate")
    "내가 주머니에서 핫팩을 꺼내 리아의 찬 손에 쥐여 주었다."
    $ face("ria", "blush")
    r "[ri('…! 야, 이거 언제부터 갖고 다녔어…!', '…! 이거 언제부터 갖고 다니셨어요…!')]"
    d "[ri('손 시리다며. 역 도착할 때까지만 빌려줄게.', '손 시리다면서요. 역 앞까지만 녹여 드릴게요.')]"
    r "[ri('…역 도착해도 안 돌려줄 건데. 이거 이제 내 거야.', '…역 도착해도 안 돌려드릴 건데요. 이제 제 거예요.')]"
    $ face("ria")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_jihyun_3:
    $ cream_focus = "jihyun"
    $ closeup("close")
    $ silk_sfx("umbrella_open")
    "퇴근길 정류장에 갑자기 가을 소나기가 쏟아졌다. 우산이 없던 지현 쪽으로 내 우산을 씌우자 자연스레 한쪽 어깨가 젖을 만큼 거리가 좁혀졌다."
    $ closeup("intimate")
    j "이러면 네 어깨 다 젖잖아. …이리 더 붙어."
    $ silk_sfx("coat_rustle")
    "지현이 먼저 내 소매를 잡고 자기 쪽으로 끌어당겼다. 우산 하나 아래라 어깨가 맞닿았다."
    $ face("jihyun", "blush")
    d "팀장님이 먼저 당기신 겁니다."
    j "…비 피하는 중이야. 버스 올 때까지 토 달지 마."
    $ face("jihyun")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_yujin_3:
    $ cream_focus = "yujin"
    $ closeup("close")
    "유진이 알려 준 별표 골목길은 금요일 밤이 되자 인적이 끊겨 연인들의 숨은 산책로 같았다. 맞은편에서 취객이 지나가자 내가 유진을 벽 쪽으로 비켜 세우고 그 앞을 막아 섰다."
    $ silk_sfx("coat_rustle")
    $ closeup("intimate")
    $ face("yujin", "blush")
    "벽과 나 사이에 선 유진이 나를 올려다보며 눈을 깜빡였다."
    y "도현 씨… 취객분 벌써 지나가셨는데… 아직 안 비켜 주시는 거죠…?"
    d "골목이 너무 어두워서요. 오 초만 더 확인하고 비켜 드릴게요."
    y "…일 분 더 확인하셔도… 저 아무 말 안 할게요."
    $ face("yujin")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_seoyun_3:
    $ cream_focus = "seoyun"
    $ closeup("close")
    $ silk_sfx("paperback_turn")
    "금요일 밤 만원 지하철 구석. 인파에 밀린 서윤이 내 바로 앞으로 밀려와 등을 돌린 채 섰다."
    $ closeup("intimate")
    "서윤의 샴푸 향이 턱 바로 아래에서 맴돌았다. 열차가 흔들릴 때마다 나는 손잡이를 잡은 팔로 서윤 쪽 공간을 지켰다."
    s "…미안, 뒤에서 자꾸 밀어서. 아니, 솔직히 말하면 반쯤은 내가 기대고 싶어서 붙은 거야~"
    d "내릴 역 지날 때까지 제가 뒤에서 안 흔들리게 막아 드릴게요."
    $ face("seoyun", "blush")
    s "후후, 든든하네. 이러다 내릴 역 일부러 지나쳐 버리면 어떡하지?"
    $ face("seoyun")
    $ closeup(None)
    $ cream_focus = None
    return

# ── 그날 밤 11시 반, 고르지 않은 사람의 DM ─────────────────
label sched_msg_ria_1:
    call phone_deliver("x_sched_m_ria_1", "ria", ri("오늘 점심에 나 빼고 누구랑 사라졌더라? ㅎㅎ 자려고 누웠는데 갑자기 억울해졌어~", "오늘 점심에 저 빼고 누구랑 사라지셨어요? 자려고 누웠는데 갑자기 질투 나려 그래요~"), contact="ria")
    return
label sched_msg_ria_2:
    call phone_deliver("x_sched_m_ria_2", "ria", ri("밤 열 시에 사무실 불 켜져 있던데 누구랑 단둘이 남았던 거야? 나 지금 맥주 한 캔 땄는데 네 생각남", "아까 사무실에 누구랑 단둘이 남으셨어요? 저 지금 맥주 땄는데 도현 씨 생각나요~"), contact="ria")
    return
label sched_msg_ria_3:
    call phone_deliver("x_sched_m_ria_3", "ria", ri("금요일 밤인데 나 안 바래다주고 어디 갔어!! 집에서 뒹굴거리다 괜히 네 톡창만 열어 봄 흥", "금요일 밤인데 저 안 데려다주시고!! 집에서 뒹굴거리다 괜히 톡 보내 봐요~"), contact="ria")
    return
label sched_msg_jihyun_1:
    call phone_deliver("x_sched_m_jihyun_1", "jihyun", "오늘 점심에 자리 비웠더군. 업무 점검은 아니고\n…퇴근하고 괜히 생각나서 보냈어", contact="jihyun")
    return
label sched_msg_jihyun_2:
    call phone_deliver("x_sched_m_jihyun_2", "jihyun", "아까 밤늦게까지 다른 자리에 있던 거 봤어\n다음 야근 땐 내 쪽으로 먼저 와. …명령 말고 부탁이야", contact="jihyun")
    return
label sched_msg_jihyun_3:
    call phone_deliver("x_sched_m_jihyun_3", "jihyun", "금요일 밤이라 와인 반 잔 마셨어\n정류장에서 너 못 보고 오니까… 집이 평소보다 좀 조용하네", contact="jihyun")
    return
label sched_msg_yujin_1:
    call phone_deliver("x_sched_m_yujin_1", "yujin", "도현 씨 자꾸 다른 분이랑 나가시는 거 보니까 집중이 안 돼요 ㅠ\n지금 도현 씨 손 크로키만 세 장째 그리고 있어요…", contact="yujin")
    return
label sched_msg_yujin_2:
    call phone_deliver("x_sched_m_yujin_2", "yujin", "집에 왔는데 자꾸 오늘 야근하시던 도현 씨 뒷모습만 떠올라요…\n다음엔 제 옆자리에 남아 주세요", contact="yujin")
    return
label sched_msg_yujin_3:
    call phone_deliver("x_sched_m_yujin_3", "yujin", "금요일 밤이라 불 끄고 누웠는데 잠이 안 와요…\n다음 금요일 밤엔 제가 도현 씨 납치해도 돼요?", contact="yujin")
    return
label sched_msg_seoyun_1:
    call phone_deliver("x_sched_m_seoyun_1", "seoyun", "오늘 점심에 다른 여자랑 빠져나가던데~?\n누나 지금 혼자 와인 땄는데 벌점 주러 갈까 보다 ㅋㅋ", contact="seoyun")
    return
label sched_msg_seoyun_2:
    call phone_deliver("x_sched_m_seoyun_2", "seoyun", "야근할 거면 누나를 불렀어야지~\n집에 혼자 있으니까 네가 더 괘씸하네 ㅎㅎ", contact="seoyun")
    return
label sched_msg_seoyun_3:
    call phone_deliver("x_sched_m_seoyun_3", "seoyun", "금요일 밤에 누나 혼자 집에 보내는 거야?\n와인 잔이 하나 남는 밤이네~", contact="seoyun")
    return

label sched_night_reply(other, slot):
    if renpy.is_in_test() and not getattr(store, "dopamine_choices_in_test", False):
        return
    $ phone_active_contact = other
    $ phone_context = "sched_night_%d" % slot
    # 두 번째 답장(tease/warm)은 그날 받은 메시지(slot)에 맞춰 문구가 달라진다.
    if other == "ria":
        $ _tease = [
            ("자려다 억울해졌다니 귀여운데?", ri("자려다 말고 억울해졌다니, 내일 점심은 너랑 먹어야겠다.", "자려다 말고 억울해지셨다니, 내일 점심은 리아 씨랑 먹어야겠네요.")),
            ("맥주 마시면서 내 생각 중이라니 귀여운데?", ri("혼자 맥주라니, 다음엔 나도 한 캔 들고 갈게.", "혼자 맥주라니, 다음엔 저도 한 캔 들고 갈게요.")),
            ("내 톡창만 열어 봤다니 귀여운데?", ri("톡창만 열어 봤다니, 다음 금요일엔 내가 먼저 데려다줄게.", "톡창만 여셨다니, 다음 금요일엔 제가 먼저 데려다드릴게요.")),
        ][slot - 1]
        call screen office_phone(replies=[("next", "다음번엔 내가 먼저 너부터 챙길게."), ("tease", _tease[0])])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", ri("다음번엔 내가 먼저 너부터 챙길게. 점심도, 퇴근길도.", "다음엔 제가 먼저 리아 씨부터 챙길게요. 점심도, 퇴근길도요."), contact="ria")
            call phone_deliver("x_sched_r_h_%d" % slot, "ria", ri("헉… 그 말 캡처했다?! 무르기 없기야… 심장 뛰어서 못 자겠잖아!!", "헉… 캡처했어요!! 지금 심장 뛰어서 못 자겠잖아요!"), contact="ria", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", _tease[1], contact="ria")
            call phone_deliver("x_sched_r_h_%d" % slot, "ria", ri("야!! 그런 말 밤에 하는 거 반칙이야!! 빨리 자기나 해!!", "그, 그런 말 밤에 하시는 거 반칙이에요!! 얼른 주무세요!!"), contact="ria", important=True)
    elif other == "jihyun":
        $ _warm = [
            ("퇴근하고 제 생각부터 하셨다니 설레는데요.", "퇴근하자마자 제 생각부터 하셨다니, 오늘 밤 잠 다 잤네요.", "…손이 미끄러진 거니까 너무 기고만장하지 마. …잘 자."),
            ("명령 말고 부탁이라는 말이 더 설레는데요.", "팀장님이 부탁이라고 하시니까, 오늘 밤 잠 다 잤네요.", "…부탁이라고 한 건 잊어. 아니, 잊지는 마. …잘 자."),
            ("집이 조용하다니, 제가 떠들러 가도 됩니까?", "와인 반 잔에 제 생각부터 하셨다니, 오늘 밤 잠 다 잤네요.", "…와인 기운에 실수한 거니까 너무 기고만장하지 마. …잘 자."),
        ][slot - 1]
        call screen office_phone(replies=[("next", "다음 야근 땐 제가 팀장님 옆자리부터 맡을게요."), ("warm", _warm[0])])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "다음번엔 제가 팀장님 옆자리 독차지하겠습니다. 다른 사람 안 끼게요.", contact="jihyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "jihyun", "…말만 그러지 말고 진짜 와. 자리 비워 둘 테니까. 잘 자.", contact="jihyun", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", _warm[1], contact="jihyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "jihyun", _warm[2], contact="jihyun", important=True)
    elif other == "yujin":
        $ _warm = [
            ("제 손만 그리고 계신 거 아니죠?", "손만 세 장째라니, 다음 장은 제 얼굴도 그려 주시는 거죠?", "어, 어떻게 아셨어요?! 방금 딱 옆얼굴 선 하나 그어 봤는데… 비밀이에요!!"),
            ("제 뒷모습 그리고 계신 거예요?", "설마 지금 제 뒷모습 그리고 계신 건 아니죠?", "어, 어떻게 아셨어요?! 방금 딱 어깨선까지 그렸는데… 비밀이에요!!"),
            ("불 끄고 누워서 제 생각 하신 거 아니죠?", "불 끄고 누워서 설마 저 납치할 계획 세우고 계신 건 아니죠?", "어, 어떻게 아셨어요?! 방금 딱 납치 코스 세 번째 골목까지 짰는데… 비밀이에요!!"),
        ][slot - 1]
        call screen office_phone(replies=[("next", "다음엔 상상 말고 앞에서 그리게 해 줄게요."), ("warm", _warm[0])])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "다음번엔 상상 말고 제 앞에서 그려요. 모델 서 드릴게요.", contact="yujin")
            call phone_deliver("x_sched_r_h_%d" % slot, "yujin", "흐아앙… 그런 말 밤에 하시면 저 진짜 이불 뒤집어써요… 약속이에요…!", contact="yujin", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", _warm[1], contact="yujin")
            call phone_deliver("x_sched_r_h_%d" % slot, "yujin", _warm[2], contact="yujin", important=True)
    else:
        $ _tease = [
            ("혼자 와인 인증샷 없으면 안 믿을 건데요.", "혼자 와인이라는 건 직접 보기 전엔 못 믿겠는데요.", "사진으로 보내 주긴 아깝지~ 언제 한번 같이 마실 날까지 참아 봐, 연하남 ♡"),
            ("괘씸한 연하남한테 벌이라도 주시게요?", "그렇게 괘씸하면 다음 야근 땐 선배가 직접 감시하러 오시든가요.", "어머, 감시하러 가면 커피는 네가 사는 거다? 다음 야근은 각오해, 연하남 ♡"),
            ("남는 와인 잔은 제가 맡을까요?", "그 남는 잔, 언제 한번 말고 날짜 주시면 제가 채울게요.", "어머, 날짜까지 달래~ 그건 누나가 좀 생각해 볼게, 연하남 ♡"),
        ][slot - 1]
        call screen office_phone(replies=[("next", "다음 야근 땐 제가 선배 커피부터 챙길게요."), ("tease", _tease[0])])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "다음 야근 땐 제가 선배 커피부터 챙기겠습니다. 클라이언트 흉도 같이 봐 드리고요.", contact="seoyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "seoyun", "어머… 말만 들어도 기분이 좀 풀리네. 빈말이면 안 봐준다, 도현아~", contact="seoyun", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", _tease[1], contact="seoyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "seoyun", _tease[2], contact="seoyun", important=True)
    $ bond_moment(other, 1, SCHED_NAMES[other] + "와 늦은 밤 톡을 주고받았다")
    $ phone_context = None
    return
