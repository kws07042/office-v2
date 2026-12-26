# Yujin R09-R12: actual support, personal choices and reunion. Art stays deferred.
label yujin_r09:
    $ progression_enter("yujin_r09")
    $ progression_checkpoint("yujin_r09")
    if not dating or active_route != "yujin":
        $ progression_note_ending()
        return
    $ cream_focus = "yujin"
    $ chapter = "유진 R09 · 제안서의 마지막 이름"
    $ location = "지난 금요일 오후 · 대회의실, 피칭 리허설"
    "지난 금요일 오후. 피칭 리허설에서 유진의 차례가 왔다. 유진은 화면 앞에 섰다가 원고를 떨어뜨렸다. 종이가 바닥에 흩어졌다."
    y "죄송합니다. 잠깐만 기다려 주세요."
    "내가 일어나려는데 유진이 손바닥을 들어 보였다. 오지 말라는 뜻이었다. 유진은 혼자 종이를 다 줍고, 순서를 맞추고, 다시 섰다."
    y "다시 할게요. 처음부터요."
    "두 번째 시도에서 유진은 원고를 보지 않고 첫 문장을 말했다. 목소리는 작았지만 끝까지 갔다."
    j "유진 씨, 내용은 좋아. 목소리만 뒷줄까지 오게."
    y "네. ...연습할게요."
    "자리로 돌아온 유진의 손이 떨리고 있었다. 내가 책상 아래로 메모지를 밀었다. '혼자 주운 거 멋있었어요.'"
    "유진이 그 밑에 답을 적어 돌려보냈다. 글씨가 삐뚤었다. '도와주러 오실까 봐 무서웠어요. 안 오셔서 고마워요. 근데 다음엔 조금만 빨리 눈 마주쳐 주세요.'"
    dn "일어나려던 티를 유진도 봤구나. 다음엔 먼저 그쪽을 볼 수 있을 것 같았다."
    $ location = "지난 금요일 밤 · 피칭 리허설 뒤 TF 회식"
    "피칭 리허설이 끝난 금요일 밤, TF는 회사 앞 고깃집에 모였다. 유진은 나와 한 칸 떨어진 자리에서 컵만 만지작거렸다."
    dn "한 칸 떨어진 자리. 그 한 칸이 오늘따라 유난히 넓었다."
    r "[ri('아 맞다, 요즘 ‘창가’라는 계정 알아? 그림이 진짜 미쳤어. 우리 이번 시안이랑 분위기 비슷하던데!', '아 맞다, 요즘 ‘창가’라는 계정 알아요? 그림이 진짜 미쳤어요. 우리 이번 시안이랑 분위기 비슷하던데!')]"
    "유진의 젓가락이 그대로 멈췄다."
    s "어디 봐. ...오, 예쁘네. 유진이 스타일이랑 좀 닮았다?"
    y "조금 닮았나요? 저는 회사에선 저렇게 색을 안 써요."
    d "[ri('나도 그 계정 알아. 근데 시안이랑은 다르던데. 회사 건 문구가 먼저 보이고, 그 계정은 빛이 먼저 보여.', '저도 그 계정 알아요. 근데 시안이랑은 다르던데요. 회사 건 문구가 먼저 보이고, 그 계정은 빛이 먼저 보여요.')]"
    r "[ri('오, 너 은근 그림 보는 눈 있네~', '오, 도현 씨 은근 그림 보는 눈 있네~')]"
    "유진이 탁자 아래에서 내 소매를 꼭 쥐었다. 손끝이 떨리고 있었다."
    "내가 말없이 테이블 아래로 손을 내려 그 작은 손을 감싸 쥐자, 굳어 있던 유진의 어깨에서 천천히 힘이 풀렸다."
    call phone_deliver("yujin_r09_dinner", "yujin", "아까 원고 떨어뜨렸을 때 진짜 앞이 캄캄했어요...\n아까 계정 얘기 나왔을 땐 더 놀랐어요\n회사 시안이랑 다르다고 말해 주셔서 숨 좀 돌렸어요", contact="yujin")
    $ cream_focus = "yujin"
    if memory.get("yujin_r08_availability") == "thu19":
        $ location = "일요일에 약속한 목요일 오후 · 회사 회의실"
    else:
        $ location = "일요일에 약속한 수요일 오후 · 회사 회의실"
    "검토를 앞두고 유진이 시안의 마지막 장에 이름을 적었다. 나는 옆에서 연결한 자료 화면을 확인했다."
    y "오늘은 제가 끝까지 말해 볼게요. 질문이 한꺼번에 오면... 그때만 순서 좀 잡아 주실래요?"
    d "네. 자료는 여기까지 띄워 뒀어요."
    if memory.get("yujin_r08_extra_reply") == "sweet":
        call pc_chat("yujin", [("yujin", "도현 씨, 제 수첩 좀 가려 주세요…"), ("dohyun", "어디요? 이쪽이요?"), ("yujin", "네. 거기 오늘 날짜 보이죠?"), ("yujin", "저녁 약속에 그린 게 이렇게 큰 줄 몰랐어요.")], when="오후")
    elif memory.get("yujin_o01_impression") == "quiet_room":
        call pc_chat("yujin", [("yujin", "잠깐만 노트 좀 넘겨 주실래요?"), ("dohyun", "벤치에서 얘기한 그 소리요?"), ("yujin", "네. 이상하게 그날 생각하면 손이 덜 떨려요.")], when="오후")
    else:
        call pc_chat("yujin", [("dohyun", "손 떨리지? 물 한 모금 마시고 시작해. 내가 옆에서 자료 딱딱 맞춰 줄게."), ("yujin", "앗, 옆에 계시면서 톡 보내시면 제가 웃음을 못 참잖아요…"), ("yujin", "근데 덕분에 덜 떨려요. 끝나고 탕비실에서 따뜻한 거 뽑아 드릴게요.")], when="오후")
    "검토가 시작되자 두 질문이 한꺼번에 나왔다. 유진이 첫 장을 다시 열었다."
    $ progression_enter("yujin_r09.choice01")
    $ progression_checkpoint("yujin_r09.choice01")
    menu:
        "질문을 정리하고 자료만 띄운다.":
            d "색 얘기부터 하시죠. 유진 씨, 첫 장 띄울게요."
            y "네. 이 색은 입구에서도 문장이 먼저 읽히라고 넣었어요. 수정할 부분은 그 아래예요."
            "유진이 설명을 마친 뒤 나는 요청한 비교 자료를 화면에 올렸다."
            $ remember("yujin_support_action", "materials")
            $ remember("yujin_support_consent", "자료 화면과 질문 순서, 디자인 의도는 유진이 설명")
            $ remember("yujin_support_overstep", False)
            $ remember("yujin_support_repair_status", "not_needed")
        "내가 대신 설명해 버린다.":
            d "제가 핵심부터 말씀드릴게요. 이 색은 입구에서 읽히는 순서를 생각해서—"
            y "도현 씨, 그 부분도 제가 설명하려고 했어요. 이어서 말해도 될까요?"
            d "아, 네. 말씀하세요."
            "유진이 색을 정한 이유와 수정 범위를 직접 설명했다. 나는 입을 닫고 다음 자료를 준비했다."
            $ remember("yujin_support_action", "self_summary")
            $ remember("yujin_support_consent", "질문 순서만 요청받음, 핵심 설명을 대신할 동의 없음")
            $ remember("yujin_support_overstep", True)
            $ remember("yujin_support_repair_status", "open")
            y "...괜찮아요. 근데 저, 제 말로 하고 싶었어요."
            dn "유진은 웃었다. 회의가 끝날 때까지 내 쪽 화면은 한 번도 안 봤다."
        "첫 문장만 정리해도 되는지 묻는다.":
            d "첫마디만 제가 할까요? 질문이 둘이라고요. 설명은 유진 씨한테 맡기고요."
            y "네. 질문은 두 가지라고만 말씀해 주세요. 그다음은 제가 이어갈게요."
            d "지금 질문은 색을 고른 이유와 수정 범위, 두 가지입니다. 유진 씨, 색부터 부탁드려도 될까요?"
            "유진이 첫 장을 짚어 설명했다. 나는 고개를 끄덕이고 다음 화면을 기다렸다."
            $ remember("yujin_support_action", "agreed_summary")
            $ remember("yujin_support_consent", "유진이 부탁한 질문 한 문장 요약, 핵심 의도는 유진이 설명")
            $ remember("yujin_support_overstep", False)
            $ remember("yujin_support_repair_status", "not_needed")
    $ remember("yujin_r09_explained_by", "yujin")
    $ remember("yujin_r09_support_performed")
    if memory.get("yujin_r08_next_appointment"):
        $ location = memory["yujin_r08_next_appointment"] + " · 약속한 저녁"
        "일요일에 정해 둔 시각, 카페에서 만났다. 유진이 들고 온 가방을 옆자리에 내려놓았다."
        $ remember("yujin_r09_kept_appointment", memory["yujin_r08_next_appointment"])
    else:
        $ location = "이날 퇴근 후 · 회사 앞"
        d "오늘 잠깐 카페 갈까요? 유진 씨 얘기 더 듣고 싶어요."
        y "...네. 저도요. 저도 할 얘기, 오면서 세 번 연습했어요."
        $ location = "같은 저녁 · 회사 근처 카페"
        $ remember("yujin_r09_kept_appointment", "이날 새로 제안하고 동의한 카페 만남")
    if memory.get("yujin_support_overstep"):
        y "설명 마저 하게 해 주셔서 고마워요. 근데... 첫마디도 제 입으로 하고 싶었어요. 거기선 제 목소리가 저한테도 안 들렸거든요."
        $ progression_enter("yujin_r09.choice02")
        $ progression_checkpoint("yujin_r09.choice02")
        menu:
            "앞질러서 미안했다고 사과한다.":
                d "제가 너무 빨리 들어갔어요. 끝까지 듣기로 한 거 제가 어겼네요. 미안해요."
                y "도와주려던 건 알아요. 그래도 다음엔 잠깐 기다려 주세요. 저도 입 열려고 했어요."
                $ remember("yujin_support_repair_status", "agreed_pending_action")
                $ remember("yujin_support_followup", "자료와 질문 순서만 돕고 설명 요청을 기다림")
            "왜 급했는지 털어놓는다.":
                d "질문이 겹치니까 저도 좀 급했어요. 사실 제가 빨리 넘기고 싶었나 봐요."
                y "떨어도 끝까지 제가 말하고 싶었어요. 그걸 말씀드리고 싶어서 오늘 뵙자고 했어요."
                d "알아요. 이젠요. 다음엔 끼어들기 전에 유진 씨 얼굴부터 볼게요."
                $ remember("yujin_support_repair_status", "open")
                y "...그랬구나. 이유는 알겠어요. 근데 이유가 있어도, 서운한 건 서운해요."
            "다음엔 끼어들기 전에 묻겠다고 한다.":
                d "아까 고개도 안 돌리고 제가 먼저 말했더라고요. 다음엔 유진 씨가 쳐다볼 때까지 입 꾹 다물게요."
                y "네. 그거예요. 진짜 막히면 제가 도현 씨 쳐다볼게요. 그때만 와 주세요."
                $ remember("yujin_support_repair_status", "agreed_pending_action")
                $ remember("yujin_support_followup", "대신 요약하기 전 유진에게 범위를 물음")
    else:
        if memory["yujin_support_action"] == "agreed_summary":
            y "아까 딱 한 문장에서 멈춰 주셨잖아요. 덕분에 제가 바로 이어서 말했어요."
        else:
            y "자료가 그때그때 나와서 설명하기 편했어요. 제 차례 기다려 주신 것도요."
        $ progression_enter("yujin_r09.choice03")
        $ progression_checkpoint("yujin_r09.choice03")
        menu:
            "제일 말하고 싶었던 게 뭔지 묻는다.":
                d "유진 씨가 제일 설명하고 싶었던 데는요? 전 마지막 수정 얘기가 궁금했어요."
                y "맞아요! 그냥 예뻐서 고른 색은 아니거든요. 그 말까지 다 듣고 계셨네요~"
                $ remember("yujin_r09_evening", "intention")
            "필요하면 날 부르라고 한다.":
                d "더 필요하면 불러요. 어디까지 거들지는 유진 씨 손짓 보고 맞출게요."
                y "네. 그럼 제가 할 건 빨간 펜, 부탁할 건 파란 펜으로 표시해 올게요."
                $ remember("yujin_r09_evening", "ask")
            "설명 끝나고 눈 맞춘 게 좋았다고 한다.":
                d "설명 끝나고 이쪽 한번 보셨잖아요. 그때 저 꽤 뿌듯했는데요."
                y "전 끝났으니까 이제 웃어 주셔도 된다는 뜻이었어요. ...지금도요."
                $ remember("yujin_r09_evening", "look")
    "유진이 가방 지퍼를 닫았다. 나는 회사 메모를 접어 넣었다."
    y "오늘 회사 얘기는 여기까지요. 이젠 그냥... 도현 씨 보고 싶어서 나온 사람으로 있을래요."
    d "그럼 저도 하나만 물어볼게요. ...회사 밖에서는 말 좀 놓아도 돼요?"
    y "네. 도현 씨는 놓으세요. 저는 좀 걸릴 것 같아요. 지금도 입에 잘 안 붙어서요."
    d "유진 씨는 편한 대로 해. 나만 먼저 놓을게."
    "유진이 컵을 두 손으로 감쌌다. 한참 뒤에야 작게 웃었다."
    y "...방금 거, 한 번만 더 해 주세요. 귀가 못 따라갔어요."
    d "편한 대로 하라고. 이번 토요일엔 좀 오래 있어 줄래?"
    y "네. 이번엔 제가 보여 드릴 페이지도 가져갈게요~"
    # 이 뒤로 회사 밖·둘만 있을 때 도현은 유진에게 반말을 쓴다(유진은 존댓말 그대로).
    $ remember("yujin_informal", True)
    $ remember("yujin_r10_appointment", "같은 주 토요일 오후, 카페에서 개인 노트와 기록집 보기")
    dn "카페를 나서면서 한번 더 말을 놓아 봤다. 유진은 이번엔 바로 돌아봤다."
    $ award_once("yujin_R09", "yujin", 6)
    $ progression_note_ending()
    return

