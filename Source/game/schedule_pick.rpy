# 일정 선택 — 공통 구간에서 세 번(점심 땡땡이, 심야 야근, 금요일 밤 귀가) 누구와 단둘이 붙어 있을지 고른다.
# 고른 사람은 x_sched_<n>에 남고 크리스마스 '마음 점수'에 1점씩 더해진다.
# 고르지 않은 사람 중 한 명이 그날 밤 11시 반, 샤워 직후 침대에서 야릇한 견제 DM을 보낸다.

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
    $ chapter = ["", "C04 · 점심시간의 비밀 밀착", "C05 · 밤 열 시, 불 꺼진 사무실", "C06 · 금요일 밤의 귀가 본능"][slot]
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
        "밤 열 시. 복도 센서등마저 꺼진 사무실에 스탠드 불빛 하나만 켜져 있다. 누구의 자리로 은밀하게 다가갈까."
        menu:
            "강리아의 야근 — 기지개 켜다 빠져나온 블라우스 자락":
                $ remember("x_sched_2", "ria")
            "백지현의 야근 — 단추 풀린 재킷과 지친 눈가":
                $ remember("x_sched_2", "jihyun")
            "차유진의 야근 — 뒤에서 감싸 쥔 태블릿 펜":
                $ remember("x_sched_2", "yujin")
            "한서윤의 야근 — 내 책상 모서리에 걸터앉은 스타킹":
                $ remember("x_sched_2", "seoyun")
    else:
        $ location = "다음 주 금요일 · 밤 아홉 시 로비"
        "금요일 밤 퇴근길. 선선한 밤바람 속에서 오늘 밤 끝까지 바래다주고 싶은 사람은 누구일까."
        menu:
            "강리아와 퇴근 — 어두운 골목 빵집 앞 손깍지":
                $ remember("x_sched_3", "ria")
            "백지현과 퇴근 — 빗방울 떨어지는 정류장 한 우산 아래":
                $ remember("x_sched_3", "jihyun")
            "차유진과 퇴근 — 가로등 꺼진 별표 골목길 밀착":
                $ remember("x_sched_3", "yujin")
            "한서윤과 퇴근 — 만원 지하철 구석, 품 안에 가둔 거리":
                $ remember("x_sched_3", "seoyun")
    $ sched_who = memory["x_sched_%d" % slot]
    call expression ("sched_%s_%d" % (sched_who, slot))
    $ bond_moment(sched_who, 1, SCHED_NAMES[sched_who] + "와 아슬아슬한 체온을 나눴어요.")
    $ sched_other = sched_next_other(sched_who)
    $ location = "그날 밤 열한 시 반 · 침대 위 개인 메시지"
    call expression ("sched_msg_%s_%d" % (sched_other, slot))
    call sched_night_reply(sched_other, slot)
    return

