# Six planned work-style mini-scenes. No affinity or relationship gates.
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
    # Public collaboration never reveals the selected private relationship.
    if active_route == "colleague" or active_route not in affinity:
        $ progression_note_ending()
        return
    if stage == 1:
        $ location = "같은 날 퇴근 전 · 복도"
        "자료를 돌려놓고 나오자, 복도에서 잠깐 둘의 걸음이 나란해졌다."
        if active_route == "ria":
            r "[ri('아까 말 잘하던데~ 다음에 만날 때도 그렇게 준비해 올 거야?', '아까 말씀 잘하시던데요~ 다음에 만날 때도 그렇게 준비해 오실 거예요?')]"
            d "[ri('질문은 하나쯤. 대답까지 써 가면 재미없잖아.', '질문은 하나쯤요. 대답까지 써 가면 재미없잖아요.')]"
            r "[ri('좋아. 나도 답은 아직 안 정할래!', '좋아요. 저도 답은 아직 안 정할래요!')]"
        elif active_route == "jihyun":
            j "오늘은 내가 질문할 틈이 별로 없었네."
            d "다음에 따로 뵐 때 쓰세요. 저도 물어보고 싶은 게 있어서요."
            j "업무 말고?"
            d "네. 그쪽이 더 궁금해졌어요."
            "지현이 펜을 셔츠 주머니에 넣었다."
            j "그럼 이건 두고 가야겠네."
        elif active_route == "yujin":
            y "아까는 제 말을 끝까지 기다려 주셔서 좋았어요."
            d "다음에 같이 볼 때도 먼저 설명하실 건가요?"
            y "아뇨. 그때는... 도현 씨가 어디서 멈추는지 보고 싶어요."
            d "그럼 그때는 질문도 하나 가져갈게요."
            y "네. 이번엔 제가 먼저 설명할까 봐 또 조심해야겠네요~"
        else:
            s "회의에선 대답 잘하던데. 내 질문에도 그럴까?"
            d "모르는 건 모른다고 할게요. 대신 다시 물으러 오고요."
            s "그럼 일부러 어려운 걸로 골라 와야겠네~"
            d "자주 오라는 뜻으로 들을게요."
            "서윤은 웃기만 하고, 대답은 엘리베이터 문이 열릴 때까지 미뤘다."
    elif dating:
        if not renpy.is_in_test() or getattr(store, "dopamine_choices_in_test", False):
            if active_route == "ria":
                call pc_chat("ria", [("ria", ri("먼저 내려가지 마. 다음 엘리베이터 타자~", "먼저 내려가지 마세요. 다음 엘리베이터 타요~")), ("dohyun", ri("알았어. 물병 챙기는 척할게.", "알았어요. 자료 챙기는 척할게요."))], when="퇴근 직전")
            elif active_route == "jihyun":
                call pc_chat("jihyun", [("jihyun", "다들 먼저 내려보내. 1분 뒤에 나와."), ("dohyun", "네, 팀장님.")], when="퇴근 직전")
            elif active_route == "yujin":
                call pc_chat("yujin", [("yujin", "도현 씨, 가방 천천히 싸실래요…? 다음 엘리베이터 타요."), ("dohyun", "좋아요. 지금 노트북 닫는 중이에요.")], when="퇴근 직전")
            else:
                call pc_chat("seoyun", [("seoyun", "이번 엘리베이터 만원이네~ 우리 다음 거 타자."), ("dohyun", "네. 아직 세 자리 남았는데요?"), ("seoyun", "만원이야. 조용히 해~")], when="퇴근 직전")
        $ location = "같은 날 업무를 마친 뒤 · 엘리베이터 안"
        $ silk_sfx("elevator_open")
        "다른 동료들이 먼저 내려간 뒤, 둘만 남아 다음 엘리베이터에 탔다."
        $ closeup("close")
        if active_route == "ria":
            r "[ri('아까는 업무 얘기라 참았어. 좀 멋있었거든.', '아까는 업무 얘기라 참았어요. 조금 멋있었거든요.')]"
            d "[ri('그럼 지금은 안 참아도 되네.', '그럼 지금은 안 참으셔도 되네요.')]"
            r "[ri('이미 말했잖아! 두 번 들으려고 그러지~', '이미 말했잖아요! 두 번 들으려고 그러시죠~')]"
        elif active_route == "jihyun":
            j "아까는 내가 말 끊을 뻔했어. 끝까지 듣길 잘했네."
            d "이번엔 칭찬으로 들을게요."
            j "맞아. 오늘은 그렇게 들어."
            "도현이 대답 대신 웃자 지현이 닫힘 버튼에서 손을 뗐다."
            j "...뭐야. 말로 받아치던 사람이."
            d "좋아서요. 조금 더 듣고 싶어질까 봐."
        elif active_route == "yujin":
            y "회의 끝났으니까 하나만 물어봐도 돼요?"
            d "네. 뭔데요?"
            y "아뇨. 오늘 제 쪽 보시고 웃으신 건... 저 때문에 웃으신 거 맞죠?"
            d "네. 유진 씨가 웃길래 저도 따라 웃었어요."
            $ silk_sfx("elevator_arrive")
            y "알아요. ...앗, 리아 씨 타요! 표정 관리 하세요!"
        else:
            s "일 끝났네. 이제 나 보고 웃어도 돼."
            d "아까도 서윤 씨 보고 웃었는데요."
            s "그건 내가 말한 게 웃겨서잖아."
            d "지금은 보고 있어서요."
            "문이 열리자 지현이 서 있었다. 서윤은 태연하게 층 버튼을 누르고, 도현은 괜히 천장만 봤다."
            s "어머, 팀장님. 내려가세요? 저희도요~"
        $ bond_moment(active_route, 1)
    $ progression_note_ending()
    return

