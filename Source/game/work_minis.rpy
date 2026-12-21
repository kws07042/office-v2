# 사내 업무 핑계 밀착 미니장면 6종 + 퇴근 직전 비밀 밀회 코다.
# 기존의 지루한 표 빈칸·회의록 정리를 3분 컷 초고속 업무 처리 + 테이블 밑/비품실/엘리베이터 사내 스릴로 전면 개편.
# 모든 라벨, progression 노드, remember 키 계약은 100% 보존한다.

default work_style = None

init python:
    WORK_MINI_IDS = {
        "verify": ("W_VERIFY01", "W_VERIFY02"),
        "coordinate": ("W_COORD01", "W_COORD02"),
        "try": ("W_TEST01", "W_TEST02"),
    }

    def work_mini_id(style, stage):
        if style not in WORK_MINI_IDS or stage not in (1, 2):
            return None
        return WORK_MINI_IDS[style][stage - 1]

label work_mini_first:
    $ progression_enter("work_mini_first")
    $ progression_checkpoint("work_mini_first")
    if work_style not in WORK_MINI_IDS:
        $ work_style = c07_method if c07_method in WORK_MINI_IDS else None
    if work_style is None or memory.get("work_stage_1"):
        $ progression_note_ending()
        return
    call work_shift(1)
    if work_style == "verify":
        call work_verify01
    elif work_style == "coordinate":
        call work_coord01
    else:
        call work_test01
    $ remember("work_stage_1", work_mini_id(work_style, 1))
    call work_mini_coda(1)
    $ progression_note_ending()
    return

label work_mini_second:
    $ progression_enter("work_mini_second")
    $ progression_checkpoint("work_mini_second")
    if work_style not in WORK_MINI_IDS:
        $ work_style = c07_method if c07_method in WORK_MINI_IDS else None
    if work_style is None or memory.get("work_stage_2"):
        $ progression_note_ending()
        return
    call work_shift(2)
    if work_style == "verify":
        call work_verify02
    elif work_style == "coordinate":
        call work_coord02
    else:
        call work_test02
    $ remember("work_stage_2", work_mini_id(work_style, 2))
    call work_mini_coda(2)
    $ progression_note_ending()
    return