# ── 점심 ──────────────────────────────────────────────
label sched_ria_1:
    $ cream_focus = "ria"
    $ closeup("close")
    "외부 시선을 피해 팝업 행사 차량 뒷좌석에 나란히 올라타 문을 닫았다. 좁은 시트 위에서 리아의 허벅지가 내 다리에 찰싹 붙었다."
    r "[ri('아, 밖에서 시달리다 차 문 닫으니까 살 것 같아~ 자, 아 해 봐!', '차 문 닫으니까 단둘이 숨은 것 같아서 좋네요~ 자, 아 해 봐요!')]"
    "리아가 한 입 베어 문 샌드위치를 내 입가에 바로 들이밀었다. 받아먹는 순간 내 입술이 리아의 엄지손가락 끝을 촉촉하게 스쳤다."
    $ closeup("intimate")
    $ face("ria", "blush")
    r "[ri('히익…! 야, 빵만 먹어야지 손가락을 왜 핥아…!', '히익…! 빵만 드셔야지 제 손가락을 왜…!')]"
    d "[ri('소스가 묻어 있길래 친절하게 닦아 준 건데.', '소스가 묻어 있길래 처리해 드린 건데요.')]"
    r "[ri('…심장 터지는 줄 알았잖아. 좁은 차 안에서 그런 장난 금지야!', '…심장 떨어지는 줄 알았잖아요. 좁은 차 안에서 반칙이에요!')]"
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
    "허기졌는지 지현이 한 입 베어 물다가 입술 끝 옆에 하얀 크림 소스를 조그맣게 묻혔다. 내가 냅킨 대신 엄지손가락을 뻗어 지현의 부드러운 아랫입술 끝을 천천히 닦아 내렸다."
    $ closeup("intimate")
    $ face("jihyun", "blush")
    j "…읏!"
    "촉촉하고 말랑한 입술 감촉이 엄지 끝에 선명하게 남았다. 지현이 숨을 멈춘 채 내 손목을 잡았다."
    d "입가에 묻었길래요. 냅킨이 멀어서."
    j "…말로 해도 됐잖아. …다음부턴 예고하고 손대. 놀라니까."
    $ face("jihyun")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_yujin_1:
    $ cream_focus = "yujin"
    $ closeup("close")
    "사람 발길이 닿지 않는 비상계단 꼭대기 창가. 한 계단 위에 앉아 있던 유진이 나를 보더니 치맛자락을 여미며 바로 아래 칸을 가리켰다."
    y "여긴 저만의 비밀 식당인데… 도현 씨니까 특별히 한 칸 아래 앉으셔도 돼요."
    "한 계단 아래에 앉아 고개를 뒤로 기대자, 내 뒤통수가 자연스럽게 유진의 무릎 바로 앞에 닿았다. 유진이 붉어진 얼굴로 내 머리카락 끝을 손가락으로 조심스레 만지작거렸다."
    $ closeup("intimate")
    $ face("yujin", "blush")
    d "위에서 내려다보니까 어때요? 오늘 크로키 구도 나옵니까?"
    y "…네. 지금 위에서 보니까 셔츠 목선 안쪽이 다 보여서… 밥이 입으로 들어가는지 코로 들어가는지 모르겠어요…"
    $ face("yujin")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_seoyun_1:
    $ cream_focus = "seoyun"
    $ closeup("close")
    "서윤이 데려간 곳은 발이 내려진 다다미 좌식 식당이었다. 상 아래로 다리를 뻗자마자 구두를 벗은 서윤의 매끈한 스타킹 발등이 내 발목 위로 스르르 올라왔다."
    $ silk_sfx("coat_rustle")
    s "쉿, 놀라지 마~ 다리 저려서 좀 올려 둔 거야."
    $ closeup("intimate")
    d "다리 저린 것 치고는 발끝이 점점 위로 올라오시는데요, 선배."
    $ face("seoyun", "smile")
    s "어머, 들켰네? 점심부터 네 표정 흐트러지는 거 보니까 반찬 없어도 밥 한 공기 다 비우겠어~"
    "내가 상 아래로 손을 뻗어 서윤의 발목을 가볍게 움켜쥐자, 서윤이 ‘어라?’ 하며 입술을 살짝 깨물었다."
    $ face("seoyun", "blush")
    s "…건방진 연하네, 진짜. 밥 다 먹을 때까지만 잡아 봐."
    $ face("seoyun")
    $ closeup(None)
    $ cream_focus = None
    return