label work_verify01:
    $ progression_enter("work_verify01")
    $ progression_checkpoint("work_verify01")
    if memory.get("work_verify01_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_VERIFY01 · 표의 작은 빈칸"
    $ location = "다음 만남을 앞둔 평일 오후 · 회의 공간"
    "피칭용 시안 옆에 비교표 한 장이 놓였다. 지현이 오른쪽 숫자에 동그라미를 그리자 리아가 의자를 끌어당겼다."
    j "이쪽 반응이 더 좋네. 조건이 같으면 이 안부터 보면 되겠어."
    r "[ri('큰 숫자 쪽? 오늘 회의 빨리 끝나겠다~', '큰 숫자 쪽이요? 오늘 회의 빨리 끝나겠네요~')]"
    "도현은 표를 한 줄 내려 읽다가 멈췄다. 조사 시각이 들어갈 칸이 비어 있었다."
    d "잠깐만요. 큰 숫자는 주말이고, 이쪽은 평일인가요?"
    j "원본에는 적혀 있을 텐데. 내가 옮기면서 빼먹었나."
    "지현이 자료를 다시 펼쳤다. 리아는 벌써 밀어 뒀던 의자를 도로 당겼다."
    r "[ri('아, 내 칼퇴 꿈이 방금 산산조각 났어.', '아, 제 칼퇴 꿈이 방금 산산조각 났어요.')]"
    d "[ri('금방 끝내고 같이 나가자. 커피는 내가 살게.', '금방 끝내고 같이 나가요. 커피는 제가 살게요.')]"
    "유진은 시안 위에 얹었던 손을 거뒀다."
    y "그럼 색 때문에 더 좋았다는 것도 아직 모르는 거네요?"
    d "네. 시간대가 다르면 색을 바꾸기 전부터 반응이 달랐을 수 있어요."
    j "좋아. 지금 확인할 거 하나만 정하자."
    $ progression_enter("work_verify01.choice01")
    $ progression_checkpoint("work_verify01.choice01")
    menu:
        "조사 시간부터 나란히 적는다.":
            $ remember("work_verify01_choice", "conditions")
            "원본의 요일과 시간대를 표 아래에 나란히 적었다. 한쪽은 주말 낮, 다른 쪽은 평일 오전이었다."
            d "숫자는 맞아요. 같은 조건이라는 설명만 빼면 될 것 같아요."
            j "응. 이 두 줄이 먼저였네."
            r "[ri('그럼 큰 숫자 보고 들뜬 나도 다시 앉아야겠네.', '그럼 큰 숫자 보고 들뜬 저도 다시 앉아야겠네요.')]"
            d "[ri('아직 안 일어났잖아.', '아직 안 일어나셨잖아요.')]"
            r "[ri('일어날 뻔했다고~', '일어날 뻔했다고요~')]"
        "담당자에게 물을 질문을 적는다.":
            $ remember("work_verify01_choice", "question")
            d "요일이랑 시각이 같았는지, 두 가지만 물어볼게요."
            y "어느 안이 더 좋았냐고는 안 물어보시는 거네요."
            d "그 답을 먼저 들으면 저도 큰 숫자 편을 들 것 같아서요."
            "담당자에게 확인한 결과, 시간대가 달랐다. 지현이 질문 옆에 답을 짧게 적었다."
            j "다음 비교표에는 요일하고 시각부터 넣자."
            r "[ri('도현아, 다음엔 이 표 받으면 그 두 칸부터 봐 줘.', '도현 씨, 내일 질문은 두 개까지만 해 주세요.')]"
            d "[ri('응. 나도 큰 숫자만 먼저 보게 되더라.', '방금은 회의 줄여 드렸는데요?')]"
        "원본을 펴서 빈칸을 찾는다.":
            $ remember("work_verify01_choice", "original")
            "지현과 원본을 한 장씩 잡았다. 두 번째 장 아래에 붙어 있던 시간표가 떨어지며 리아 쪽으로 미끄러졌다."
            r "[ri('범인 확보!', '범인 확보했어요!')]"
            j "내가 뒤에 붙여 놨네. 앞장만 보고 비교했어."
            d "저도 처음엔 숫자부터 봤어요. 이건 앞에 같이 놓죠."
            "지현은 빠진 시간표를 비교표 옆에 붙였다."
            j "다음엔 시간표도 검토 자료 앞에 붙여 둘게."
    "유진은 두 시안을 버리지 않고 각각의 조사 조건 아래에 놓았다."
    y "다시 볼 때는 같은 시간에 놓고 확인해 볼게요. 둘 다 아직 후보인 거죠?"
    j "응. 같은 조건에서 다시 볼 때까지 둘 다 남겨 둬."
    s "그럼 설명 문구도 두 안 다 남겨 둘게."
    d "다음에 비교할 때 바로 볼 수 있게 묶어 둘까요?"
    s "응. 시안이랑 문구 짝만 맞춰 줘."
    r "[ri('그럼 현장에 쓰던 것도 내가 링크 걸어 둘게.', '그건 제가 직접 챙길게요!')]"
    "유진이 두 시안을 다시 포갰다. 이번에는 비교표 옆에 조사 조건도 함께 남겨 뒀다."
    $ remember("work_verify01_complete")
    $ progression_note_ending()
    return

label work_coord01:
    $ progression_enter("work_coord01")
    $ progression_checkpoint("work_coord01")
    if memory.get("work_coord01_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_COORD01 · 회의 전 세 문장"
    $ location = "다음 만남을 앞둔 평일 오후 · 사무실 라운지"
    "같은 안내문 위로 세 사람의 메모가 포개졌다. 유진이 맨 아래 종이를 빼내자 리아의 메모까지 따라 올라왔다."
    r "[ri('내 건 왜 유진 씨 쪽으로 갔지?', '제 건 왜 유진 씨 쪽으로 갔죠?')]"
    y "풀 붙인 적은 없는데요. 다들 이 자리만 고치고 싶으셨나 봐요."
    s "한 줄인데 인기 많네~"
    "리아는 입구에서 바로 읽혀야 한다고 했고, 유진은 날짜가 먼저 보여야 한다고 했다. 서윤은 설명을 줄이고 싶다고 했다."
    d "잠깐만요. 다 바꾸면 한 줄이 한 페이지 될 것 같은데요."
    j "그 전에 각자 꼭 필요한 것만 남겨."
    r "[ri('나는 빨리 읽히는 거!', '저는 빨리 읽히는 거요!')]"
    y "저는 크게 보이는 거요."
    s "나는 편하게 읽히는 거."
    "도현이 받아 적다가 펜을 멈췄다. 세 문장 모두 틀린 말은 아니었다."
    d "적어 보니까 셋 다 우선순위가 다르네요. 먼저 보여야 하는 게 뭔지 들어 볼까요?"
    s "내 쪽은 짧게 줄이는 것보다 누구에게 하는 말인지 드러나면 돼."
    y "저는 전체를 다 키우면 오히려 뭐부터 볼지 헷갈릴 것 같아요."
    j "좋아. 그럼 실제 안내문에서 하나씩 짚자."
    $ progression_enter("work_coord01.choice01")
    $ progression_checkpoint("work_coord01.choice01")
    menu:
        "처음 보는 사람 입장에서 묻는다.":
            $ remember("work_coord01_choice", "reader")
            d "입구에 선 사람한테 한 가지만 알려 준다면요?"
            r "[ri('어느 쪽으로 가는지!', '어느 쪽으로 가는지요!')]"
            y "언제 시작하는지요."
            s "내가 와도 되는 행사인지."
            "도현은 방향, 시각, 참가 대상을 적은 종이를 한 장씩 밀었다."
            d "이제는 셋 다 들어갈 자리가 보이네요."
            y "네. 제가 날짜부터 설명 안 해도, 방향이 먼저 필요한 이유가 보여요."
        "서로의 요청을 대신 말해 본다.":
            $ remember("work_coord01_choice", "relay")
            d "제가 옮겨 말해 볼게요. 리아 씨는 문구를 무조건 짧게 하자는 거죠?"
            r "[ri('아니! 길어도 입구에서 방향만 먼저 보이면 돼.', '아뇨! 길어도 입구에서 방향만 먼저 보이면 돼요.')]"
            d "첫 문장부터 틀렸네요."
            r "[ri('내가 바로 옆에 있으니까 고칠 수 있지~', '제가 바로 옆에 있으니까 고칠 수 있죠~')]"
            "유진의 '크게'는 행사 이름이 아니라 날짜였고, 서윤의 '편하게'는 참가 대상을 쉽게 찾자는 뜻이었다."
            j "좋네. 본인들 있는 데서 틀려서."
            d "밖에 가져가기 전에 한 번씩은 틀려 봐야겠어요."
        "각자 꼭 지킬 한 곳에 표시한다.":
            $ remember("work_coord01_choice", "keep")
            "리아는 방향 화살표, 유진은 날짜, 서윤은 참가 대상을 짚었다. 세 손끝은 이번엔 같은 자리에 모이지 않았다."
            d "서로 다른 걸 붙잡고 계셨네요."
            y "그러네요. 저는 다들 날짜 얘기하시는 줄 알았어요."
            s "나는 내 문장을 셋 다 줄이라는 줄 알았는데~"
            d "줄일 순 있겠지만, 먼저 지킬 건 알았어요."
            "유진이 메모를 옮겨 붙였다. 처음부터 새로 그리는 대신 세 요소의 순서만 바뀌었다."
    "세 장의 메모가 방향, 시각, 참가 대상 순서로 놓였다. 서윤은 남은 설명을 뒤로 옮겼고 유진이 여백을 맞췄다."
    j "이렇게 한 장만 먼저 보자. 리아 씨는 입구에서 확인해 줘."
    r "[ri('응. 입구에서 봐야 하니까 시안 나오면 출력해 줘.', '좋아요! 이번엔 제 종이도 제자리에 있네요.')]"
    d "같은 크기로 출력해서 제가 가져갈게요."
    s "잠깐만. 설명 첫 줄만 고치고 파일 줄게."
    "유진이 서윤 쪽에 펜을 건넸다. 이번에는 어느 부분을 고치는지 다시 묻지 않아도 됐다."
    $ remember("work_coord01_complete")
    $ progression_note_ending()
    return

label work_test01:
    $ progression_enter("work_test01")
    $ progression_checkpoint("work_test01")
    if memory.get("work_test01_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_TEST01 · 작게 먼저"
    $ location = "다음 만남을 앞둔 평일 오후 · 사내 시험용 안내 공간"
    "행사 안내 시안을 두고 말이 길어지자 리아가 빈 받침대를 가져왔다. 아직 실제 방문객에게 쓰는 표지는 아니었다."
    r "[ri('서서 보면 답 나올 것 같은데. 여기 잠깐 세워 볼까?', '서서 보면 답 나올 것 같은데요. 여기 잠깐 세워 볼까요?')]"
    d "[ri('좋아. 대신 세 개 한꺼번에 바꾸지는 말자.', '좋아요. 대신 세 개 한꺼번에 바꾸지는 말죠.')]"
    y "네. 동시에 바꾸면 어느 쪽 때문에 더 잘 보이는지 모르니까요."
    j "통로는 비워 두고. 이 안내문 아직 못 본 다른 팀 두 분한테 읽어 달라고 부탁해 놨어."
    "도현은 받침대를 옆으로 물렸다. 리아가 딱 한 발 앞에서 멈췄다."
    r "[ri('나도 처음 보는 사람 역할 할게!', '저도 처음 보는 사람 역할 할게요!')]"
    d "[ri('그 표지 아까 네가 들고 왔잖아.', '그 표지 아까 리아 씨가 들고 오셨잖아요.')]"
    r "[ri('그럼 기억력이 잠깐 나쁜 사람!', '그럼 기억력이 잠깐 나쁜 사람이요!')]"
    "유진이 웃으며 원본을 벽 쪽에 세웠다."
    $ progression_enter("work_test01.choice01")
    $ progression_checkpoint("work_test01.choice01")
    menu:
        "안내문 위치만 바꿔 본다.":
            $ remember("work_test01_choice", "position")
            d "문구는 그대로 두고, 이걸 눈높이 쪽으로 옮겨 볼게요."
            "받침대는 두고 안내문 높이만 눈에 맞췄다. 처음 온 두 사람은 표지를 보려고 잠깐 멈춘 뒤 안내 방향을 짚었다."
            r "[ri('둘 다 봤다! 이 정도면 눈에 띄는 건 성공?', '두 분 다 봤어요! 이 정도면 눈에 띄는 건 성공일까요?')]"
            d "[ri('본 건 확인. 바로 이해했는지는 따로 물어보자.', '보신 건 확인했어요. 바로 이해하셨는지는 따로 물어보죠.')]"
            "도현은 멈춘 위치와 처음 본 곳을 나누어 적었다."
        "첫 줄 문구만 바꿔 본다.":
            $ remember("work_test01_choice", "headline")
            d "배치는 두고 첫 줄만 바꿔 볼게요. 설명은 나중에요."
            "행사 이름보다 안내 목적이 먼저 보이게 고쳤다. 두 사람은 첫 줄을 읽고 같은 방향을 가리켰다."
            y "방향은 두 분 다 맞게 보셨어요."
            d "네. 날짜도 보셨는지는 다음에 따로 확인해 볼게요."
            s "도현 씨, 나한테도 물어봐. 나는 문구 쓴 사람인데 모른 척 잘해~"
            d "그쪽은 답을 너무 잘 아셔서 다음에요."
        "안내하는 사람 자리만 바꿔 본다.":
            $ remember("work_test01_choice", "guide")
            d "이번엔 표지를 안 가리는 데 서 볼게요. 물어보시기 전에는 설명도 안 하고요."
            "리아와 도현이 번갈아 한 걸음 뒤에 섰다. 안내문이 드러나자 두 사람이 먼저 방향을 짚었다."
            r "[ri('내가 서 있던 자리가 화살표 앞이었네.', '제가 안내판이었네요. 본문도 엄청 길었는데요.')]"
            d "[ri('응. 이번엔 두 분 다 먼저 표지를 봤어.', '방금은 아무 말씀 안 하셨잖아요.')]"
            r "[ri('설명하러 앞으로 나갈 때도 거기 서면 안 되겠다.', '참느라 길었어요~')]"
            "도현은 어느 쪽에 섰는지와 먼저 질문을 받았는지를 적었다."
    "부탁받은 두 사람에게 고맙다고 인사한 뒤 받침대를 치웠다. 리아는 남은 종이까지 손으로 꾹 눌렀다."
    j "오늘은 두 분이 이 조건에서 어떻게 봤는지만. 전체 방문객 결과로 쓰지는 말자."
    d "네. 제가 예상한 것과 실제 본 것도 따로 적었어요."
    y "원본은 제가 남겨 둘게요. 다음엔 돌아가서 비교할 수 있게요."
    r "[ri('오늘의 첫 방문객은 퇴근하셔도 되나요?', '오늘의 첫 방문객은 퇴근해도 되나요?')]"
    d "[ri('아직 네 차례는 안 왔는데.', '아직 리아 씨 차례는 안 왔는데요.')]"
    r "[ri('아, 기억력 나쁜 역할은 진짜 잘했네!', '아, 기억력 나쁜 역할은 정말 잘했네요!')]"
    "받침대가 빠진 자리로 사람들이 편하게 지나갔다. 도현은 그제야 펜 뚜껑을 닫았다."
    $ remember("work_test01_complete")
    $ progression_note_ending()
    return

label work_verify02:
    $ progression_enter("work_verify02")
    $ progression_checkpoint("work_verify02")
    if memory.get("work_verify02_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_VERIFY02 · 가정에 별표"
    $ location = "막바지 시안 검토를 앞둔 평일 오후 · 회의 공간"
    "검토 자료 한쪽에 별표가 붙었다. 리아가 그 옆으로 자기 컵을 옮기다가 멈췄다."
    r "[ri('별표면 추천이라는 뜻이지? 나 이 안 좋았는데!', '별표면 추천이라는 뜻이죠? 저 이 안 좋았는데요!')]"
    j "그건 아직 확인이 더 필요한 쪽."
    r "[ri('...별이 배신했어.', '...별이 배신했네요.')]"
    d "[ri('별은 아무 말도 안 했어. 내가 설명을 안 적었지.', '별은 아무 말도 안 했어요. 제가 설명을 안 적었죠.')]"
    "도현은 별표 밑에 '확인 전'이라고 적었다."
    if memory.get("work_verify01_complete"):
        if memory.get("work_verify01_choice") == "conditions":
            j "지난번처럼 조건 두 줄부터 붙이자. 이번엔 미리."
        elif memory.get("work_verify01_choice") == "question":
            j "지난번 물음표 옆에는 답을 적었지. 이번 건 아직 답이 없는 거고."
        else:
            j "이번엔 원본 뒤까지 봤어. 숨은 종이 말고, 아직 모르는 조건이 있어."
        d "네. 지난번에는 빠진 걸 찾았고, 이번에는 아직 없는 걸 적어야겠네요."
    else:
        j "확인한 항목이랑 예상한 항목이 같은 줄에 있어. 이번 자료는 그걸 나눠."
        d "네. 별표 뜻부터 제가 잘못 전달했네요."
    "유진이 날짜 옆 빈칸을 짚었다."
    y "사람이 많이 오면 이 배치로도 괜찮을 거라고 썼는데... 많이 온 상태는 아직 못 봤어요."
    s "그럼 '괜찮다' 대신 뭘 적을까. '아마도'만 늘리면 나부터 못 읽겠어."
    d "제가 제일 걱정하는 경우부터 한 줄로 써 볼게요."
    $ progression_enter("work_verify02.choice01")
    $ progression_checkpoint("work_verify02.choice01")
    menu:
        "판단이 바뀌는 조건을 한 줄로 적는다.":
            $ remember("work_verify02_choice", "boundary")
            d "입구에서 줄이 겹치면 이 배치를 다시 봐야 해요. 그때 확인할 위치를 적죠."
            "유진이 겹칠 수 있는 두 동선을 짚고, 리아가 현장에서 볼 지점을 골랐다."
            j "줄만 안 겹치면 그대로 가고, 겹치면 배치부터 다시 보자."
            r "[ri('이제 별이 왜 여기 있는지 알겠다.', '이제 별이 왜 여기 있는지 알겠어요.')]"
            d "[ri('응. 다음 파일엔 별표 옆에 조건을 써 둘게.', '네. 다음 파일엔 별표 옆에 조건을 써 둘게요.')]"
        "확인할 사람과 시점을 붙인다.":
            $ remember("work_verify02_choice", "owner")
            d "현장 확인은 리아 씨랑, 수정할 크기는 유진 씨랑 봐야 해요. 두 분 가능한 때부터 맞출게요."
            r "[ri('나는 설치 전에 볼 수 있어. 통로가 비어 있을 때.', '저는 설치 전에 볼 수 있어요. 통로가 비어 있을 때요.')]"
            y "그때 보신 걸 받고 크기는 제가 확인할게요."
            "도현은 두 사람의 답을 들은 뒤에야 이름과 시점을 적었다."
            s "이제 누구한테 확인받을지 딱 보이네. 안 그랬으면 내일 또 헛걸음할 뻔했어~"
        "확인된 것과 추정을 나눠 읽는다.":
            $ remember("work_verify02_choice", "say")
            d "지금까지 확인한 건 문구가 보이는 거리예요. 사람이 몰렸을 때도 같은지는 추정이고요."
            "지현은 도현의 설명이 끝난 뒤, 추정 쪽 문장에만 선을 그었다."
            j "좋아. 둘을 한 번에 통과시켰다고 적을 뻔했네."
            y "그럼 제 시안도 전부 다시 그릴 필요는 없죠?"
            d "네. 아직 안 본 조건을 확인할 자리는 남겨 두고요."
    "표 검토가 끝나기 전에 리아가 별표를 한 번 더 짚었다."
    r "[ri('이제 누가 별표 뜻 물으면 내가 설명할 수 있어.', '이제 누가 별표 뜻 물으면 제가 설명할 수 있어요.')]"
    d "[ri('리아 추천 시안?', '리아 씨 추천 시안이라고요?')]"
    r "[ri('확인 전! 다음엔 내가 현장에서 본 다음 알려 줄게.', '확인 전이라고요! 도현 씨, 방금은 일부러 틀리셨죠.')]"
    j "응. 회의록에도 아직 검증 전이라고 남겨 둘게."
    "리아는 별표 밑의 '확인 전'을 한 번 더 읽고, 자기 컵을 별 없는 쪽으로 돌려놓았다."
    $ remember("work_verify02_complete")
    $ progression_note_ending()
    return

label work_coord02:
    $ progression_enter("work_coord02")
    $ progression_checkpoint("work_coord02")
    if memory.get("work_coord02_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_COORD02 · 다르게 읽은 단어"
    $ location = "막바지 시안 검토를 앞둔 평일 오후 · 사무실 라운지"
    s "이번 안내는 좀 더 가볍게 가면 좋겠어."
    "리아가 받침대에서 종이를 한 장 뺐고, 유진은 색상 견본을 밝은 쪽으로 옮겼다. 두 사람의 손이 거의 동시에 멈췄다."
    r "[ri('어, 가볍게 하자는 게 이쪽 아니었어?', '어, 가볍게 하자는 게 이쪽 아니었어요?')]"
    y "저는 색을 말씀하신 줄 알았어요."
    s "나는 말투였는데~"
    d "한 단어가 셋을 움직였네요. 서로 다른 쪽으로."
    j "새로 만든 시안은 아직 없어. 지금 멈춘 건 잘했네."
    if memory.get("work_coord01_complete"):
        if memory.get("work_coord01_choice") == "reader":
            d "지난번엔 처음 보는 사람이 뭘 알아야 하는지 물었죠. 이번엔 어떤 느낌을 받는지도 다르게 읽었네요."
        elif memory.get("work_coord01_choice") == "relay":
            d "지난번엔 제가 옮겨 말하다 틀렸는데, 이번엔 한 단어를 셋이 따로 옮겼네요."
        else:
            d "지난번처럼 각자 지킬 걸 짚어 볼까요. 이번엔 같은 단어 밑에 다른 게 있을 것 같아요."
    else:
        d "고치기 전에 세 분이 같은 걸 말씀하시는지부터 여쭤볼게요."
    s "이번엔 내가 예문부터 보여 줘야겠네."
    "서윤이 '참여를 희망하시는 분은'이라는 문장 옆에 '같이 해 보실래요?'를 적었다."
    s "이렇게. 구경만 해도 되는지 직접 참여하는 행사인지 첫 문장에서 보여야 해."
    r "[ri('아, 종이가 가벼워지는 게 아니고.', '아, 종이가 가벼워지는 게 아니군요.')]"
    s "그쪽도 무겁긴 해. 그건 다음 문제~"
    $ progression_enter("work_coord02.choice01")
    $ progression_checkpoint("work_coord02.choice01")
    menu:
        "예문 하나를 나란히 놓는다.":
            $ remember("work_coord02_choice", "example")
            "유진은 색과 글자 크기를 맞춰 두 문장을 나란히 놓았다. 리아가 몇 걸음 떨어져 읽었다."
            r "[ri('오른쪽은 나한테 말 거는 것 같아.', '오른쪽은 저한테 말 거는 것 같아요.')]"
            d "그럼 이번에 바꿀 건 말투부터네요."
            y "네. 밝게 만든 색상 시안은 버리진 않고 이번 수정과 따로 둘게요."
            s "이쪽으로 가자. 다른 두 줄도 예문 써서 보낼게."
        "처음 읽는 사람에게 보여 준다.":
            $ remember("work_coord02_choice", "reader")
            "내용을 모르는 동료에게 두 문장을 읽어 달라고 부탁했다. 행사를 소개하는 말인지 참가를 권하는 말인지부터 물었다."
            d "어느 쪽이 더 예쁘냐고는 아직 안 여쭤봤어요."
            y "색까지 답에 섞일 수 있으니까요?"
            d "네. 이번엔 말 거는 방식만 보고 싶어서요."
            "참가를 권하는 쪽이 더 가깝다는 답을 듣고, 서윤이 바꿀 문장을 표시했다."
            s "좋아. 무슨 뜻이었냐고 내가 뒤에서 설명하지 않아도 되는 쪽으로."
        "안 바꿀 것부터 적는다.":
            $ remember("work_coord02_choice", "scope")
            d "배치하고 색은 이번엔 그대로. 말투만 바꾸는 걸로 이해했는데, 맞나요?"
            s "응. 내가 원한 건 그쪽이야."
            r "[ri('받침대도 오늘은 살았다!', '받침대도 오늘은 살았네요!')]"
            y "그럼 날짜 크기도 건드리지 않을게요."
            "도현은 세 사람이 답한 범위만 메모했다. 서윤은 그 옆에서 두 문장을 직접 고쳤다."
            j "이 정도면 누가 뭘 더 해야 하는지도 보이네."
    "수정할 문장 두 곳에만 표시가 남았다. 리아가 빼 두었던 종이를 받침대 뒤에 도로 끼웠다."
    r "[ri('이제 가볍게 회의 끝내면 되겠다~', '이제 가볍게 회의 끝내면 되겠네요~')]"
    j "그 가볍게는 무슨 뜻인데?"
    "리아가 이번에는 손부터 들었다."
    r "[ri('짧게! 제 희망은 짧게!', '짧게요! 제 희망은 짧게예요!')]"
    d "이제는 다 같은 뜻으로 들었네요."
    s "그럼 설명 더 하지 말고 끝내자. 방금은 나도 그 뜻이야~"
    $ remember("work_coord02_complete")
    $ progression_note_ending()
    return

label work_test02:
    $ progression_enter("work_test02")
    $ progression_checkpoint("work_test02")
    if memory.get("work_test02_complete"):
        $ progression_note_ending()
        return
    $ chapter = "W_TEST02 · 틀린 시험의 쓸모"
    $ location = "막바지 시안 검토를 앞둔 평일 오후 · 사내 시험용 안내 공간"
    "설명을 듣지 않은 다른 동료에게 안내문을 보여 줬다. 이번에는 첫 방향을 짚는 데 오히려 시간이 더 걸렸다."
    r "[ri('더 잘 보이게 했는데. 왜 멈췄지?', '더 잘 보이게 했는데요. 왜 멈추셨죠?')]"
    "도현은 '더 빨라질 것'이라고 적었던 메모 위로 펜을 가져갔다가, 지우지 않고 내려놓았다."
    d "제가 예상한 쪽과 반대로 나왔어요. 무엇을 보고 멈추셨는지 여쭤볼게요."
    if memory.get("work_test01_complete"):
        if memory.get("work_test01_choice") == "position":
            "동료는 눈높이의 표지를 보느라 멈췄지만, 가야 할 방향은 본문 끝에서 찾았다고 답했다."
            d "지난번엔 멈춰서 본 것만 적었죠. 멈춰 섰다고 다 좋은 건 아니었네요."
        elif memory.get("work_test01_choice") == "headline":
            "동료는 첫 줄을 행사 제목으로 읽었다고 답했다. 행사장으로 가는 방향은 그다음에 찾아야 했다."
            d "지난번 두 분은 방향을 바로 찾았는데, 이번 분은 첫 줄에서 한 번 더 고르셨네요."
        else:
            "동료는 안내하는 사람의 표정을 보고 말을 걸어도 되는지 기다렸다고 답했다."
            d "한 걸음 물러서도 제가 설명할 사람처럼 보일 수 있네요."
    else:
        "동료는 눈에 띄는 문구부터 다 읽고 나서야 화살표를 찾았다고 답했다."
        d "본 것과 바로 길을 찾은 걸 제가 같은 결과로 적으려 했네요."
    y "그러면 고친 안이 틀렸다고 전부 돌려야 할까요?"
    j "오늘 바꾼 것하고, 아직 모르는 걸 먼저 보자."
    r "[ri('내가 옆에서 설명해 주면 빨라지긴 할 텐데.', '제가 옆에서 설명해 드리면 빨라지긴 할 텐데요.')]"
    d "[ri('그럼 설명을 듣고 찾은 건지 표지를 보고 찾은 건지 모르잖아.', '그럼 표지 대신 리아 씨가 시험에 합격하시겠죠.')]"
    r "[ri('아, 맞다. 방금도 내가 먼저 가리킬 뻔했어.', '그건 조금 받고 싶네요~')]"
    "리아가 웃으며 입을 다물었다. 도현은 메모를 뒤집지 않고 모두가 볼 수 있게 놓았다."
    $ progression_enter("work_test02.choice01")
    $ progression_checkpoint("work_test02.choice01")
    menu:
        "예상과 실제를 나란히 보여 준다.":
            $ remember("work_test02_choice", "show")
            d "제 예상은 바로 방향을 찾는 거였어요. 실제로는 문장을 읽고 한 번 멈췄고요."
            "유진이 멈춘 지점을 시안에 표시했다. 고친 곳 옆에 예상과 다른 반응도 남았다."
            y "여기를 보셨다는 건 쓸 수 있겠어요. 방향까지 빨리 찾았다고 쓰지만 않으면요."
            j "응. 결과를 좋게 고쳐 쓰지는 말고, 안내를 고치자."
        "바꾼 것 하나만 되돌려 본다.":
            $ remember("work_test02_choice", "isolate")
            d "설명은 더하지 않고, 방금 바꾼 부분만 원래대로 놓아 볼게요."
            "원본을 나란히 놓고 처음 보이는 요소를 다시 물었다. 다른 조건까지 같은지는 별도로 적었다."
            j "이번 한 번으로 원인을 확정하진 말자. 다음에 비교할 한 가지는 생겼네."
            r "[ri('원본 남겨 두길 잘했다. 아까 내가 뒤집어 놓을 뻔했어.', '원본 남겨 두길 잘했네요. 아까 제가 뒤집어 놓을 뻔했어요.')]"
            d "[ri('다음 회의 때도 두 장 다 가져가자. 바꾸기 전이랑 같이 보여 주게.', '그건 뒤집지 마세요. 제 예상은 이미 뒤집혔으니까요.')]"
        "다음에 물을 질문 하나를 정한다.":
            $ remember("work_test02_choice", "next")
            d "다음에는 '눈에 띄었나요'보다 '어디로 가야 하나요'를 먼저 물어볼게요."
            s "같은 표지인데 대답이 달라질 수도 있겠네."
            d "네. 오늘 제가 궁금했던 걸 제대로 묻지 못한 것도 있어요."
            "유진이 다음 질문을 원본 봉투 앞에 적었다. 리아는 방향을 설명하던 손짓을 이번에는 접어 뒀다."
            r "[ri('다음엔 나도 답 아는 얼굴 안 할게.', '다음엔 저도 답 아는 얼굴 안 할게요.')]"
    s "처음 예상도 같이 적어 둘까?"
    d "네. 지우면 제가 다음에 또 자신 있게 같은 말 할 것 같아서요."
    j "그럼 그 메모도 같이 붙여 둬. 다음에 내가 또 같은 질문 안 하게."
    if memory.get("work_test01_complete"):
        "자료를 모으던 리아가 '첫 방문객 역할' 메모를 손바닥으로 가렸다."
        r "[ri('나는 이번에도 시험 대상에서 빠졌네.', '저는 이번에도 시험 대상에서 빠졌네요.')]"
        d "[ri('표지 내용을 너무 잘 외웠어.', '표지 내용을 너무 잘 외우셨어요.')]"
        r "[ri('방금은 기억력 좋은 역할로 바뀐 거야? 바쁘다, 나~', '방금은 기억력 좋은 역할로 바뀐 거예요? 바쁘네요, 저~')]"
    else:
        r "[ri('다음 질문은 내가 해도 돼? 설명부터 해 버리면 막아 줘.', '다음 질문은 제가 해도 돼요? 설명부터 해 버리면 막아 주세요.')]"
        d "[ri('질문보다 답이 길어지면 알려 줄게.', '질문보다 답이 길어지면 알려 드릴게요.')]"
        r "[ri('...그건 벌써 좀 자신 없는데~', '...그건 벌써 조금 자신 없는데요~')]"
    "도현은 웃다가 빈칸에 결과를 마저 적었다. 다음 시험의 답까지 미리 채우지는 않았다."
    $ remember("work_test02_complete")
    $ progression_note_ending()
    return