label work_mini_coda(stage):
    $ progression_enter("work_mini_coda")
    $ progression_checkpoint("work_mini_coda")
    if active_route == "colleague" or active_route not in affinity:
        $ progression_note_ending()
        return
    if stage == 1:
        $ location = "같은 날 퇴근 직전 · 잠긴 문서 보관실 안"
        $ silk_sfx("coat_rustle")
        "회의가 끝나자마자 바인더를 넣는 척하며 둘만 좁은 문서 보관실 선반 사이로 들어섰다."
        $ closeup("intimate")
        if active_route == "ria":
            $ face("ria", "blush")
            r "[ri('야… 회의 내내 네가 쳐다보니까 얼굴 화끈거려서 혼났잖아! 내가 찜한 금요일 밤, 기대해도 되지?', '회의 내내 쳐다보시니까 심장 뛰어서 혼났잖아요! 제가 찜한 금요일 밤, 기대해도 되죠?')]"
            d "[ri('기대해도 돼. 그날은 쉽게 집에 안 보낼 거거든.', '기대하셔도 됩니다. 그날 밤엔 쉽게 안 보내 드릴 거거든요.')]"
            r "[ri('…말만 그러지 말고 그날 제대로 보여 줘~', '…말씀만 그러지 말고 그날 제대로 보여 주세요~')]"
            $ face("ria")
        elif active_route == "jihyun":
            $ face("jihyun", "blush")
            j "…여기서 너무 붙지 마. 유리문 밖으로 실루엣 비쳐."
            d "그럼 회사 밖에서 뵐 땐 실루엣 안 비치는 데로 모시겠습니다."
            j "…한마디를 안 지네. 장소는 내가 정해서 부를 거야. 그때까진 얌전히 있어."
            $ face("jihyun")
        elif active_route == "yujin":
            $ face("yujin", "blush")
            y "회의 중에 책상 밑으로 무릎 닿았던 거… 일부러 안 피하신 거 맞죠?"
            d "유진 씨가 먼저 안 피하길래요. 이어서 할 얘기는 회사 밖에서 단둘이 할까요?"
            y "…네! 저 그날까지 심호흡하고 있을게요…"
            $ face("yujin")
        else:
            $ face("seoyun", "smile")
            s "회의실에서 그렇게 일 잘하는 얼굴로 있다가, 구석에 들어오자마자 눈빛 야해지는 거 봐라~"
            d "선배가 아껴 둔 본편 생각하느라 회의 시간 줄인 겁니다."
            $ face("seoyun", "blush")
            s "…예쁜 짓만 골라서 하네. 날짜는 누나가 정해서 부를게. 각오해 둬~"
            $ face("seoyun")
        $ bond_moment(active_route, 1)
        $ closeup(None)
    elif dating:
        if not renpy.is_in_test() or getattr(store, "dopamine_choices_in_test", False):
            if active_route == "ria":
                call pc_chat("ria", [("ria", ri("다들 먼저 보내고 다음 엘리베이터 타. 지금 너 만지고 싶어 죽겠어.", "다들 먼저 보내고 다음 엘리베이터 타요. 단둘이 타고 싶어요.")), ("dohyun", ri("일 분 뒤에 비상용 엘리베이터 앞에서 봐.", "일 분 뒤에 비상용 엘리베이터 앞에서 봐요."))], when="퇴근 직전")
            elif active_route == "jihyun":
                call pc_chat("jihyun", [("jihyun", "팀원들 먼저 내려보내. 1분 뒤에 다음 엘리베이터 타."), ("dohyun", "네, 팀장님. 단둘이 타시게요?"), ("jihyun", "…말 시키지 말고 빨리 와.")], when="퇴근 직전")
            elif active_route == "yujin":
                call pc_chat("yujin", [("yujin", "도현 씨… 저 먼저 안 내려갔어요. 다음 엘리베이터 단둘이 타요…"), ("dohyun", "지금 바로 갈게요.")], when="퇴근 직전")
            else:
                call pc_chat("seoyun", [("seoyun", "이번 엘리베이터 만원이네~ 우리 다음 거 타자 ♡"), ("dohyun", "세 자리나 비었는데요?"), ("seoyun", "단둘이 아니면 안 타. 빨리 와~")], when="퇴근 직전")
        $ location = "같은 날 업무를 마친 뒤 · 엘리베이터 안"
        $ silk_sfx("elevator_open")
        $ wp_name = SCHED_NAMES.get(active_route or "", "그녀")
        "문 닫힘 버튼이 눌리고 3층에서 1층까지 내려가는 짧은 십여 초 동안, 거울 벽면에 [wp_name]의 등을 밀어붙이고 거칠게 입술을 포갰다."
        $ silk_sfx("coat_rustle")
        $ closeup("intimate")
        if active_route == "ria":
            $ face("ria", "blush")
            r "[ri('흐으읍…! 하아… 야, CCTV 사각지대라고 여기서 혀까지… 입술 다 부었잖아!', '흐으읍…! 하아… 사각지대라고 여기서 이렇게 깊게… 입술 다 부었잖아요!')]"
            d "[ri('회의 내내 네 입술만 보느라 참느라 죽는 줄 알았어.', '회의 내내 리아 씨 입술만 보느라 참기 힘들었어요.')]"
            r "[ri('…바보야, 나도 다리 힘 풀렸거든? 빨리 집으로 가자…!', '…저도 다리 힘 풀렸거든요? 빨리 집으로 가요…!')]"
            $ face("ria")
        elif active_route == "jihyun":
            $ face("jihyun", "blush")
            j "흐읏… 응… 잠깐, 2층 지났어… 입술 떼…"
            "정장 허리선을 쥐고 있던 내 손을 지현이 떼어 내기는커녕 오히려 내 목덜미를 끌어안아 마지막으로 한 번 더 깊게 입을 맞췄다."
            j "…하아. 립스틱 번졌나 봐 줘. 팀장 얼굴로 로비 나가야 하니까."
            d "번진 게 훨씬 섹시한데요."
            j "…입 다물어. 집 현관 들어설 때까진 참아."
            $ face("jihyun")
        elif active_route == "yujin":
            $ face("yujin", "blush")
            y "으응… 하아… 도현 씨 손… 스커트 허리선까지 올라왔어요…"
            d "유진 씨가 먼저 제 넥타이 잡아당겼잖아요."
            $ silk_sfx("elevator_arrive")
            y "참을 수가 없었단 말이에요… 앗, 1층에 리아 씨 서 있어요! 옷매무새 빨리요…!"
            $ face("yujin")
        else:
            $ face("seoyun", "blush")
            s "흐음… 하아… 회사 엘리베이터 안에서 이러니까 더 야하네, 너."
            d "선배 심장 뛰는 게 손바닥으로 다 느껴지는데요."
            "1층 문이 열리자 지현이 서 있었다. 서윤은 방금까지 내 입술을 깨물던 여자라고는 믿기지 않을 만큼 태연하게 머리를 쓸어 넘겼다."
            s "어머, 팀장님. 내려가세요? 도현 씨랑 방금 막 회의 복기하던 참이었어요~"
            $ face("seoyun")
        $ bond_moment(active_route, 1)
        $ closeup("close")
    $ progression_note_ending()
    return