# ── 야근 ──────────────────────────────────────────────
label sched_ria_2:
    $ cream_focus = "ria"
    $ closeup("close")
    "밤 열 시, 텅 빈 사무실에서 리아가 두 팔을 높이 들어 기지개를 켜고 있었다. 치마 허리에 넣어 입었던 블라우스 자락이 딸려 올라가며 매끈하고 하얀 허리선과 잘록한 배꼽 주변 살결이 아슬아슬하게 드러났다."
    r "[ri('으아아~ 허리 끊어지겠… 헉?! 야!! 언제부터 거기 서 있었어!!', '으아아~ 허리야… 헉?! 도현 씨!! 언제부터 보고 계셨어요!!')]"
    "화들짝 놀라 의자를 뒤로 빼던 리아가 중심을 잃고 기우뚱했다. 내가 순식간에 다가가 리아의 드러난 맨살 허리를 두 손으로 확 감싸 안아 세웠다."
    $ silk_sfx("coat_rustle")
    $ closeup("intimate")
    $ face("ria", "blush")
    r "[ri('흐으읏…!! 마, 맨살이야 거기…! 손 치워… 아니, 잠깐만, 다리 풀려서 놓으면 넘어져…', '흐으읏…!! 거기 블라우스 안쪽 맨살…! 잠깐만요, 다리 힘 풀려서 놓으면 안 돼요…')]"
    d "[ri('허리 진짜 한 줌이네. 늦게까지 혼자 무리하지 말고 이것만 저장하고 나랑 나가자.', '허리 진짜 한 줌이시네요. 이것만 저장하고 저랑 같이 나가요.')]"
    r "[ri('…응. 심장 진정될 때까지만 이대로 십 초만 있다가…', '…네. 심장 진정될 때까지만 십 초만 이대로 잡아 주세요…')]"
    $ face("ria")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_jihyun_2:
    $ cream_focus = "jihyun"
    $ closeup("close")
    "밤 열 시의 팀장 자리. 낮에는 단추 하나 흐트러뜨리지 않던 재킷 앞섶이 풀려 있었고, 지현은 의자에 깊이 기댄 채 눈가를 누르며 모니터를 보고 있었다."
    "스탠드 불빛 아래, 셔츠 윗단추까지 풀린 버건디 셔츠 깃 사이로 하얀 목선이 드러나 있었다."
    d "팀장님, 아직 안 가셨네요. 난방 꺼진 지 한참인데."
    $ face("jihyun", "surprise")
    "지현이 놀라 고개를 들더니 반사적으로 팔짱을 끼며 풀린 셔츠 깃을 살짝 가렸다."
    $ closeup("intimate")
    $ face("jihyun", "blush")
    j "…아무도 없는 줄 알고 단추 좀 풀어 뒀어. 너무 빤히 보지 마."
    "내가 정장 재킷을 벗어 지현의 어깨 위에 툭 덮어 주자, 재킷에 밴 내 체온과 향수에 지현이 깃을 코끝까지 끌어당겼다."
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
    "나는 말없이 유진의 의자 등 뒤로 바짝 붙어 서서, 오른팔을 뻗어 펜을 쥔 유진의 가녀린 손을 뒤에서 완전히 감싸 쥐었다."
    $ face("yujin", "blush")
    y "하으읏…! 도, 도현 씨… 제 등에 도현 씨 가슴이 다 닿았어요…"
    d "힘 빼 봐요. 제가 손목 잡아 드릴 테니까 한 번에 그어 봐요."
    "내 품 안에 완전히 갇힌 유진이 목덜미를 새빨갛게 물들인 채 가쁜 숨을 내쉬며 선을 그었다."
    y "…선보다 제가 먼저 녹을 것 같아요, 도현 씨…"
    $ face("yujin")
    $ closeup(None)
    $ cream_focus = None
    return

label sched_seoyun_2:
    $ cream_focus = "seoyun"
    $ closeup("close")
    "진상 클라이언트와의 심야 통화를 끝낸 서윤이 휴대폰을 책상에 툭 던지더니, 하이힐 소리를 내며 내 자리로 성큼성큼 걸어왔다."
    $ silk_sfx("heels_lobby")
    "그러더니 대뜸 내 책상 모서리에 엉덩이를 걸치고 앉아, 타이트한 스커트 아래로 교차한 허벅지를 내 팔걸이 바로 옆에 밀착시켰다."
    $ closeup("intimate")
    s "하아… 오늘 영업용 미소 다 떨어졌어. 도현아, 누나 지금 기분 좀 풀어 줘야겠는데."
    d "책상 위에서 이러시면 제가 어디에 시선을 둬야 합니까."
    $ face("seoyun", "blush")
    s "보라고 앉은 건데 뭘 시선을 피해~ 자, 얼른 컴퓨터 꺼. 오늘 밤엔 누나 옆에서 술잔 채워 줄 남자가 시급해."
    "책상에서 사뿐히 내려서며 내 뺨을 손등으로 훑고 지나가는 손길이 유난히 뜨거웠다."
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
    "내가 말없이 리아의 찬 손을 잡아 내 코트 주머니 속으로 깊숙이 집어넣고 그 안에서 손가락 사이사이로 깍지를 꼈다."
    $ face("ria", "blush")
    r "[ri('…! 야, 주머니 안에서 깍지까지 끼면 어떡해…!', '…! 주머니 안에서 깍지까지 끼시면 어떡해요…!')]"
    d "[ri('손 시리다며. 역 도착할 때까지만 빌려줄게.', '손 시리다면서요. 역 앞까지만 녹여 드릴게요.')]"
    r "[ri('…거짓말. 역 도착해도 내가 안 놔줄 건데.', '…역 도착해도 제가 안 놔드릴 건데요.')]"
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
    "지현이 먼저 내 허리춤 정장 자락을 잡고 자기 쪽으로 확 끌어당겼다. 비에 젖어 서늘해진 셔츠 너머로 지현의 단단하고 따뜻한 옆가슴이 내 팔뚝에 밀착됐다."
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
    "유진이 알려 준 별표 골목길은 금요일 밤이 되자 인적이 끊겨 연인들의 숨은 산책로 같았다. 맞은편에서 취객이 지나가자 내가 유진의 어깨를 감싸 벽 쪽 안으로 보호하듯 가두었다."
    $ silk_sfx("coat_rustle")
    $ closeup("intimate")
    $ face("yujin", "blush")
    "벽과 내 가슴 사이에 갇힌 유진이 올려다보며 입술을 살짝 벌렸다."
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
    "금요일 밤 만원 지하철 구석. 인파에 밀린 서윤이 아예 내 가슴팍 안으로 쏙 들어와 등을 기대며 고개를 살짝 젖혔다."
    $ closeup("intimate")
    "서윤의 샴푸 향이 턱 바로 아래에서 맴돌았고, 흔들릴 때마다 서윤의 부드러운 엉덩이와 등이 내 하체에 아찔하게 맞닿았다."
    s "…미안, 뒤에서 자꾸 밀어서. 아니, 솔직히 말하면 반쯤은 내가 기대고 싶어서 붙은 거야~"
    d "내릴 역 지날 때까지 제가 뒤에서 안 흔들리게 막아 드릴게요."
    $ face("seoyun", "blush")
    s "후후, 든든하네. 이러다 내릴 역 일부러 지나쳐 버리면 어떡하지?"
    $ face("seoyun")
    $ closeup(None)
    $ cream_focus = None
    return