label yujin_r10:
    $ progression_enter("yujin_r10")
    $ progression_checkpoint("yujin_r10")
    if not dating or active_route != "yujin":
        $ progression_note_ending()
        return
    $ cream_focus = "yujin"
    $ chapter = "유진 R10 · 아직 남겨 둔 페이지"
    $ location = "목요일 퇴근 직전 · 사무실"
    call pc_chat("yujin", [("yujin", "다들 아직 안 나가네요… 같이 엘리베이터 타면 티 날 것 같아요."), ("dohyun", "그럼 내가 3분 먼저 내려갈게. 1층 로비 기둥 뒤에서 기다려도 돼?"), ("yujin", "네, 저도 가방 챙겨서 바로 따라갈게요. 어쩐지 스파이 된 기분이에요.")], when="목요일 오후 6:05")
    $ location = "목요일 퇴근길 · 골목 안 화방"
    "목요일 퇴근길. 유진이 '잠깐만 들러도 돼요?'라며 들어간 곳은 골목 안쪽의 오래된 화방이었다."
    "문을 열자마자 유진의 걸음이 달라졌다. 회사에서는 벽에 붙어 걷던 사람이 진열대 사이를 거침없이 지나갔다."
    y "면이 많은 건 물을 오래 머금어요. 빛이 번지는 데는 이 거친 게 좋고요. ...비싼 건요, 틀린 데까지 다 보여 줘요."
    d "말이 엄청 빨라졌어."
    "유진이 종이를 든 채 굳었다."
    y "...제가요?"
    d "응. 평소의 세 배쯤."
    y "아... 종이 얘기만 하면 그래요. 이상하죠."
    d "아니. 계속해 줘. 그 정직한 종이는 왜 안 사?"
    y "잘못 그은 데까지 다 보이면 아직은 겁나요. 언젠가 틀려도 괜찮아지면 그땐 살래요."
    "유진은 그 종이를 한참 만지다가 제자리에 내려놓았다. 대신 연필 두 자루를 샀다."
    y "하나는 도현 씨 거예요. 노트에 쓰실 때요. 이 연필은 지우개 자국이 덜 남아요."
    dn "연필을 한 자루 받았다. 다음엔 저 종이에 연필선이 어떻게 보이는지도 물어봐야지."
    $ location = "같은 주 토요일 오후 · 동네 카페"
    $ cg("yujin_r10")
    "유진이 개인 노트를 펼쳤다. 안쪽 주머니에서 지난 전시 티켓이 나왔다."
    dn "전시 티켓을 아직 갖고 있었다. 나도 지갑에 넣어 둔 걸 말할까 하다가 다음으로 미뤘다."
    y "이거 붙일 자리 정하려다가... 오늘 같이 보려고 아껴 뒀어요."
    if memory.get("yujin_r02_plan") == "follow":
        y "같은 방인데 빛이 다른 두 그림, 번갈아 보셨잖아요. 전 그 사이에 서 있던 게 생각나요."
    elif memory.get("yujin_r02_plan") == "window":
        y "창가 그림 보고 돌아왔을 때요. 처음 그림이 좀 달라 보였잖아요. 돌아가는 화살표도 그려 놨어요."
    elif memory.get("yujin_r02_plan") == "linger":
        y "첫 그림 앞에 오래 있었죠. 전 티켓 옆에 그 시간을 적어 두고 싶어요."
    else:
        y "전 티켓보다 옆에 어떤 말을 남길지가 더 어렵더라고요. 도현 씨는 뭘 적고 싶으세요?"
    d "표 옆에 그날 못 본 걸 적고 싶어. 아까 유진 씨 설명 듣고 보니까 의자만 기억나는 건 아니거든."
    y "그건... 티켓 옆에 그대로 적어도 돼요? 제 말인 척은 안 할게요~"
    "내가 웃으며 고개를 끄덕였다. 유진은 방금 들은 말을 날짜 아래에 적었다."
    $ remember("yujin_r10_ticket_note", "그날 표는 한 장인데 얘기는 자꾸 생긴다")
    "이번엔 내가 기록집 노트를 펼쳤다."
    if memory.get("yujin_r05_layout") == "photo_first":
        y "지난번 사진 먼저 보던 구성은 남겨 두셨네요. 이번엔 다음 장으로 넘어가는 게 궁금해요."
    elif memory.get("yujin_r05_layout") == "text_first":
        y "그 한 줄 읽고 사진 넘기던 순서요. 다음 페이지도 글부터일 필요는 없겠죠?"
    elif memory.get("yujin_r05_layout") == "spread":
        y "같이 놓고 보니까 빈 공간도 그림 같았어요. 다음 장은 좀 달라도 재밌겠어요."
    d "응. 아직 후보야. 오늘은 다음 페이지 같이 봐 줄래? 혼자 보니까 자꾸 첫 장으로 돌아가."
    "유진이 노트 두 권을 포개려다 내가 쓰던 노트를 다시 가운데 놓았다."
    y "또 첫 장으로 가시면 제가 여기 잡고 있을게요. 오늘은 다음 장도 보고 싶어요."
    $ progression_enter("yujin_r10.choice01")
    $ progression_checkpoint("yujin_r10.choice01")
    menu:
        "전시장 입구 긴 의자로 정한다.":
            d "난 그날 앉았던 의자. 사진은 다음에 찍고, 둘이 앉았던 날짜도 남기고 싶어."
            y "전 거기서 무슨 말 할지 고민하던 게 생각나요. 의자보다 옆자리가 더 신경 쓰였거든요."
            d "나도 조용해서 좋았다고만 할 뻔했네."
            y "그날도 그러셨어요? 저만 말 고민한 거 아니었네요~"
            "유진이 티켓을 노트 안쪽 주머니에 넣고 빈 페이지를 펼쳐 보였다."
            y "사진은 나중에 여기서 같이 봐요. 그때도 의자 얘기만 하시면 제가 캐물을 거예요."
            $ remember("yujin_r10_page", "entrance_bench")
            $ remember("yujin_r10_impression", "도현은 함께 앉은 날짜, 유진은 옆자리에서 고르던 다음 말")
        "사진 없이 그 한 문장만 놓는다.":
            d "난 방금 티켓 옆에 적은 말. 사진 없는 장도 하나 두고 싶어."
            "유진이 티켓 옆에 방금 적은 말을 읽었다가 내 빈 페이지를 봤다."
            y "제 노트에 제가 먼저 적었는데, 벌써 가져가세요?"
            d "원래 내가 한 말인데?"
            y "알아요~ 근데 이쪽에도 남겨 주세요. 그 말 듣고 오늘 여기서 적은 거니까요."
            "내가 유진의 노트를 돌려줬다. 유진은 같은 문장을 끝까지 한 번 더 읽었다."
            $ remember("yujin_r10_page", "one_sentence")
            $ remember("yujin_r10_impression", "도현은 오늘 고른 한 문장, 유진은 넘기기 전 머무는 시간")
        "빈칸을 남겨 두자고 한다.":
            d "난 이쪽에 빈칸 남길래. 다음에 같이 걷고 나서 적을 말도 있었으면 해서."
            y "여기엔 아직 아무것도 안 그릴게요. 나중에 같이 걷고 나서 도현 씨가 채우세요."
            d "그러다 다음에도 비어 있으면?"
            y "같이 걸었으면 괜찮아요. ...다녀와서 저보다 노트부터 펴시면 좀 삐칠 거고요~"
            d "그럼 노트는 가방 안에. 유진 씨랑 얘기하고 꺼낼게."
            $ remember("yujin_r10_page", "open_space")
            $ remember("yujin_r10_impression", "도현은 다음 만남 뒤 채울 빈칸, 유진은 기록보다 먼저 정하는 약속")
    $ remember("yujin_r10_booklet_state", "다음 페이지 후보를 고름, 촬영·책 전체 완성 아님")
    $ remember("yujin_r10_help_received", "유진이 독자로서 감상을 말하고 도현이 구성 후보를 선택함")
    "유진이 작업 수첩과 개인 노트를 따로 정리했다. 나는 정한 후보 옆에 오늘 날짜를 적고, 남은 노트 쪽으로 손을 뻗었다."
    y "잠깐만요, 그건 제 노트예요."
    "내가 겹쳐 둔 두 권 중 위쪽 것을 내려놓았다. 펼쳐진 장 구석에 ‘창가’ 서명이 든 스케치가 보였다. 유진이 노트를 얼른 가방에 넣었다."
    d "회사에서 그거 펼쳐 놓으면 들켜."
    y "그러니까 도현 씨 앞에서만 펼치는 거예요~ 오늘은 여기까지만요."
    y "...근데 들킬 뻔한 거, 좀 짜릿했어요. 내일은 음악 하나 어때요?"
    d "좋아. 나도 한 곡 가져올게."
    $ remember("yujin_r11_appointment", "다음 날 일요일 저녁, 유진 집에서 음악 추천을 나눔")
    y "그리고 저희 사귀는 거요. 지현 팀장님한테는 말씀드리고 싶어요. 회사 전체 말고 그분 한 명한테요."
    d "축하받고 싶어?"
    y "저도 한 번쯤 도현 씨 여자친구라고 말해 보고 싶어요. 가끔은 저만 아는 얘기 같아서요."
    $ progression_enter("yujin_r10.choice02")
    $ progression_checkpoint("yujin_r10.choice02")
    menu:
        "팀장님한테만 말하자고 한다.":
            d "응. 내일 같이 메시지 보낼까? 사귄다는 것까지만."
            y "좋아요. 축하받고 싶어서요. 나머지 얘기는 저희끼리만요."
            $ remember("yujin_publicity", "agreed_jihyun")
        "당분간 둘만 알자고 한다.":
            d "난 좀 더 둘만 알고 싶어. 나중에 다시 얘기해도 될까?"
            "유진은 바로 대답하지 않고 노트 귀퉁이를 접었다가 폈다."
            y "좀 아쉬워요. 저한테는 말하고 싶을 만큼 좋은 일이어서요."
            d "응. 숨기고 싶은 사람이라서 그런 건 아니야."
            y "네. 그럼 지금은 둘만 알아요. 그래도 이 얘기 나중에 제가 다시 해도 되죠?"
            $ remember("yujin_publicity", "private")
        "알리고 싶은 마음부터 듣는다.":
            d "왜 그렇게 말하고 싶어? ...아니, 그 표정 보니까 좀 알 것 같은데."
            y "좋아하는 사람 생겼다고 자랑하고 싶은 마음도 있어요. ...말로 하니까 더 부끄럽네요."
            d "그 마음은 좋아. 난 좀 더 익숙해지고 나서 같이 말하고 싶어."
            y "네. 지금은 도현 씨한테만 자랑한 걸로요~ ...서운한 건 좀 있는데, 그걸로 재촉하진 않을게요."
            $ remember("yujin_publicity", "private")
            $ remember("yujin_disclosure_reason_heard")
    dn "나는 그냥 묻어 두면 편할 줄 알았다. 듣고 보니 나중에 다시 내가 먼저 물어봐야 할 일이었다."
    $ award_once("yujin_R10", "yujin", 4)
    $ progression_note_ending()
    return