label work_verify01:
    $ progression_enter("work_verify01")
    $ progression_checkpoint("work_verify01")
    if memory.get("work_verify01_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_VERIFY01 · 칼퇴를 위한 삼 분 컷"
    $ location = "그다음 주 어느 오후 · 회의 테이블"
    "퇴근 직전, 시안 비교표 하나가 올라왔다. 빨리 치워 버려야 칼퇴할 수 있다."
    r "[ri('잠깐, 이거 야근 각이야?! 안 돼, 나 오늘은 무조건 칼퇴해야 된단 말이야!', '잠깐, 이거 야근 각인가요?! 저 오늘은 무조건 칼퇴해야 된단 말이에요!')]"
    d "걱정 마세요. 조사 시간대만 분리하면 삼 분 안에 끝납니다."
    $ progression_enter("work_verify01.choice01")
    $ progression_checkpoint("work_verify01.choice01")
    menu:
        "주말·평일 시간대만 한 줄로 갈라 즉석에서 결론을 낸다.":
            $ remember("work_verify01_choice", "conditions")
            d "주말 수치와 평일 수치를 합치지 말고 두 줄로만 나누죠. 그럼 재조사 없이 바로 통과입니다."
            j "…깔끔하네. 그대로 확정하고 오늘 회의는 여기서 끝내자."
        "핵심 질문 두 개만 메신저로 던져 십 초 만에 확인을 받아낸다.":
            $ remember("work_verify01_choice", "question")
            d "현장 담당자한테 요일이랑 시간대만 바로 찍어 달라고 했습니다. 방금 답 왔네요, 상황 종료입니다."
            y "와… 도현 씨 오늘 칼퇴 의지가 엄청나신데요?"
        "원본 뒷장의 누락된 시간표를 바로 찾아내 회의를 조기 종료시킨다.":
            $ remember("work_verify01_choice", "original")
            d "뒤에 붙어 있던 원본 시간표 찾았습니다. 추가 작업 없이 지금 다들 퇴근하셔도 됩니다."
            s "어머, 우리 에이스 덕분에 저녁 시간이 통째로 남았네~"
    $ remember("work_verify01_complete")
    $ progression_note_ending()
    return

label work_coord01:
    $ progression_enter("work_coord01")
    $ progression_checkpoint("work_coord01")
    if memory.get("work_coord01_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_COORD01 · 눈빛 오가는 삼 분 회의"
    $ location = "그다음 주 어느 오후 · 사무실 라운지"
    "퇴근 삼십 분 전, 리아·유진·서윤의 수정 메모가 한 장에 겹쳤다."
    if active_route in ("ria", "jihyun", "yujin", "seoyun"):
        "메모를 넘기는 동안에도 내 시선은 자꾸 금요일에 신호를 보낸 사람에게로만 향했다."
    d "세 분 의견 다 살리려면 오래 걸리니, 제가 딱 정리해서 칼퇴시켜 드리겠습니다."
    $ progression_enter("work_coord01.choice01")
    $ progression_checkpoint("work_coord01.choice01")
    menu:
        "처음 보는 손님 시선 기준으로 한 줄만 남기고 속전속결로 끝낸다.":
            $ remember("work_coord01_choice", "reader")
            d "입구에서는 첫 줄만 보이게 하고 나머진 안쪽으로 넘기죠. 이러면 수정 오 분 컷입니다."
            r "[ri('역시! 오늘 유독 일 처리가 섹시한데~?', '역시! 오늘 유독 일 처리가 빠르신데요~?')]"
        "전달 순서를 1·2·3번으로 쪼개 각자 자리에 앉기도 전에 끝낸다.":
            $ remember("work_coord01_choice", "relay")
            d "제목은 서윤 선배, 크기는 유진 씨, 위치는 [ri('리아', '리아 씨')] 안으로 배분 끝. 이제 가방 챙기시죠."
            s "후후, 퇴근하고 누구 만나길래 이렇게 서두르실까~"
        "두 버전을 모두 후보로 묶어 두고 오늘 야근 자체를 없애 버린다.":
            $ remember("work_coord01_choice", "keep")
            d "두 안 다 내일 현장 테스트로 넘기면 지금 당장 컴퓨터 꺼도 됩니다."
            j "좋아. 다들 저녁 약속 있는 얼굴이니 오늘은 정시 퇴근해."
    $ remember("work_coord01_complete")
    $ progression_note_ending()
    return

label work_test01:
    $ progression_enter("work_test01")
    $ progression_checkpoint("work_test01")
    if memory.get("work_test01_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_TEST01 · 퇴근 오 분 전의 쾌속 결재"
    $ location = "그다음 주 어느 오후 · 공용 테이블"
    "퇴근 직전 마지막 시안 체크. 책상 아래로는 은근한 발끝 스침이 오가고, 위로는 태연하게 결재를 끝낼 시간이다."
    $ progression_enter("work_test01.choice01")
    $ progression_checkpoint("work_test01.choice01")
    menu:
        "날짜 위치만 위로 올려 한 번에 오케이를 받아낸다.":
            $ remember("work_test01_choice", "position")
            d "날짜만 상단으로 올리면 완벽합니다. 바로 저장하고 퇴근하시죠."
        "핵심 헤드라인만 굵게 키워 단번에 통과시킨다.":
            $ remember("work_test01_choice", "headline")
            d "첫 줄 굵기만 키우면 손볼 데 없습니다. 오늘 업무 종료하죠."
        "화살표 방향만 직관적으로 돌려 삼 분 만에 마무리한다.":
            $ remember("work_test01_choice", "guide")
            d "동선 화살표만 입구 쪽으로 돌리면 끝입니다. 다들 수고하셨습니다."
    j "군더더기 없네. 통과야, 다들 들어가 봐."
    $ remember("work_test01_complete")
    $ progression_note_ending()
    return

label work_verify02:
    $ progression_enter("work_verify02")
    $ progression_checkpoint("work_verify02")
    if memory.get("work_verify02_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_VERIFY02 · 사내 비밀연애의 포커페이스"
    $ location = "평일 오후 · 회의 공간"
    "어젯밤 침대와 메시지에서 그렇게 달콤하게 엉켜 놓고, 회의실에서는 아무 일 없었던 동료인 척 마주 앉아 있는 스릴이 짜릿하다."
    $ wp_name = SCHED_NAMES.get(active_route or "", "그녀")
    "테이블 밑으로 [wp_name]의 발끝이 내 구두를 툭 건드렸지만, 나는 태연하게 자료를 넘겼다."
    $ progression_enter("work_verify02.choice01")
    $ progression_checkpoint("work_verify02.choice01")
    menu:
        "태연한 얼굴로 운영 한도 기준만 딱 못 박아 그녀의 부담을 덜어 준다.":
            $ remember("work_verify02_choice", "boundary")
            d "대기 인원 한도만 정해 두면 현장에서 무리할 일 없습니다. 제가 기준표 붙여 두죠."
        "책임 범위를 명확히 나눠 그녀가 야근하지 않게 방어해 준다.":
            $ remember("work_verify02_choice", "owner")
            d "확인 담당만 지금 나누면 오늘 아무도 늦게 남을 필요 없습니다."
        "불필요한 추가 보고를 쳐내어 둘만의 퇴근 시간을 확보한다.":
            $ remember("work_verify02_choice", "say")
            d "중복 보고는 빼고 핵심 한 장으로 끝내시죠. 정시 퇴근 가능합니다."
    "회의 테이블 건너편에서 [wp_name]의 눈이 내 쪽에 머물렀다. 남들은 모를 아주 작은 미소가 그 입가에 번졌다."
    $ remember("work_verify02_complete")
    $ progression_note_ending()
    return

label work_coord02:
    $ progression_enter("work_coord02")
    $ progression_checkpoint("work_coord02")
    if memory.get("work_coord02_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_COORD02 · 공적인 말투, 사적인 눈빛"
    $ location = "평일 오후 · 사무실 라운지"
    $ wp_name = SCHED_NAMES.get(active_route or "", "그녀")
    "남들 앞이라 일부러 더 딱딱한 존댓말로 업무를 주고받는데, 서류를 건네는 [wp_name]의 손가락이 내 손바닥을 은밀하게 긁고 지나갔다."
    $ progression_enter("work_coord02.choice01")
    $ progression_checkpoint("work_coord02.choice01")
    menu:
        "실제 현장 예시 하나만 딱 짚어 회의를 단축시킨다.":
            $ remember("work_coord02_choice", "example")
            d "실제 성공한 현장 사진 한 장만 첨부하면 더 설명할 것도 없습니다."
        "처음 읽는 고객 기준으로 문구를 정리해 그녀의 안을 밀어 준다.":
            $ remember("work_coord02_choice", "reader")
            d "이 문구가 단번에 꽂힙니다. 저는 이쪽 안으로 바로 가겠습니다."
        "수정 범위를 오늘 안으로 깔끔하게 닫아 야근을 원천 차단한다.":
            $ remember("work_coord02_choice", "scope")
            d "추가 수정은 여기서 닫죠. 그래야 다들 저녁 있는 삶을 사니까요."
    "아무도 못 본 사이 [wp_name]의 입술이 컵 뒤로 숨었고, 발칙한 윙크 하나가 내 쪽으로 날아왔다."
    $ remember("work_coord02_complete")
    $ progression_note_ending()
    return

label work_test02:
    $ progression_enter("work_test02")
    $ progression_checkpoint("work_test02")
    if memory.get("work_test02_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_TEST02 · 엘리베이터 타기 오 분 전"
    $ location = "평일 늦은 오후 · 회의 공간"
    "퇴근 오 분 전. 빨리 이 리허설 체크만 끝내면 내려가는 엘리베이터 안에서 단둘이 입술을 부딪칠 수 있다."
    $ progression_enter("work_test02.choice01")
    $ progression_checkpoint("work_test02.choice01")
    menu:
        "비교 화면을 나란히 띄워 십 초 만에 결정을 끌어낸다.":
            $ remember("work_test02_choice", "show")
            d "나란히 놓고 보시죠. 오른쪽 안이 압도적이니 이걸로 확정하겠습니다."
        "변수를 딱 하나만 남겨 재검토 시간을 아예 없앤다.":
            $ remember("work_test02_choice", "isolate")
            d "위치 하나만 고정하면 끝입니다. 더 손댈 것 없이 마무리하죠."
        "다음 확인 시점만 못 박고 지금 당장 해산시킨다.":
            $ remember("work_test02_choice", "next")
            d "내일 오전에 최종본 한 번만 보면 됩니다. 오늘은 다들 일어나시죠!"
    "자료를 덮자마자 내 휴대폰과 사내 메신저가 동시에 은밀하게 울릴 준비를 하고 있었다."
    $ remember("work_test02_complete")
    $ progression_note_ending()
    return