# ── 그날 밤 11시 반, 고르지 않은 사람의 침대 위 DM ─────────────────
label sched_msg_ria_1:
    call phone_deliver("x_sched_m_ria_1", "ria", ri("오늘 점심에 나 빼고 누구랑 사라졌더라? ㅎㅎ 나 지금 샤워하고 침대에 누웠는데 갑자기 억울해졌어~", "오늘 점심에 저 빼고 누구랑 사라지셨어요? 지금 씻고 누웠는데 갑자기 질투 나려 그래요~"), contact="ria")
    return
label sched_msg_ria_2:
    call phone_deliver("x_sched_m_ria_2", "ria", ri("밤 열 시에 사무실 불 켜져 있던데 누구랑 단둘이 남았던 거야? 나 지금 박스티만 입고 맥주 땄는데 네 생각남", "아까 사무실에 누구랑 단둘이 남으셨어요? 저 지금 씻고 맥주 땄는데 도현 씨 생각나요~"), contact="ria")
    return
label sched_msg_ria_3:
    call phone_deliver("x_sched_m_ria_3", "ria", ri("금요일 밤인데 나 안 바래다주고 어디 갔어!! 침대 뒹굴거리다 괜히 네 톡창만 열어 봄 흥", "금요일 밤인데 저 안 데려다주시고!! 침대에서 뒹굴거리다 괜히 톡 보내 봐요~"), contact="ria")
    return
label sched_msg_jihyun_1:
    call phone_deliver("x_sched_m_jihyun_1", "jihyun", "오늘 점심에 자리 비웠더군. 업무 점검은 아니고\n…씻고 머리 말리다 괜히 생각나서 보냈어", contact="jihyun")
    return
label sched_msg_jihyun_2:
    call phone_deliver("x_sched_m_jihyun_2", "jihyun", "아까 밤늦게까지 다른 자리에 있던 거 봤어\n다음 야근 땐 내 쪽으로 먼저 와. …명령 말고 부탁이야", contact="jihyun")
    return
label sched_msg_jihyun_3:
    call phone_deliver("x_sched_m_jihyun_3", "jihyun", "금요일 밤이라 와인 반 잔 마셨어\n정류장에서 너 못 보고 오니까… 집이 평소보다 좀 조용하네", contact="jihyun")
    return
label sched_msg_yujin_1:
    call phone_deliver("x_sched_m_yujin_1", "yujin", "도현 씨 자꾸 다른 분이랑 나가시는 거 보니까 집중이 안 돼요 ㅠ\n지금 침대에서 도현 씨 손 크로키만 세 장째 그리고 있어요…", contact="yujin")
    return