label yujin_r11:
    $ progression_enter("yujin_r11")
    $ progression_checkpoint("yujin_r11")
    if not dating or active_route != "yujin":
        $ progression_note_ending()
        return
    $ cream_focus = "yujin"
    $ chapter = "유진 R11 · 제안한 사람의 마음"
    $ location = "토요일 밤 · 각자의 집, 리아의 전화"
    "토요일 밤 열 시. 리아에게서 전화가 왔다. 받자마자 목소리가 높았다."
    r "[ri('도현아! ‘창가’ 새 그림 올라왔어. 이번엔 사람이 있어, 사람!', '도현 씨! ’창가’ 새 그림 올라왔어요. 이번엔 사람이 있어요, 사람!')]"
    "링크가 따라왔다. 창가에 앉은 뒷모습이었다. 어깨선과 손목시계가 낯익었다."
    r "[ri('맨날 창문이랑 컵만 그리던 사람인데. 연애하나 봐, 이 작가~', '맨날 창문이랑 컵만 그리던 사람인데. 연애하나 봐요, 이 작가~')]"
    d "[ri('...그런가.', '...그런가요.')]"
    r "[ri('근데 이 뒷모습 어디서 본 것 같단 말이지. 누구 닮았는데. 월요일에 사무실 가서 다 대 볼 거야!', '근데 이 뒷모습 어디서 본 것 같단 말이죠. 누구 닮았는데. 월요일에 사무실 가서 다 대 볼 거예요!')]"
    "전화를 끊자마자 유진에게서 메시지가 왔다. 사과하는 고양이 이모티콘 하나뿐이었다."
    dn "모르는 사람이라면 그냥 지나쳤을 텐데 나는 바로 알았다. 내 시계를 저렇게 자세히 봤구나."
    $ location = "다음 날 일요일 저녁 · 유진의 집"
    $ cg("yujin_r11")
    "유진이 작은 음악 기기 옆을 비우고 컵 두 개를 가져왔다. 나는 골라 온 곡 이름을 적었다."
    dn "그림에 그려진 시계를 차고 왔다. 알아보면 어제 얘기부터 해 볼 생각이었다."
    if memory.get("yujin_publicity") == "agreed_jihyun":
        "어제 정한 대로, 지현에게 같이 메시지를 보냈다."
        $ location = "같은 일요일 저녁 · 지현에게 함께 보낸 개인 메시지"
        call phone_deliver("yujin_disclosure_1", "dohyun", "팀장님, 저희 둘이 사귀게 됐어요. 유진 씨랑 같이 보내는 거예요. 다른 분들께는 아직 말하지 말아 주세요.", contact="jihyun")
        call phone_deliver("yujin_disclosure_2", "jihyun", "두 사람 축하해.\n직접 얘기할 때까지 나도 말 안 할게", contact="jihyun", important=True)
        call phone_deliver("yujin_disclosure_3", "jihyun", "유진 씨가 정한 문장이지? 오늘은 수정 의견 안 달게. 좋은 저녁 보내 :)", contact="jihyun")
        $ remember("yujin_disclosed_to", "jihyun")
        $ phone_active_contact = "yujin"
        $ location = "같은 일요일 저녁 · 유진의 집"
        y "답장 오기 전까지 화면만 봤네요. ...이제 노래 고를까요?"
        d "응. 오늘 수정 의견은 안 온다고 했으니까."
    else:
        "유진은 컵을 내려놓고 휴대폰을 뒤집어 뒀다."
        y "오늘은 저희끼리만 아는 저녁이네요. 들려드리려고 아껴 둔 게 있어요."
    y "제 추천은 ‘창가에 남은 오후’예요. 피아노랑 기타가 조용히 이어져요. 그림 그리기 전에 듣는 곡이에요."
    d "난 ‘한 정거장 더’. 기타랑 가벼운 리듬이 있어서 걸을 때 듣고 싶었어."
    $ progression_enter("yujin_r11.choice01")
    $ progression_checkpoint("yujin_r11.choice01")
    menu:
        "유진의 잔잔한 곡부터 듣는다.":
            "유진이 고른 곡을 들었다. 유진은 컵을 쥔 채 내가 뭐라고 할지 기다렸다."
            d "난 마지막 음이 남는 게 좋네. 끝나기 전에 좀 더 앉아 있고 싶어져."
            "곡이 끝났는데 유진의 손은 재생 버튼 옆에 남아 있었다."
            y "한 번 더 들어도 돼요? 이번엔 마지막 음에서 도현 씨 표정도 보려고요."
            d "나도. 아까는 곡 얘기 생각하느라 유진 씨를 늦게 봤어."
            $ remember("yujin_r11_music", "yujin_calm")
            $ remember("yujin_r11_heard", ["창가에 남은 오후"])
            $ remember("yujin_r11_music_impression", "도현은 마지막 음 뒤 머무는 시간, 유진은 다음 선을 생각하는 여백")
        "내 경쾌한 곡부터 듣는다.":
            "내가 가져온 곡을 함께 들었다. 유진이 리듬을 따라 손가락을 조금 움직였다."
            d "난 이 부분에서 한 정거장 더 걸어도 되겠다 싶었어."
            y "전 누굴 만나러 가는 길 같아요. 도현 씨 생각하면서 들으니까 약속에 늦으면 안 될 것 같고요~"
            d "늦지는 마. 기다리는 사람 마음도 생각해 주고."
            y "오늘은 제가 집에서 기다렸는데요? 다음엔 제가 찾아갈게요~"
            $ remember("yujin_r11_music", "dohyun_bright")
            $ remember("yujin_r11_heard", ["한 정거장 더"])
            $ remember("yujin_r11_music_impression", "도현은 더 걷고 싶은 길, 유진은 누군가를 만나러 가는 걸음")
        "한 곡씩 번갈아 듣는다.":
            "유진의 곡을 들은 뒤 내가 고른 곡으로 바꿨다. 곡 이름 옆에 듣고 싶은 순간을 하나씩 적었다."
            d "만나러 갈 땐 내 곡, 돌아와서 좀 더 있을 땐 유진 씨 곡."
            y "전 기다릴 땐 조용한 쪽이요. 만나러 나갈 때는 도현 씨 곡 틀어 보고 싶어요."
            d "그럼 오늘 내 곡 차례는 이미 지났네."
            "유진이 재생 목록의 다음 곡을 내 쪽으로 돌려 보여 줬다."
            y "네. 다음 곡은 아직 남았어요. 도현 씨도... 좀 더 계셔야 하고요~"
            $ remember("yujin_r11_music", "both")
            $ remember("yujin_r11_heard", ["창가에 남은 오후", "한 정거장 더"])
            $ remember("yujin_r11_music_impression", "둘이 만남 전 걸음과 만남 뒤 머무는 시간을 다르게 골랐음")
    $ remember("yujin_r11_music_shared")
    "유진이 곡 이름 옆 메모를 내 쪽으로 돌렸다. 나는 다음 주 일정이 적힌 작은 수첩을 펼쳤다."
    d "월요일부터 수요일까지 외근이야. 저녁엔 정리할 게 남아서 평소처럼 만나긴 어렵겠어."
    y "저도 수요일까지 납품 마감이에요. 보고 싶은 날이랑 시간 되는 날이 꼭 같지는 않네요."
    d "그럼 짧게라도 연락할게. 답장은 편할 때 하고."
    y "네. 목요일엔 제가 시간 여쭤볼게요. 그때까진 좀 기다리는 걸로요~"
    $ remember("yujin_r11_busy_plan", "월~수 도현 외근·유진 납품 마감, 목요일 만남은 다시 확인하기로 함")
    dn "기다리라는 말이 싫지 않았다. 기다릴 날짜를 주는 사람이니까."
    $ award_once("yujin_R11", "yujin", 0)
    $ progression_note_ending()
    return