label sched_msg_yujin_2:
    call phone_deliver("x_sched_m_yujin_2", "yujin", "방금 샤워하고 나왔는데 자꾸 오늘 야근하시던 도현 씨 셔츠 핏만 떠올라요…\n다음엔 제 옆자리에 남아 주세요", contact="yujin")
    return
label sched_msg_yujin_3:
    call phone_deliver("x_sched_m_yujin_3", "yujin", "금요일 밤이라 불 끄고 누웠는데 잠이 안 와요…\n다음 금요일 밤엔 제가 도현 씨 납치해도 돼요?", contact="yujin")
    return
label sched_msg_seoyun_1:
    call phone_deliver("x_sched_m_seoyun_1", "seoyun", "오늘 점심에 다른 여자랑 빠져나가던데~?\n누나 지금 슬립 차림으로 와인 땄는데 벌점 주러 갈까 보다 ㅋㅋ", contact="seoyun")
    return
label sched_msg_seoyun_2:
    call phone_deliver("x_sched_m_seoyun_2", "seoyun", "야근할 거면 누나를 불렀어야지~\n침대에 혼자 누워 있으니까 네가 더 괘씸하네 ㅎㅎ", contact="seoyun")
    return
label sched_msg_seoyun_3:
    call phone_deliver("x_sched_m_seoyun_3", "seoyun", "금요일 밤에 누나 혼자 재우는 거야?\n방금 목욕하고 나왔는데 옆자리가 너무 비어 있네~", contact="seoyun")
    return