label yujin_r12:
    $ progression_enter("yujin_r12")
    $ progression_checkpoint("yujin_r12")
    if not dating or active_route != "yujin":
        $ progression_note_ending()
        return
    $ chapter = "유진 R12 · 먼저 잡은 재회"
    $ location = "그 일요일 낮 · 독립출판 행사장"
    "음악을 나누기로 한 그 일요일 낮. 저녁 약속 전에 유진이 '혹시 시간 되시면'이라며 보낸 주소는 작은 독립출판 행사장이었다. 구석 부스에 '창가'라는 팻말이 있었고, 작가석에는 고양이 가면을 쓴 사람이 앉아 있었다."
    "내가 엽서 한 장을 집자 가면 속의 어깨가 굳었다."
    d "이거 한 장 주세요. 사인도요."
    "가면을 쓴 작가가 고개를 세게 저었다. 그러고는 펜을 들어 엽서 뒷면에 뭔가를 적었다. '사인은 회사에서 해 드릴게요. 가세요, 빨리.'"
    "옆 부스 사람이 말을 걸었다. '창가 님, 오늘 거의 다 나갔네요. 실물은 처음 뵙는데 목소리도 안 내세요?' 가면이 끄덕였다."
    "나는 엽서 값을 내고 한 걸음 물러섰다. 줄 선 사람들이 그림을 보며 수군거렸다. '이 빛 봐.' '이 사람 그림은 조용해서 좋아.'"
    dn "가면 뒤에서 유진이 어떤 얼굴을 하고 있을지 안다. 그 얼굴을 아는 사람이 이 행사장에 나 하나라는 게, 좀 미안할 만큼 좋았다."
    "행사장을 나와 모퉁이를 돌았을 때 휴대폰이 울렸다."
    "휴대폰 화면에 유진의 메시지가 떠 있었다. '진짜 와 주실 줄 몰랐어요. 고마워요. 가면 쓰길 잘했어요. 계속 웃음이 나서요.'"
    "나는 '오늘 잘 팔렸던데. 축하해, 창가 님'이라고 답장을 보냈다."
    "답은 바로 왔다. '그렇게 부르지 마세요... 한 번만 더 불러 주세요.'"
    $ location = "다음 날 월요일 저녁 · 각자의 일정, 개인 메시지"
    call phone_deliver("yujin_r12_mon", "dohyun", "외근 끝나고 정리 중이야\n아까 지나간 길에 유진 씨 생각나는 창문이 있었어. 다음에 얘기해 줄게", contact="yujin")
    call phone_deliver("yujin_r12_mon_y", "yujin", "아직 작업실이에요. 무슨 창문이었어요?\n제 생각났다는 데서 두 번 읽었어요. 오늘 좀 듣고 싶었거든요", contact="yujin")
    $ location = "화요일 밤 · 각자의 집, 개인 메시지"
    if memory.get("yujin_r11_music") == "yujin_calm":
        call phone_deliver("yujin_r12_tue", "yujin", "지난번 같이 들은 '창가에 남은 오후'요\n마지막 음 들을 때 옆자리 생각이 나네요. 오늘은 곡 끝나면 쉬려고요", contact="yujin")
    elif memory.get("yujin_r11_music") == "dohyun_bright":
        call phone_deliver("yujin_r12_tue", "yujin", "같이 들은 '한 정거장 더' 다시 들었어요\n오늘은 한 정거장 더 말고 바로 집에 왔지만요~ 다음엔 만나러 갈 때 틀어 볼래요", contact="yujin")
    elif memory.get("yujin_r11_music") == "both":
        call phone_deliver("yujin_r12_tue", "yujin", "번갈아 들은 두 곡 중에 오늘은 조용한 쪽이요\n만나러 가는 날엔 도현 씨 곡 고르기로 한 거 기억해요", contact="yujin")
    else:
        call phone_deliver("yujin_r12_tue", "yujin", "오늘은 해 지기 전에 집에 왔어요. 창가에 빛이 아직 남아 있더라고요\n다음에 만나면 도현 씨 외근 얘기부터 듣고 싶어요", contact="yujin")
    call phone_deliver("yujin_r12_tue_d", "dohyun", "나도 오늘은 여기까지만 할게. 만나서 얘기할 건 남겨 두고\n잘 자 유진 씨", contact="yujin")
    $ location = "수요일 저녁 · 각자의 집, 개인 메시지"
    call phone_deliver("yujin_r12_invite", "yujin", "납품 끝났어요!!\n내일 저녁에 만나요. 전 여섯 시 반부터 돼요. ...보고 싶어요", contact="yujin", important=True)
    $ phone_context = "yujin_r12_reunion_reply"
    $ progression_enter("yujin_r12.choice01")
    $ progression_checkpoint("yujin_r12.choice01")
    call screen office_phone(replies=[("cafe1830", "목요일 여섯 시 반, 카페에서 만나자고 한다."), ("cafe19", "목요일 일곱 시가 편하다고 제안한다."), ("bookshop1830", "목요일 여섯 시 반, 서점 앞에서 만나자고 한다.")])
    $ remember("yujin_r12_reunion_reply", _return)
    $ phone_context = None
    if memory["yujin_r12_reunion_reply"] == "cafe19":
        $ remember("yujin_r12_appointment", "목요일 저녁 일곱 시 · 회사 근처 카페")
        call phone_deliver("yujin_r12_reply", "dohyun", "난 일곱 시가 편해. 회사 근처 카페에서 볼까?\n보고 싶었어", contact="yujin")
    elif memory["yujin_r12_reunion_reply"] == "bookshop1830":
        $ remember("yujin_r12_appointment", "목요일 저녁 여섯 시 반 · 동네 서점 앞")
        call phone_deliver("yujin_r12_reply", "dohyun", "여섯 시 반 좋아\n이번엔 서점 앞에서 볼까? 얼굴 보고 조금 걷고 싶어", contact="yujin")
    else:
        $ remember("yujin_r12_appointment", "목요일 저녁 여섯 시 반 · 회사 근처 카페")
        call phone_deliver("yujin_r12_reply", "dohyun", "여섯 시 반에 카페에서 봐. 나도 기다리고 있었어", contact="yujin")
    call phone_deliver("yujin_r12_confirm", "yujin", "네!! 달력 말고 이제 도현 씨 얼굴 보러 갈게요~\n내일 만나요", contact="yujin")
    $ location = memory["yujin_r12_appointment"]
    $ cream_focus = "yujin"
    $ date_outfit_on("yujin")
    "약속한 곳에 유진이 와 있었다. 나를 보자 들고 있던 가방을 양손으로 고쳐 잡았다."
    dn "나 먼저 인사해야지 했는데, 주머니에서 손부터 빼는 데 한참 걸렸다."
    y "문자로는 할 말 많았는데... 일단 인사부터요. 보고 싶었어요."
    d "나도. 말 고르다 또 늦어지기 전에 말할게."
    if memory.get("yujin_r11_music") == "yujin_calm":
        y "혼자 그 곡 들을 땐 옆자리가 비어 있었는데, 오늘은 도현 씨가 있네요. 좀 더 같이 있고 싶어요."
    elif memory.get("yujin_r11_music") == "dohyun_bright":
        y "오늘은 그 곡 들으면서 만나러 왔어요. 한 정거장 더 걸으면 늦을까 봐 딱 여기까지만요~"
    elif memory.get("yujin_r11_music") == "both":
        y "만나러 오는 곡 순서는 지났어요. 이젠... 같이 있는 곡 틀어도 되죠?"
    "자리를 잡고 월요일에 본 창문과 이번 주 얘기를 짧게 나눴다. 유진이 작업 수첩을 꺼내려다 멈췄다."
    if memory.get("yujin_support_overstep"):
        if memory.get("yujin_support_repair_status") == "open":
            y "그날 제 설명 중간에 끼어드신 거요. 아직 맘에 걸려요. 내일도 검토잖아요. 그 전에 한 번만 더 얘기해요."
        else:
            y "기다려 주기로 하신 거, 기억하시죠? 내일은 검토 시간이 반밖에 안 돼요. ...또 떨리겠죠."
    elif memory.get("yujin_support_action") == "agreed_summary":
        y "지난번 그 한 문장, 좋았어요. 근데 내일은 시간이 반이라... 또 떨릴 것 같아요."
    elif memory.get("yujin_support_action") == "materials":
        y "내일도 제가 설명할래요. 근데 시간이 지난번의 반이래요. ...그건 좀 무서워요."
    else:
        y "내일 검토 하나 있거든요. 짧아요. 이번엔 제가 먼저 부탁해도 돼요?"
    $ progression_enter("yujin_r12.choice02")
    $ progression_checkpoint("yujin_r12.choice02")
    menu:
        "필요한 도움을 듣고 내일 맞추자고 한다.":
            d "그럼 내일 아침 십 분만 일찍 와. 첫 장 펴 놓고 한 번만 같이 넘겨 보자."
            y "네. 오늘은 그 약속까지만요. 나머진... 오늘은 그냥 도현 씨 보고 싶어서 나왔어요."
            $ remember("yujin_r12_support_request", "내일 시작 전 유진의 설명 범위와 자료·질문 순서를 확인")
            if memory.get("yujin_support_overstep") and memory.get("yujin_support_repair_status") == "open":
                $ remember("yujin_support_repair_status", "agreed_pending_action")
        "약속은 그대로, 세부는 내일 정하자고 한다.":
            d "기억할게. 내일 일은 내일 유진 씨가 정해. 난 옆에 있을게."
            y "네. 그 얘긴 내일 할게요. 오늘은 만나서 좋단 말을 좀 더 하고 싶어요."
            $ remember("yujin_r12_support_request", "기존 기록을 보존하고 구체적 지원 범위는 내일 다시 합의")
        "부탁한 만큼만 돕겠다고 한다.":
            d "막히면 나 쳐다봐. 그때만 한 문장 거들게."
            y "네. 한 문장만요. 그다음은 다시 제 거예요."
            $ remember("yujin_r12_support_request", "부탁받은 요약 범위를 먼저 확인하고 유진이 답을 이어감")
            if memory.get("yujin_support_overstep") and memory.get("yujin_support_repair_status") == "open":
                $ remember("yujin_support_repair_status", "agreed_pending_action")
    "아직 하지 않은 내일 일은 수첩에 남겼다. 유진이 가방을 닫고 몸을 내 쪽으로 돌렸다."
    y "이제 그 창문 얘기요. 제 생각났다는 부분은 좀 자세히 들려주세요~"
    d "빛보다 유진 씨가 생각난 건 맞아. 유진 씨라면 어디서 멈춰 볼지 궁금했거든."
    "그날 얘기를 나누고 저녁을 먹었다. 유진은 평소와 다른 옷소매를 한번 내려다봤다."
    y "오늘 옷도 좀 오래 골랐어요. 알아봐 달라고 말하려니까... 지금이 더 부끄럽네요."
    d "알아봤어. 예쁘다는 말부터 하고 싶었는데 인사가 튀어나와 버렸네."
    "유진은 소매를 만지던 손을 내려놓고 내 눈을 마주 봤다."
    y "그 말은 지금 들어도 좋아요. ...이번엔 제가 안 피했네요. 도현 씨가 먼저 보셨는데~"
    d "졌네. 근데 다시 봐도 돼?"
    y "네. 오늘은 저도 더 보고 싶어요. ...집에 들르실래요?"
    $ progression_enter("yujin_r12.choice03")
    $ progression_checkpoint("yujin_r12.choice03")
    menu:
        "나도 더 함께 있고 싶다고 답한다 — 친밀한 장면으로 이어짐.":
            d "응. 오늘은 나도 더 같이 있고 싶어."
            $ location = "같은 목요일 밤 · 유진의 집"
            "함께 집에 들어와 가방을 내려놨다. 유진은 할 말을 찾는 대신 나를 바라봤다."
            call event_sequence("yujin_r12", "special")
            if not event_main_reached:
                "(장면 생략 · 시간이 흐릅니다.)"
            $ begin_after_rig("yujin", "r12", "special")
            $ remember("yujin_r12_intimacy", "shared")
            y "어제는 말 다 쓰고 나서도 보내기를 못 눌렀거든요. 오늘은 그냥 옆에 있네요."
            d "나도. 지금은 답장 고를 시간도 필요 없네."
            $ end_after_rig()
        "오늘은 집에 간다.":
            $ location = "같은 목요일 밤 · 정류장"
            d "오늘은 집에서 쉴게. 다음엔 막차 시간 안 보고 올게."
            y "네. 저도 오늘 좋았어요. 도착하면 톡 주세요. 안 주시면... 제가 먼저 보낼 거예요."
            "정류장에서 인사를 나눴다."
            $ remember("yujin_r12_intimacy", "deferred")
        "조금 더 걷고 각자 쉰다.":
            $ location = "같은 목요일 밤 · 유진의 집 앞"
            d "오늘은 좀 더 걷고 싶어. 집 앞까지 얘기하면서 가도 될까? 그다음엔 각자 쉬고."
            y "좋아요. 다음 모퉁이까진 제가 말할래요~"
            "유진의 집 앞까지 함께 걸었다. 현관 앞에서 인사한 뒤 나는 돌아갔다."
            $ remember("yujin_r12_intimacy", "walk")
    $ remember("yujin_r12_reunion_kept", memory["yujin_r12_appointment"])
    $ remember("yujin_r12_complete")
    dn "오늘 할 말은 웬만큼 다 한 줄 알았다. 헤어지고 나니까 내일 몇 시에 볼지부터 궁금했다."
    $ date_outfit_off("yujin")
    $ award_once("yujin_R12", "yujin", 4)
    $ progression_note_ending()
    return