label sched_night_reply(other, slot):
    if renpy.is_in_test() and not getattr(store, "dopamine_choices_in_test", False):
        return
    $ phone_active_contact = other
    $ phone_context = "sched_night_%d" % slot
    # 두 번째 답장(tease/warm)은 그날 받은 메시지(slot)에 맞춰 문구가 달라진다.
    if other == "ria":
        $ _tease = [
            ("샤워하고 누워서 내 생각 중이라니 위험한데?", ri("샤워하고 누워서 내 생각 중이라니, 지금 당장 보러 가야 되나?", "씻고 누워서 제 생각 중이라니 지금 당장 가야 하나요?")),
            ("박스티 차림으로 내 생각 중이라니 위험한데?", ri("박스티에 맥주라니, 지금 당장 한 캔 들고 보러 가야 되나?", "박스티에 맥주라니, 지금 당장 한 캔 들고 가야 하나요?")),
            ("침대에서 내 톡창만 보고 있었다니 위험한데?", ri("침대에서 내 톡창만 열어 봤다니, 지금 당장 보러 가야 되나?", "침대에서 제 톡창만 보셨다니 지금 당장 가야 하나요?")),
        ][slot - 1]
        call screen office_phone(replies=[("next", "다음번엔 밤새 안 보내 줄 테니까 각오해."), ("tease", _tease[0])])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", ri("다음번엔 내가 먼저 채갈 거야. 밤늦게까지 안 보내 줄 테니까 각오해.", "다음엔 제가 먼저 데려갈 거예요. 늦게까지 안 보내 드릴 겁니다."), contact="ria")
            call phone_deliver("x_sched_r_h_%d" % slot, "ria", ri("헉… 그 말 캡처했다?! 무르기 없기야… 심장 뛰어서 못 자겠잖아!!", "헉… 캡처했어요!! 지금 심장 뛰어서 못 자겠잖아요!"), contact="ria", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", _tease[1], contact="ria")
            call phone_deliver("x_sched_r_h_%d" % slot, "ria", ri("야!! 지금 오면 나 노브… 아니 아무것도 아냐!! 빨리 자기나 해!!", "지, 지금 오시면 큰일 나요!! 얼른 주무세요!!"), contact="ria", important=True)
    elif other == "jihyun":
        $ _warm = [
            ("씻고 나와서 제 생각부터 하셨다니 설레는데요.", "씻고 나오자마자 제 생각부터 하셨다니, 오늘 밤 잠 다 잤네요.", "…머리 말리다 손이 미끄러진 거니까 너무 기고만장하지 마. …꿈에서 보든가."),
            ("명령 말고 부탁이라는 말이 더 설레는데요.", "팀장님이 부탁이라고 하시니까, 오늘 밤 잠 다 잤네요.", "…부탁이라고 한 건 잊어. 아니, 잊지는 마. …잘 자."),
            ("집이 조용하다니, 제가 떠들러 가도 됩니까?", "와인 반 잔에 제 생각부터 하셨다니, 오늘 밤 잠 다 잤네요.", "…와인 기운에 실수한 거니까 너무 기고만장하지 마. …꿈에서 보든가."),
        ][slot - 1]
        call screen office_phone(replies=[("next", "다음엔 팀장님 방 문 잠그고 제가 독차지할게요."), ("warm", _warm[0])])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "다음번엔 제가 팀장님 옆자리 독차지하겠습니다. 다른 사람 안 끼게요.", contact="jihyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "jihyun", "…말만 그러지 말고 진짜 와. 자리 비워 둘 테니까. 잘 자.", contact="jihyun", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", _warm[1], contact="jihyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "jihyun", _warm[2], contact="jihyun", important=True)
    elif other == "yujin":
        $ _warm = [
            ("침대에서 제 손만 그리고 계신 거 아니죠?", "손만 세 장째라니, 설마 다음 장은 손 말고 다른 데 그리시려는 건 아니죠?", "어, 어떻게 아셨어요?! 방금 딱 손목에서 팔뚝으로 넘어가던 참인데… 비밀이에요!!"),
            ("샤워하고 나와서 제 셔츠 핏 생각하신 거예요?", "침대에 누워서 설마 제 셔츠 벗긴 그림 그리고 계신 건 아니죠?", "어, 어떻게 아셨어요?! 방금 딱 단추 세 개째 풀고 있었는데… 비밀이에요!!"),
            ("불 끄고 누워서 제 생각 하신 거 아니죠?", "불 끄고 누워서 설마 저 납치할 계획 세우고 계신 건 아니죠?", "어, 어떻게 아셨어요?! 방금 딱 납치 코스 세 번째 골목까지 짰는데… 비밀이에요!!"),
        ][slot - 1]
        call screen office_phone(replies=[("next", "다음엔 상상으로 안 그리게 밤새 옆에 있어 줄게요."), ("warm", _warm[0])])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "다음번엔 상상 말고 직접 보고 그리게 단둘이 늦게까지 있어요.", contact="yujin")
            call phone_deliver("x_sched_r_h_%d" % slot, "yujin", "흐아앙… 그런 말 밤에 하시면 저 진짜 이불 뒤집어써요… 약속이에요…!", contact="yujin", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", _warm[1], contact="yujin")
            call phone_deliver("x_sched_r_h_%d" % slot, "yujin", _warm[2], contact="yujin", important=True)
    else:
        $ _tease = [
            ("슬립 차림 인증샷 없으면 안 믿을 건데요.", "슬립 차림이라는 건 직접 제 눈으로 보기 전엔 못 믿겠는데요.", "사진으로 보내 주긴 아깝지~ 직접 벗겨 볼 날까지 참아 봐, 연하남 ♡"),
            ("괘씸한 연하남한테 벌이라도 주시게요?", "그렇게 괘씸하면 다음 야근 땐 선배가 직접 감시하러 오시든가요.", "어머, 감시만 하고 끝날 것 같아? 다음 야근은 각오해, 연하남 ♡"),
            ("목욕하고 나온 인증샷 없으면 안 믿을 건데요.", "목욕하고 나왔다는 건 직접 제 눈으로 보기 전엔 못 믿겠는데요.", "사진으로 보내 주긴 아깝지~ 직접 확인할 날까지 참아 봐, 연하남 ♡"),
        ][slot - 1]
        call screen office_phone(replies=[("next", "혼자 있는 그 옆자리, 다음번엔 제가 채우러 갈게요."), ("tease", _tease[0])])
        $ remember("x_sched_reply_%d" % slot, _return)
        if _return == "next":
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", "혼자 있는 그 옆자리, 조만간 제가 직접 채우러 가겠습니다.", contact="seoyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "seoyun", "어머… 말만 들어도 와인이 확 도네. 빈말이면 안 봐준다, 도현아~", contact="seoyun", important=True)
        else:
            call phone_deliver("x_sched_r_d_%d" % slot, "dohyun", _tease[1], contact="seoyun")
            call phone_deliver("x_sched_r_h_%d" % slot, "seoyun", _tease[2], contact="seoyun", important=True)
    $ bond_moment(other, 1, SCHED_NAMES[other] + "와의 심야 비밀 톡으로 텐션이 달아올랐다")
    $ phone_context = None
    return
