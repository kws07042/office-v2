label seoyun_r05:
    $ progression_enter("seoyun_r05")
    $ progression_checkpoint("seoyun_r05")
    if not dating or active_route != "seoyun":
        $ progression_note_ending()
        return
    $ chapter = "서윤 R05 · 단골이 되는 순서"
    $ location = "고백 다음 날 토요일 오후 두 시 · " + {"bookcafe": "서점 안 북카페", "walk": "강변 산책길"}.get(memory.get("seoyun_next_date_plan"), "골목 카페")
    s "오늘 약속, 달력에 네 이름으로 적었어. ‘볼일’이라고 썼다가 고쳤고."
    dn "나도 달력에는 그냥 ‘두 시’라고만 써 놨는데. 이따 집에서 바꿔야겠다."
    d "제 이름 적을 땐 좀 웃으셨어요?"
    s "그건 안 보여 주지~ 대신 지금 내 얼굴 보면 비슷할걸."
    if memory["seoyun_next_date_plan"] == "bookcafe":
        "서점에서 만나 안쪽 북카페에 앉았다. 문이 열릴 때마다 작은 종이 울렸다."
        s "이 자리 자꾸 오면 책보다 사람 기다리는 단골 되겠다."
        d "전 그 이유도 좋아요. 오늘은 문 열릴 때마다 서윤 씨부터 찾았고요."
        $ remember("seoyun_r05_place", "작은 종이 울리는 북카페")
    elif memory["seoyun_next_date_plan"] == "walk":
        "강변 입구에서 만나 내가 궁금했던 낮은 다리까지 걸었다. 돌아오는 길에 골목 카페에 들렀다."
        s "오늘은 네가 어디서 멈추나 보면서 왔어. 난간 그림자는 나도 그냥 지나칠 뻔했네."
        d "다음에 혼자 와도 오늘 본 데서 한 번 더 멈출 것 같아요."
        $ remember("seoyun_r05_place", "강변의 낮은 다리와 돌아오는 골목 카페")
    else:
        "서점 앞에서 만나 오늘은 골목 안쪽으로 걷기로 했다. 작은 카페의 그늘진 창가가 마음에 들어 앉았다."
        s "아무것도 안 정하고 오니까 네가 창가 찾는 것도 보네."
        d "서윤 씨가 여기서 걸음 늦추시는 것도 보고요."
        $ remember("seoyun_r05_place", "함께 고른 골목 카페의 그늘진 창가")
    if memory.get("seoyun_r03_affection") == "hug":
        s "수요일에 인사하고 헤어졌을 때 있지. 그 뒤로 네 다음 말이 계속 궁금했어."
    elif memory.get("seoyun_r03_affection") == "hand":
        s "수요일엔 손만 잡고 인사했지. 오늘은 헤어질 시간까지 천천히 써 보자."
    else:
        s "수요일에 또 오고 싶다고 했잖아. 진짜 오니까 또 좋네."
    if memory.get("seoyun_first_kiss"):
        d "어젠 카페 나와서도 자꾸 웃었어요. 오늘은 좀 덜 들킬 줄 알았는데요."
        s "지금도 다 보여~ 나도 거울 봤으면 똑같았을걸."
    else:
        s "어제 네가 편한 만큼만 말해 준 것도 좋았어. 오늘 인사는 미리 정하지 말자."
    "함께 주문한 과자가 나왔다. 서윤이 컵을 내려놓자 창가 그림자가 잔받침 위에 걸렸다. 내가 노트를 꺼내자 서윤도 그 모서리를 봤다."
    s "뭐 적으려고? 잠깐, 나도 여기서 하나 찾아볼래. 답은 네 거 먼저 듣고~"
    $ progression_enter("seoyun_r05.choice01")
    $ progression_checkpoint("seoyun_r05.choice01")
    menu:
        "문 여닫는 소리를 적는다.":
            "나는 문 여닫는 소리와 탁자에 컵을 내려놓는 소리를 메모했다."
            d "문 닫히고 컵 내려놓는 소리까지 붙어 있었어요. 누가 혼자 앉는 줄 알았고요."
            $ silk_sfx("cup_down")
            "서윤이 컵을 들어 잔받침에 가볍게 내려놓았다."
            s "이 소리 다음엔 혼자 남은 자리가 생각나네."
            d "전 막 사람이 앉은 쪽이요."
            s "그러네. 앞에 사람이 있으면 또 무슨 말을 할까 기다리게 돼."
            $ remember("seoyun_r05_subject", "사람이 다녀간 뒤 남는 작은 소리")
            $ remember("seoyun_r05_impression", "소리 뒤에 잠깐 혼자 남은 자리")
        "빛과 그늘이 갈리는 자리를 적는다.":
            "나는 빛이 걸린 모서리를 손으로 가리켰다. 아직 사진은 찍지 않았다."
            d "환한 데보다 여길 먼저 보고 싶어요. 다음엔 카메라도 가져올래요."
            "서윤이 손을 조금 옮겨 모서리의 그림자를 바꿨다."
            s "이러면 다음에 카메라 가져왔을 때랑 달라지겠다."
            d "그때도 여기 계셔야겠네요. 같은 그림자 만들어 주시려면요."
            s "...사진 후보 찾다가 사람까지 예약하네?"
            $ remember("seoyun_r05_subject", "그늘과 빛이 만나는 모서리, 촬영 전 후보")
            $ remember("seoyun_r05_impression", "그늘 쪽에 앉은 사람의 시선이 궁금함")
        "또 와서 앉고 싶은 이유를 적는다.":
            d "‘한 번 더 앉아도 되는 곳.’ 지금은 이렇게 남길래요."
            s "한 번 더? 난 벌써 다음 잔 생각하고 있었는데."
            d "저도 한 잔 더 마시고 싶어요. 이번엔 제가 시킬게요."
            s "벌써 시키게? 계속 앉아 있겠다는 말로 들을게~"
            $ remember("seoyun_r05_subject", "한 번 더 앉아도 되는 곳이라는 메모")
            $ remember("seoyun_r05_impression", "스스로 다시 오고 싶은 느낌")
    "내가 노트를 넣자 서윤이 접시의 마지막 과자를 가리켰다."
    s "아까부터 저거 양보하는 중이었어?"
    d "아뇨. 서윤 씨 드시는 속도 보고 있었어요. 제 몫이 남나 해서요."
    s "그럼 서로 먹고 싶었던 거네~ 반 나눌까?"
    $ cg("seoyun_r05")
    "반으로 가르자 한쪽이 훨씬 커졌다. 서윤이 큰 쪽을 집으려다 멈췄다."
    d "그거 드세요. 방금은 진짜 양보예요."
    s "...이렇게 말하면 작은 쪽 집으려고 했다는 변명도 못 하겠네."
    "서윤이 큰 조각을 먹었다. 내가 내 몫을 집자, 서윤은 이번엔 말 대신 접시를 가까이 밀어 줬다."
    dn "이번엔 작은 조각부터 집었다. 다음엔 두 개 시켜야겠다."
    $ location = "그날 밤 · 각자의 집, 개인 메시지"
    call phone_deliver("seoyun_r05_x1", "seoyun", "달력에 다음 약속도 적었어\n이번엔 처음부터 네 이름으로", contact="seoyun")
    call phone_deliver("seoyun_r05_x2", "dohyun", "전 휴대폰 배경에 적을까 봐요", contact="seoyun")
    call phone_deliver("seoyun_r05_x3", "seoyun", "그럼 회의실에서 휴대폰 뒤집어 둬야겠다~ ㅋㅋ", contact="seoyun")
    $ award_once("seoyun_R05", "seoyun", 4)
    $ progression_note_ending()
    return

label seoyun_r06:
    $ progression_enter("seoyun_r06")
    $ progression_checkpoint("seoyun_r06")
    if not dating or active_route != "seoyun":
        $ progression_note_ending()
        return
    $ chapter = "서윤 R06 · 우리 얘기부터 정하자"
    $ location = "화요일 오후 · 디자인 작업 공간"
    y "도현 씨, 이거 서윤 언니 책상 밑에 떨어져 있었어요."
    "유진이 내민 건 서점 책갈피였다. 뒷면에 서윤의 글씨로 날짜와 가게 이름이 적혀 있었다. 전에 우리가 약속을 잡았던 북카페였다."
    y "언니 원래 책갈피에 뭘 안 쓰거든요. 요즘은... 점심 먹다가 혼자 웃기도 해요."
    d "...제가 전해 드릴게요."
    y "언니 자리 비어 있어서요. ...도현 씨가 더 빨리 전해 주실 것 같아서요."
    dn "책갈피 뒤에 적힌 날짜를 보고 알았다. 내가 같이 있었던 날이다."
    call pc_chat("seoyun", [("dohyun", "유진 씨가 서윤 씨 책상 밑에서 북카페 책갈피 주워서 저한테 줬어요."), ("seoyun", "어머, 하필 유진이가? 날짜 적힌 뒷면도 봤대?"), ("dohyun", "글쎄요, '요즘 점심 먹다가 혼자 웃으신다'고 하던데요?"), ("seoyun", "야, 도현아. 너 지금 놀리는 거지? 수요일 저녁에 보자, 아주 혼날 줄 알아~")], when="화요일 오후")
    call office_secret_tryst_r06("seoyun")
    $ location = "다음 주 수요일 저녁 · 동네 식당"
    s "아까 네가 부르는 말 못 들었어. 메뉴 보느라."
    dn "조금 전엔 나도 목소리가 너무 작았다. 오늘은 제대로 불러 봐야지."
    d "서윤 선배요."
    s "응. 잘 들리네. ...둘이 있을 땐 다른 것도 좀 기대했어."
    d "전 좀 더 생각해 봐야겠는데요. 그래도 한번 불러 보고 싶어요."
    $ progression_enter("seoyun_r06.choice01")
    $ progression_checkpoint("seoyun_r06.choice01")
    menu:
        "‘서윤 누나’라고 불러 본다.":
            d "서윤 누나. 둘이 있을 땐 이렇게 불러도 돼요?"
            s "응. 방금 대답 한 번 더 하게 만들고 싶은데?"
            $ remember("seoyun_private_name", "서윤 누나")
        "‘서윤 씨’가 좋다고 한다.":
            d "전 ‘서윤 씨’가 좋아요. 처음부터 그렇게 불렀는데, 지금 부르면 좀 다르기도 하고요."
            s "좋아. 그런 뜻으로 부르면 나도 몇 번이고 돌아보게 되겠네."
            $ remember("seoyun_private_name", "서윤 씨")
        "아직은 ‘서윤 선배’, 대신 보고 싶다고 말한다.":
            d "아직은 서윤 선배라고 부르는 게 편해요. 그래도 보고 싶어서 부를 땐 꼭 그렇게 말할게요."
            s "좋아. 대신 선배가 밥 먹자고 하면 회의 들어가는 얼굴로 오진 마~"
            $ remember("seoyun_private_name", "서윤 선배")
    s "난 둘이 있을 땐 도현아, 하고 부르고 싶어. 회사에선 도현 씨고."
    d "좋아요. 지금 한번 불러 주세요. 메뉴판 말고 저 보면서요."
    s "도현아."
    "내가 대답하자 서윤은 주문하려던 메뉴 이름을 잠깐 잊었다."
    s "...이상하네. 부르는 쪽이 덜 떨릴 줄 알았는데."
    $ progression_enter("seoyun_r06.choice02")
    $ progression_checkpoint("seoyun_r06.choice02")
    menu:
        "장난은 좋지만 진심은 진짜로 말해 달라고 한다.":
            d "장난 주고받는 건 좋아요. 좋아한다는 말은 진심인 걸 알게 해 주세요."
            s "응. 좋아해."
            d "...그렇게 바로 말씀하실 줄은 몰랐는데."
            s "장난 빼 달라며. 다음엔 네가 해~"
            $ remember("seoyun_expression", "sincere_first")
        "사람 많은 데선 조용히 하자고 한다.":
            d "둘만 있을 땐 괜찮아요. 사람 많을 때는 좀 조용히 표현하고 싶어요."
            "서윤이 메뉴판을 세워 놓고 그 너머로 목소리를 낮췄다."
            s "그럼 지금은 이 정도? 좋아해."
            d "크기만 줄이셨네요."
            s "응. 내용은 같은데~"
            $ remember("seoyun_expression", "quiet_public")
        "그때그때 좋고 싫은 걸 말하자고 한다.":
            d "제가 웃었다고 다 괜찮은 줄 알진 마세요. 좋은 것도 불편한 것도 말할게요."
            s "응. 나도 재미없는 농담엔 안 웃어 줄게."
            d "갑자기 오늘이 어려워지는데요."
            s "지금 건 좀 웃겼어~"
            $ remember("seoyun_expression", "say_each_time")
    "주문한 음식이 나왔다. 서윤은 자기 접시의 새우를 말없이 내 접시로 옮겼다. 내가 쳐다보자 어깨를 으쓱했다."
    s "난 이 집 소스가 좋아서 이걸 시켜. 새우는 네가 좋아하잖아~"
    d "삼 년 동안은 어떻게 하셨어요?"
    "말해 놓고 아차 싶었다. 서윤은 젓가락을 멈추지 않았다."
    s "아까워도 남겼지. ...그 정도는 물어봐도 돼. 나 그렇게 약하진 않아."
    dn "괜찮다는 말 듣자마자 나까지 괜찮다고 해 버릴 뻔했다."
    "서윤이 내 이름을 한 번 더 불렀다. 이번엔 주문 때문이 아니었다."
    s "도현아. ...그냥. 연습."
    s "회사엔 아직 둘만 아는 걸로. 누가 물어도 네 얘기까지 내가 꺼내진 않을게."
    s "피칭 끝날 때까진 특히 조용히. 상대 회사 쪽에... 아는 사람이 좀 있어."
    d "아는 사람이요?"
    s "응. 나중에 얘기할게. 오늘은 그 얘기로 이 시간 쓰기 싫어."
    $ remember("seoyun_pitch_secrecy", "피칭이 끝날 때까지 교제를 회사에 알리지 않기로 함, 상대 회사에 아는 사람이 있다고만 말함")
    $ remember("seoyun_publicity", "private")
    $ remember("seoyun_public_boundary", "교제 공개는 나중에 두 사람이 합의, 사적인 내용은 공유하지 않음")
    d "좋아요. 다음 토요일 저녁은 제가 만나자고 할게요."
    s "응. 그럼 이번엔 내가 기다렸다는 말부터 할 수 있겠네."
    dn "기다렸다는 말부터 하겠다고 했다. 다음 약속이 벌써 기다려졌다."
    $ location = "같은 날 밤 · 각자의 집, 개인 메시지"
    call phone_deliver("seoyun_r06_m1", "seoyun", "오늘 소감\n회사 메신저 프사 바꾸려다 참았어. 티 날까 봐 ㅋㅋ", contact="seoyun")
    call phone_deliver("seoyun_r06_m2", "dohyun", "무슨 사진으로 바꾸려고 하셨는데요?", contact="seoyun")
    call phone_deliver("seoyun_r06_m3", "seoyun", "그것도 비밀~\n피칭 끝나면 알려 줄게. 그때까지 궁금해해 줘", contact="seoyun")
    $ award_once("seoyun_R06", "seoyun", 6)
    $ progression_note_ending()
    return

label seoyun_private_evening(slot, outfit):
    $ progression_enter("seoyun_private_evening.choice01." + slot)
    $ progression_checkpoint("seoyun_private_evening.choice01." + slot)
    # 같은 도입이 R07·R12·R15에서 세 번 반복되지 않도록 슬롯마다 선택지와 첫 대사를 바꾼다.
    $ seoyun_pe_caption = {"r07": "나도 같이 밤을 보내고 싶다고 답한다 — 친밀한 장면으로 이어짐.", "r12": "오늘은 집에 갈 생각이 없다고 말한다 — 친밀한 장면으로 이어짐."}.get(slot, "장난으로 넘기기 전에 진심으로 붙잡는다 — 친밀한 장면으로 이어짐.")
    menu:
        "[seoyun_pe_caption]":
            if slot == "r07":
                d "저도요. 오늘은 더 같이 있고 싶어요."
                s "응. 이 대답은 장난 없이 들을게. 나도 원하니까."
            elif slot == "r12":
                d "오늘은 집에 갈 생각 없어요. 아까부터요."
                s "...그 말 내가 먼저 하려고 했는데. 응, 나도야."
            else:
                "웃으며 말을 돌리려는 서윤의 손목을 가만히 잡았다."
                d "농담으로 넘기지 마세요. 같이 있고 싶어요."
                s "이번엔 안 넘길게. 나도 진심으로 원해."
            call event_sequence("seoyun_" + slot, outfit)
            if not event_main_reached:
                "(장면 생략 · 시간이 흐릅니다.)"
            $ begin_after_rig("seoyun", slot, outfit)
            $ remember("seoyun_" + slot + "_pace", "shared")
            if slot == "r07":
                s "아까 내가 너 붙잡으러 갔을 때 있잖아. 그때 벌써 손 잡고 싶었어."
                d "전 지금 잡아도 되냐고 물어보려고 했어요."
                "서윤이 이불 밖으로 손을 내밀었다."
            elif slot == "r12":
                s "지금은 말 잘하려는 것보다 옆에 있는 게 좋네."
                d "저도요. 잠깐 조용해져도 그건 그대로예요."
            else:
                s "오늘은 더 같이 있고 싶다고 내 입으로 말하니까 좋네. 다음 약속도 나 혼자 기다리진 않을게."
                d "네. 다음 약속은 제가 먼저 잡을게요. 오늘은 여기 좀 더 있을래요."
            $ end_after_rig()
        "오늘은 집에 간다.":
            d "오늘은 집에서 쉬고 싶어요. 다음에도 보고 싶다는 마음은 같아요."
            s "응. 집에 가서 푹 쉬어. 다음엔 내가 보고 싶다고 연락할게~"
            "현관에서 인사를 나누고 나는 집에 돌아갔다."
            $ remember("seoyun_" + slot + "_pace", "deferred")
        "얘기만 조금 더 하고 간다.":
            d "오늘은 좀 더 얘기하고 갈래요. 같이 있고 싶다는 말도요."
            s "좋아. 나도 농담 안 붙이고 얘기할게."
            if slot == "r07":
                d "아까 식당에서요. 저도 문자 썼다가 지웠어요. ‘조금 더 걸을래요?’"
                s "보내지 그랬어. 나 전화할 때 네가 이미 지하철 탄 줄 알았어."
                d "횡단보도도 안 건넜어요. 초록불 한 번 보내고 있었는데요."
                s "둘 다 왜 그랬냐~ 다음엔 먼저 가 버리는 사람 없기. 같이 갈 건지부터 묻고."
                "서윤이 다 마신 잔을 보더니 조금만 더 따라 줬다. 나는 차를 마저 마시고 일어났다."
            elif slot == "r12":
                d "아까 그 얘기, 접으신 거 아니죠?"
                s "응. 미룬 거야. 접었다고 쓰면 뜻이 달라지잖아. 나 그런 데 예민해."
            else:
                "우리는 좋았던 얘기 뒤에 아직 입에 잘 붙지 않는 얘기도 꺼냈다."
            "나는 늦지 않게 귀가했다."
            $ remember("seoyun_" + slot + "_pace", "talk")
    $ progression_note_ending()
    return

label seoyun_r07:
    $ progression_enter("seoyun_r07")
    $ progression_checkpoint("seoyun_r07")
    if not dating or active_route != "seoyun":
        $ progression_note_ending()
        return
    $ chapter = "서윤 R07 · 농담을 멈춘 저녁"
    $ location = "토요일 오후 · 지하철 안"
    "토요일 오후. 지하철에서 서윤은 노선도만 보고 있었다. 내릴 역까지 여덟 정거장이 남아 있었다."
    s "나 지금 되게 조용하지."
    d "네. 무슨 생각 하세요?"
    s "내가 왜 널 거기 데려가려고 하는지. 좋은 기억만 있는 동네가 아닌데."
    "열차가 터널을 지나며 창에 우리 둘의 얼굴이 비쳤다."
    s "그땐 저녁마다 밥을 둘 몫씩 했어. 안 오는 날이 더 많았는데도. 식은 국 버릴 땐 내일은 한 그릇이다 해 놓고, 또 두 그릇을 끓였어."
    d "..."
    s "왜 그렇게 오래 기다렸나 싶어. 그때도 국은 버릴 수 있었는데, 다음 날 또 똑같이 하고."
    d "불쌍하게 안 봐요. 그냥... 그 국, 제가 먹었으면 좋았겠다 싶어서요."
    $ closeup("close")
    "서윤이 노선도에서 눈을 떼고 나를 봤다. 웃으려다 실패한 얼굴이었다."
    s "...넌 가끔 준비도 없이 그런 말을 해."
    d "준비하면 못 해요."
    s "알아. 그래서 듣는 쪽이 힘들어~"
    $ closeup("intimate")
    $ silk_sfx("coat_rustle")
    "서윤이 내 어깨에 머리를 기댔다. 세 정거장 동안 그대로 있었다."
    dn "그 동네를 왜 같이 가자고 했는지 좀 알겠다. 다음에 오면 오늘부터 생각나겠지."
    $ location = "토요일 오후 · 서윤이 예전에 살던 동네의 헌책방"
    "지하철로 사십 분. 내린 곳은 서윤이 결혼했을 때 살던 동네였다."
    dn "서윤은 역에서 나오자 길도 안 보고 걸었다. 나는 어디쯤에서 멈출지 몰라 반 발짝 뒤에서 따라갔다."
    "골목 끝 헌책방 주인은 서윤을 바로 알아봤다. “어머, 오랜만이네. 남편분은 잘 계시고?”"
    "서윤의 손이 책장 모서리에서 잠깐 멈췄다. 나는 숨을 죽였다."
    s "이혼했어요, 사장님. 삼 년 됐어요. ...이쪽은 지금 만나는 사람이고요."
    "주인이 미안한 듯 웃자 서윤도 웃어 보이며 책 한 권을 계산대에 놓았다. 책방 밖으로 나오고서야 긴 숨을 내쉬었다."
    s "좋아하던 책방이야. 근데 혼자 오려면 꼭 그 사람이 같이 생각나더라."
    d "그래서 저랑 오신 거예요?"
    s "응. 이 가게까지 피하는 건 아깝더라고. 나중에 여기 얘기하면 너도 어딘지 알잖아."
    "서윤이 방금 산 책을 내 가방에 쑥 넣었다. 주인이 권한 대로, 첫 장에 오늘 날짜를 연필로 적었다."
    $ cream_focus = "seoyun"
    $ location = "토요일 저녁 · 식당 앞"
    "피칭 준비로 TF 전체가 야근하던 주였다. 서윤은 오늘 저녁만은 비워 두겠다고 팀에 말해 놓고 나와 만났다."
    "식당 문 앞에서 인사하고 서로 반대 방향으로 걸었다. 내가 횡단보도 신호를 기다리는데 서윤에게 전화가 왔다."
    s "도현아. 아직 안 건넜지?"
    d "네. 뭐 두고 나오셨어요?"
    s "아니. 그냥 가지 마. 거기 그대로 서 있어, 내가 뛰어갈게."
    "전화가 뚝 끊겼다. 고개를 돌리니 늘 여유롭게 걷던 서윤이 가방을 꽉 쥔 채 빠르게 달려오고 있었다. 내 앞에 멈춰 서서야 작게 숨을 골랐다."
    s "핑계라도 하나 댈까 했는데, 생각 안 나네. 그냥 너 보내기 싫어. 오늘 작업실 같이 갈래?"
    d "네. 사실 저도 아까 인사할 때부터 손목 붙잡고 싶었어요."
    $ location = "같은 저녁 · 서윤의 작업실"
    "작업실에 들어서자 차를 따르던 서윤이 내 쪽을 봤다. 나는 소파 끝에 앉아 있었다. 서윤이 잔 두 개를 탁자에 놓고 쿠션 하나를 자기 무릎으로 옮겼다."
    s "지금은 건너편에 앉아 있기 싫어. 이리 와, 내 옆에."
    "내가 옆으로 옮겨 앉자 어깨가 부드럽게 맞닿았다. 서윤은 찻잔 대신 내 손을 조용히 끌어당겼다."
    s "오늘 밤은 나 혼자 두지 마. 같이 있고 싶어, 도현아. 넌 어때?"
    call seoyun_private_evening("r07", "casual")
    dn "오늘은 한 번도 웃어넘기지 않았다. 나도 들은 대로 받아 두자."
    $ award_once("seoyun_R07", "seoyun", 0)
    $ progression_note_ending()
    return

label seoyun_r08:
    $ progression_enter("seoyun_r08")
    $ progression_checkpoint("seoyun_r08")
    if not dating or active_route != "seoyun":
        $ progression_note_ending()
        return
    $ chapter = "서윤 R08 · 보고 싶다는 한 문장"
    if memory.get("seoyun_r07_pace") == "shared":
        $ location = "다음 날 일요일 아침 · 서윤의 작업실"
        $ cg("seoyun_r08")
        "작업실의 작은 주방에서 아침을 준비했다. 서윤이 내 접시로 잘 구워진 빵을 밀어 주자, 나는 내 것을 반으로 갈라 다시 건넸다."
        s "오후엔 클라이언트 자료 봐야 해. 나가기 전엔 여기 설거지부터 하고~"
        d "그럼 제 접시는 제가 씻을게요. 빵 나눈 값으로 치기엔 좀 적네요."
        s "그건 다음에 또 나눠 먹는 걸로 받을게."
        "그릇을 정리하고 작업실 앞에서 인사했다. 서윤은 피칭 자료를, 나는 집에서 할 일을 하러 돌아갔다."
        $ remember("seoyun_shared_morning")
    $ location = "일요일 오후 · 도현의 집"
    "일요일 오후. 나는 빨래를 널다 말고 창가에 앉았다. 건너편 건물 옥상에서 누군가 화분에 물을 주고 있었다."
    dn "서윤은 지금쯤 클라이언트 자료를 보고 있을 거다. 턱을 괴고, 가끔 한숨을 쉬면서. 그 모습이 눈에 선해서 혼자 웃었다."
    "휴대폰을 들었다 놓기를 두 번. 먼저 연락하면 방해가 될까 망설이는 사이에 화면이 먼저 밝아졌다."
    $ location = "일요일 오후 · 각자의 집, 개인 메시지"
    if memory.get("seoyun_r07_pace") == "shared":
        call phone_deliver("seoyun_r08_memory", "seoyun", "어제 너 부르러 간 횡단보도 있지\n아까 거기 지났는데 나 혼자 웃고 있더라", contact="seoyun")
    elif memory.get("seoyun_r07_pace") == "talk":
        call phone_deliver("seoyun_r08_memory", "seoyun", "어제 안 보냈다던 문자 있잖아\n다음엔 그냥 보내. 나도 이제 썼다 지웠다 안 하려고~", contact="seoyun")
    else:
        call phone_deliver("seoyun_r08_memory", "seoyun", "잘 잤어?\n어제 안 붙잡았으면 집 가서 '그냥 물어볼걸' 했을 거야. 같이 차 마셔서 좋았어", contact="seoyun")
    call phone_deliver("seoyun_r08_time", "seoyun", "이따 클라이언트랑 통화 있어\n답 늦어도 걱정 마. 저녁에 다시 볼게", contact="seoyun")
    call phone_deliver("seoyun_r08_direct", "seoyun", "벌써 좀 보고 싶네\n수요일에 같이 저녁 먹을래? 난 일곱 시 괜찮은데 너는?", contact="seoyun", important=True)
    $ phone_context = "seoyun_r08_reply"
    $ progression_enter("seoyun_r08.choice01")
    $ progression_checkpoint("seoyun_r08.choice01")
    call screen office_phone(replies=[("miss", "보고 싶다고 답한다."), ("story", "오늘 창가에서 있었던 일을 보낸다."), ("invite", "이번엔 내가 식당을 고르겠다고 한다.")])
    $ remember("seoyun_r08_reply", _return)
    $ phone_context = None
    if memory["seoyun_r08_reply"] == "miss":
        call phone_deliver("seoyun_r08_reply", "dohyun", "저도요. 아까부터 연락할까 했어요\n수요일엔 제가 먼저 가 있을게요", contact="seoyun")
        call phone_deliver("seoyun_r08_confirm", "seoyun", "그래? 그럼 이번엔 내가 너 찾을 차례네\n수요일에 봐", contact="seoyun", important=True)
    elif memory["seoyun_r08_reply"] == "story":
        call phone_deliver("seoyun_r08_reply", "dohyun", "수요일 돼요\n아까 빨래 널고 창가에 앉았는데 서윤 씨 생각났어요. 왜인지는 만나서 말할게요", contact="seoyun")
        call phone_deliver("seoyun_r08_confirm", "seoyun", "뭐야 궁금하게 ㅋㅋ\n그럼 수요일에 만나자마자 물어봐야겠다", contact="seoyun")
    else:
        call phone_deliver("seoyun_r08_reply", "dohyun", "일곱 시 돼요\n이번엔 제가 식당 골라도 돼요? 같이 가 보고 싶은 데가 있어서요", contact="seoyun")
        call phone_deliver("seoyun_r08_confirm", "seoyun", "좋지. 장소는 스포 금지로 해 둘게\n수요일에 봐", contact="seoyun")
    $ remember("seoyun_r09_appointment", "수요일 저녁 일곱 시 함께 식사")
    $ location = "일요일 밤 · 각자의 집, 개인 메시지"
    "저녁 여덟 시가 넘어서 한 줄이 더 왔다."
    call phone_deliver("seoyun_r08_x1", "seoyun", "통화 끝. 한 시간 걸렸어\n그 회사 담당자는 여전히 말이 길더라", contact="seoyun")
    call phone_deliver("seoyun_r08_x2", "dohyun", "'여전히'요?", contact="seoyun")
    call phone_deliver("seoyun_r08_x3", "seoyun", "...아 업계가 좁아서\n수요일에 맛있는 거 먹자~", contact="seoyun")
    dn "‘여전히.’ 수요일까지 그 말이 남았다. 서윤이 말을 다 안 한 건 드문 일이니까."
    call seoyun_r08_interactive_phone
    $ location = "다음 날 월요일 점심 · 회사 옥상"
    "월요일 점심. 옥상 벤치에서 서윤이 샌드위치 포장을 뜯다 말고 나를 봤다."
    s "어제 '여전히'에 물음표 붙인 거, 밤새 신경 쓰였지?"
    d "...조금요."
    s "솔직해서 좋네. 그 담당자, 예전에 알던 사람이야. 아주 예전에."
    d "말하기 싫으면 안 하셔도 돼요."
    s "말을 꺼내면 길어져서 그래. 어디부터 얘기해야 할지도 모르겠고."
    d "웃을 데가 없는 얘기면요?"
    s "그럼 웃지 말고 해야지. 오늘 점심 다 먹기 전엔 좀 어렵겠다."
    "서윤이 샌드위치 반쪽을 내밀었다. 내가 받아 드는데도 손끝이 잠깐 더 머물렀다."
    dn "어디부터 말할지 고르는 중인가 보다. 오늘 내 몫은 여기 앉아 있는 거고."
    $ award_once("seoyun_R08", "seoyun", 4)
    $ progression_note_ending()
    return

label seoyun_r09:
    $ progression_enter("seoyun_r09")
    $ progression_checkpoint("seoyun_r09")
    if not dating or active_route != "seoyun":
        $ progression_note_ending()
        return
    $ chapter = "서윤 R09 · 웃으면서도 분명하게"
    $ location = "지난 금요일 오후 · 대회의실, 피칭 리허설"
    "지난 금요일 오후. 피칭 리허설에서 서윤이 카피 파트를 발표했다. 화면에 뜬 첫 문장은 내가 아는 문장이었다. '오늘도 수고했어요. 이건 내일의 당신 거예요.'"
    j "서윤 씨, 이 카피 좋네. 근데 예전 시안이랑 결이 좀 달라. 뭐가 바뀐 거야?"
    s "쓰는 사람이 바뀌었나 봐요. 요즘은 퇴근이 덜 지루해서요~"
    r "오~ 언니 연애해요?"
    s "리아야. 카피라이터한테 그런 질문은 영업 비밀이야."
    "웃음이 지나가고 다음 순서로 넘어갔다. 자리로 돌아오던 서윤이 내 옆을 지나며 종이 한 장을 떨어뜨렸다. 내가 주워 보니 수정 전 원고였다. 빨간 펜으로 한 줄이 적혀 있었다."
    "'퇴근이 덜 지루한 이유: 기획팀. 대외비.'"
    d "서윤 씨, 이거 떨어뜨리셨어요."
    s "어머, 고마워. 중요한 건데 잃어버릴 뻔했네~"
    "서윤은 종이를 받아 수첩 사이에 끼웠다. 지현이 이쪽을 잠깐 봤다가 화면으로 고개를 돌렸다."
    dn "아까 다들 웃을 땐 나도 웃었다. 이 종이는 나만 봐야지."
    $ location = "지난 금요일 밤 · 피칭 리허설 뒤 TF 회식"
    "피칭 리허설이 끝난 금요일 밤, TF는 회사 앞 고깃집에 모였다. 서윤은 내 맞은편에서 능숙하게 고기를 굽고 있었다."
    dn "집게가 내 접시로 또 왔다. 나도 모르게 옆자리부터 봤다."
    j "서윤 씨, 클라이언트 쪽 저녁 자리 또 잡혔다며. 괜찮아?"
    s "괜찮아요. 일인데요 뭐."
    "서윤의 휴대폰이 탁자 위에서 진동했다. 화면에 뜬 이름을 보자 서윤은 곧바로 휴대폰을 뒤집었다."
    r "언니, 받아도 돼~ 남자친구야?"
    s "남자친구는 이렇게 늦게 전화 안 해. ...아니, 그냥 스팸이야."
    "서윤은 웃었지만 집게를 든 손이 한 박자 늦었다. 내가 말없이 집게를 받아 들며 잘 익은 고기부터 서윤 앞접시에 올려 주자, 서윤이 평소답지 않게 귀끝을 붉히며 시선을 피했다."
    y "두 분 손발이 잘 맞으시네요..."
    s "고기 앞에선 원래 다 친해지는 거야~"
    call phone_deliver("seoyun_r09_dinner", "seoyun", "아까 집게 고마워\n전화는... 나중에 얘기할게. 오늘은 네가 맞은편에 있어서 다행이었어", contact="seoyun")
    $ cream_focus = "seoyun"
    $ location = "수요일 오후 · 협업 테이블"
    "클라이언트 쪽에서 메일이 왔다. 요청이 세 가지 더 붙어 있었고, 전부 내일 오전까지 반영해 달라는 내용이었다."
    s "다 해 달라면 내일 오전엔 못 줘. ...이 사람, 예전부터 이랬어. 제목 후보 두 개랑 설명 하나까지만 보낼게."
    d "예전부터요? 상대 담당자 아세요?"
    s "응, 전에 알던 사이야. 일단 초안만 보낸다고 적을게. 확인 날짜는 답 받아서 잡고."
    $ progression_enter("seoyun_r09.choice01")
    $ progression_checkpoint("seoyun_r09.choice01")
    menu:
        "추가 요청을 나란히 정리한다.":
            "내가 요청이 늘어난 지점을 표시했다. 서윤은 이번에 확인받을 범위만 답장에 담았다."
            $ remember("seoyun_r09_support", "scope")
        "자료는 내가, 문구는 서윤이 맡는다.":
            d "현장 자료는 제가요. 표현 후보는 서윤 씨 쪽에서 부탁드려요."
            "서윤은 담당자와 확인 시각을 답장에 적었다."
            $ remember("seoyun_r09_support", "roles")
        "받는 사람처럼 읽어 본다.":
            d "여기 ‘내일까지’요. 보내면 되는 걸까요, 확인까지 받아야 하는 걸까요?"
            s "좋아. 오전 열 시 초안 전달, 피드백은 따로 조율이라고 쓸게."
            $ remember("seoyun_r09_support", "reader")
    "잠시 뒤 답장이 왔다. 서명란에 ‘정민재’라는 이름이 찍혀 있었다. 서윤은 그 이름을 오래 보지 않고 화면을 닫았다."
    if memory.get("seoyun_r08_extra_reply") == "pierce":
        call pc_chat("seoyun", [("seoyun", "방금도 웃어서 넘기려다가 말았어."), ("dohyun", "봤어요."), ("seoyun", "응. 알아."), ("seoyun", "여기선 이만. 저녁은 예정대로지?")], when="수요일 오후")
    elif memory.get("seoyun_o01_read"):
        call pc_chat("seoyun", [("seoyun", "그 책, 나 아직도 같은 페이지야."), ("dohyun", "창문 나오는 데요?"), ("seoyun", "응. 거기서 자꾸 네가 한 말이 읽혀.")], when="수요일 오후")
    $ location = "같은 수요일 저녁 일곱 시 · 식당"
    if memory.get("seoyun_r08_reply") == "invite":
        "내가 정한 식당에서 만났다. 서윤은 문 앞에서 나를 보고 손을 흔들었다."
        s "네가 가 보고 싶다니까 메뉴도 안 찾아봤어. 뭐 먹을까?"
    elif memory.get("seoyun_r08_reply") == "story":
        s "아, 창가에서 왜 내 생각 났는지 말해 준다며. 그거부터 들을래."
        d "날씨 좋길래 같이 걸으면 좋겠다 싶었어요. 그러고 창밖을 봤는데, 제가 널어 둔 수건밖에 안 보이더라고요."
        s "네가 만든 전망이네~"
        d "한 장 걷으면 되는데, 꼭 그 자리가 제일 잘 말라요. 결국 제가 옮겼어요."
        $ sd_cut("seoyun_sd_r09")
        s "창가 얘기라 좀 근사할 줄 알았는데. 수건한테 자리 뺏긴 얘기였어?"
        d "그래도 오늘은 괜찮은 자리 앉았잖아요."
        "서윤이 창 쪽을 봤다가 내 앞으로 시선을 되돌렸다."
        s "응. 여긴 수건 안 널어도 되고."
        $ sd_cut_end()
    else:
        s "먼저 와 있겠다더니, 진짜네. 많이 기다렸어?"
    d "아까 초안이랑 확인 날짜를 나눠서 답장하신 거요. 저는 팀에서 자꾸 오늘 다 답해야 될 것 같았거든요."
    s "이 집에서는 메뉴 고르는 것만 오늘 안에 하면 돼. 그건 네가 해도 좋고~"
    "서윤이 웃으며 메뉴판을 내 쪽으로 돌렸다. 평소와 달리 이번엔 설명을 덧붙이지 않았다."
    s "오늘은 네가 시켜 봐. 아까부터 어디 보고 있는지는 대충 알겠지만~"
    d "그럼 버섯 크림 파스타나 토마토 리소토요. 전 파스타 쪽인데."
    s "난 리소토. 아까 파스타 사진만 오래 보더라니~"
    d "들켰네요. 버섯 좋아하실 것 같아서 추천한 척했어요."
    s "나도 버섯 좋아해. 오늘은 밥이 먹고 싶을 뿐이지."
    "서윤은 리소토를, 나는 파스타를 주문했다. 접시가 놓이자 둘 다 말보다 포크와 숟가락이 빨랐다."
    d "추천 설명 안 해서 다행이네요. 지금까지 말했으면 식었겠어요."
    s "응. 다음엔 먹고 나서 자랑해. 나 지금 네 거 살짝 부러워졌으니까."
    d "바꾸고 싶을 정도예요?"
    "서윤이 제 접시를 조금 당겼다."
    s "그 정도는 아니고~ 네가 고른 건 어떤 맛인가 싶어서."
    d "그럼 버섯부터 설명할게요. 제일 자신 있게 추천한 거니까."
    s "...한 입 물어볼 걸. 메뉴 설명을 다 듣게 생겼네."
    "저녁을 먹고 각자 집에 돌아갔다. 토요일에는 추천한 책 얘기를 더 나누기로 했다."
    dn "팀에서는 안 되는 것도 그렇게 잘 말하면서, 전화는 왜 그냥 뒤집어 뒀을까. 오늘은 묻지 못했다."
    $ award_once("seoyun_R09", "seoyun", 6)
    $ progression_note_ending()
    return

label seoyun_r10:
    $ progression_enter("seoyun_r10")
    $ progression_checkpoint("seoyun_r10")
    if not dating or active_route != "seoyun":
        $ progression_note_ending()
        return
    $ chapter = "서윤 R10 · 단골도 틀리는 취향"
    $ location = "목요일 오후 · 회의 공간"
    "목요일 오후. 클라이언트와의 화상 회의에 나도 배석했다. 화면 속 상대 담당자는 목소리가 낮고 말이 느렸다. 메일 서명란에서 본 이름, 정민재였다."
    "서윤은 농담을 건네지 않았다. 상대의 말이 끝나면 한 박자 숨을 고른 뒤 짧게 답했다."
    "회의 끝에 상대가 ‘한서윤 님은 여전히 정리가 빠르시네요’ 하고 덧붙였다. 서윤은 ‘감사합니다’ 한마디로 먼저 회의를 닫았다."
    s "자~ 끝! 도현 씨, 커피 마시러 가자. 내가 쏠게. 케이크도 먹을래? 두 개 먹어도 돼."
    d "...갑자기요?"
    s "갑자기는. 회의 잘 끝났잖아. 좋은 날이야~"
    "서윤은 탕비실까지 가는 동안 애써 가벼운 농담을 꺼내며 혼자 웃었다. 컵을 꺼내다가 하나를 떨어뜨렸다. 깨지지는 않았다."
    d "서윤 씨."
    s "응?"
    d "아까 회의 끝나고부터 계속 괜찮은 척하시는 것 같은데요."
    "서윤의 손이 멈췄다. 한참 만에 떨어진 컵을 주워 씻기 시작했다."
    s "...봤구나. 예전에 좀 알던 사람이야. 지금은 커피나 마시자."
    dn "저 남자도 ‘여전히’라고 하네. 서윤이 그 말 뒤에 뭘 삼켰더라."
    "자리로 돌아온 지 십 분쯤 지났을 때, 농담기 하나 없는 짧은 톡이 날아왔다."
    call pc_chat("seoyun", [("seoyun", "아까 탕비실에서 미안. 평소처럼 농담으로 넘겼어야 했는데."), ("dohyun", "저한테까지 괜찮은 척 안 하셔도 돼요. 지금 비상계단 잠깐 나오실래요?"), ("seoyun", "…진짜 3분만. 대신 아무 말도 말고 잠깐만 안아 줘.")], when="목요일 오후")
    $ location = "토요일 오후 · 단골 북카페"
    "직원이 서윤이 펼친 책 옆에 작은 접시 두 개를 내려놓고 갔다. 레몬 케이크와 진한 초콜릿 케이크였다."
    dn "케이크는 두 개. 아직 한 입도 안 먹었는데 서윤은 내 얼굴부터 본다. 잘 골랐나 궁금한 모양이다."
    s "네 건 초콜릿. 단 거 주면 먹는다고 했지?"
    d "맞아요. 근데 오늘은 레몬이 더 궁금한데요."
    "서윤이 자기 접시 위에 포크를 세웠다."
    s "정하기 전엔 말 안 하고? 나 이거 꽤 오래 고민했는데."
    d "[memory.get('seoyun_private_name', '서윤 씨')]가 좋아하시는 건 알아서 다 시키실 것 같아서 기다렸죠."
    s "좋아. 한 입만 바꾸자. 나도 레몬이 맛있을 줄 알고 시켰으니까~"
    $ cg("seoyun_r10")
    "서로 한 조각씩 덜어 줬다. 나는 레몬을 먹고 물을 찾았고, 서윤은 초콜릿을 먹고 자기 접시를 다시 봤다."
    d "생각보다 시네요. 근데 커피랑 먹으니까 자꾸 손 가요."
    s "난 네 쪽이 더 좋다. 취향 맞히는 사람부터 바꿔야겠는데?"
    if memory.get("seoyun_o01_status") == "completed":
        s "책은 서로 다른 데서 멈추더니. 케이크는 반대로 시켜 놓고 먹네."
    elif memory.get("seoyun_r02_response") == "wait":
        s "그땐 대답 기다려 달랬는데. 오늘은 내 포크 좀 기다려 줘. 초콜릿 한 입만 더."
    else:
        s "취향 맞히기는 다음에 할래. 일단 내가 먹고 싶은 거부터."
    "접시를 서로 바꿨다. 나는 커피와 레몬을 번갈아 먹고, 서윤은 초콜릿 한 입을 천천히 맛봤다."
    d "사진 한 장도 안 찍고 먹었네요. 오늘 건 한 줄만 적을래요."
    s "초콜릿이 레몬보다 맛있었다고만 적어 줘. 몇 입 먹었는지는 빼고~"
    $ progression_enter("seoyun_r10.choice01")
    $ progression_checkpoint("seoyun_r10.choice01")
    menu:
        "‘오늘은 돌아갈 길을 조금 늦게 골랐다.’라고 쓴다.":
            d "집엔 갈 건데, 지금 일어나기는 싫어서요."
            s "좋아. 그럼 남은 케이크 먹는 동안만 더 있자."
            d "아직도 레몬은 안 되겠어요?"
            "서윤이 초콜릿 접시를 제 쪽으로 조금 당겼다."
            s "응. 이건 오늘 내 거야."
            $ remember("seoyun_booklet_sentence", "오늘은 돌아갈 길을 조금 늦게 골랐다.")
            $ remember("seoyun_booklet_impression", "스스로 조금 더 남은 시간")
        "‘한 잔이 식는 동안 이 골목이 익숙해졌다.’라고 쓴다.":
            "서윤이 제 잔을 들었다가 한 모금 마시고 내려놓았다."
            s "다음 잔도 생각나네. 이번엔 네가 시켜 줘."
            d "케이크도 [memory.get('seoyun_private_name', '서윤 씨')]가 시키셨다가 바꿨잖아요."
            s "그럼 두 번 맛볼 수 있지~"
            "내가 남은 커피를 들어 보이자, 서윤은 새 음료를 주문하려다 메뉴판을 내려놓았다."
            d "지금 잔부터요. 이번 건 제가 안 넘길 거예요."
            $ remember("seoyun_booklet_sentence", "한 잔이 식는 동안 이 골목이 익숙해졌다.")
            $ remember("seoyun_booklet_impression", "다음 한 잔의 자리가 남는 문장")
        "‘다음에 올 이유는 아직 적지 않았다.’라고 쓴다.":
            d "레몬 때문에 또 온다고 쓰면 반쯤 거짓말이라서요."
            s "나머지 반은?"
            d "[memory.get('seoyun_private_name', '서윤 씨')]가 초콜릿 드시는 거, 계속 보고 싶어요."
            "서윤이 포크를 들다 말고 나를 봤다."
            s "...내가 그렇게 티 나게 먹었어?"
            d "네. 아까 고른 책보다 오래 보셨어요."
            s "그건 안 적은 이유로 남겨 줘~"
            $ remember("seoyun_booklet_sentence", "다음에 올 이유는 아직 적지 않았다.")
            $ remember("seoyun_booklet_impression", "빈칸에도 다시 오고 싶은 마음이 들림")
    "내가 한 줄 옆에 서윤의 반응을 작게 적고 노트를 닫았다. 서윤도 책 사이에 끼워 둔 메모지를 꺼내 같은 문장과 자기 감상을 적었다."
    "서윤이 펜을 내려놓고 남은 케이크를 두 조각으로 나눴다."
    s "마지막은 반씩. 이번엔 내가 집기 전에 가져가."
    d "제가 더 큰 쪽 집어도요?"
    "서윤은 포크를 들지 않고 내 손을 봤다. 내가 작은 쪽을 가져가자 곧바로 접시를 밀었다."
    s "아, 그렇게 주면 내가 큰 거 고른 사람 같잖아."
    d "들켰네요. 이번엔 제가 양보한 건데."
    "서윤은 대꾸 대신 큰 조각의 끝을 조금 잘라 내 쪽에 놓았다."
    $ remember("seoyun_booklet_state", "직접 쓴 문장과 독자 감상이 있는 초안, 인쇄 완성 전")
    $ progression_enter("seoyun_r10.choice02")
    $ progression_checkpoint("seoyun_r10.choice02")
    menu:
        "유진 씨한테만 말하자고 한다.":
            d "유진 씨한테는 저희 만나는 것만 말할까요? 둘 다 괜찮으면요."
            s "좋아. 사귄다고만 해도 유진이는 알아들을 거야. 내일 같이 보내자."
            $ remember("seoyun_publicity", "agreed_yujin")
        "당분간 둘만 알자고 한다.":
            d "아직은 둘만 알고 싶어요. 마음 바뀌면 말씀드릴게요."
            s "알겠어. 대신 회의실에서 나 보고 웃지 마. 들키면 네 탓이다~"
            $ remember("seoyun_publicity", "private")
        "말할 땐 사귄다는 것까지만.":
            d "말하게 되면 사귄다는 것까지만요. 언제인지는 더 생각할래요."
            s "좋아. ‘언젠가’라고 했다고 내일 발송 예약 걸지는 않기~"
            $ remember("seoyun_publicity", "discuss_later")
    dn "초콜릿은 결국 두 입 얻어먹었다. 다음엔 레몬부터 내가 시켜 볼까."
    $ location = "그날 밤 · 각자의 집, 개인 메시지"
    call phone_deliver("seoyun_r10_x1", "seoyun", "집에 왔는데 자꾸 그 케이크 생각나\n네 접시에 있던 게 더 맛있었어. 내 취향도 아닌데", contact="seoyun")
    call phone_deliver("seoyun_r10_x2", "dohyun", "제 취향이 옮았나 봐요 ㅎㅎ", contact="seoyun")
    call phone_deliver("seoyun_r10_x3", "seoyun", "옮으면 책임져야 하는 거 알지~", contact="seoyun")
    $ award_once("seoyun_R10", "seoyun", 4)
    $ progression_note_ending()
    return

label seoyun_r10_after:
    $ progression_enter("seoyun_r10_after")
    $ progression_checkpoint("seoyun_r10_after")
    if not dating or active_route != "seoyun" or "seoyun_R10" not in completed:
        $ progression_note_ending()
        return
    $ location = "같은 토요일 밤 · 서윤의 작업실 — 서윤 시점"
    "서윤은 책 사이에서 오늘 쓴 메모를 꺼냈다. 내가 쓴 문장은 고치지 않고 자기 감상만 다시 읽었다."
    sn "뒤에 농담 안 붙였는데도 기다려 주네. 보고 싶었다고 할걸."
    "휴대폰에 적던 ‘심심하면’을 지우고 메시지를 보냈다."
    call phone_deliver("seoyun_r10_after", "seoyun", "내일도 보고 싶어\n저녁 먹고 같이 걸을래? 여섯 시 반, 서점 앞", contact="seoyun", important=True)
    call phone_deliver("seoyun_r10_accept", "dohyun", "좋아요. 여섯 시 반 서점 앞에서 봬요\n걸을 길은 서윤 씨가 골라 주세요. 전 따라갈게요", contact="seoyun")
    $ progression_note_ending()
    return

label seoyun_r11:
    $ progression_enter("seoyun_r11")
    $ progression_checkpoint("seoyun_r11")
    if not dating or active_route != "seoyun":
        $ progression_note_ending()
        return
    $ chapter = "서윤 R11 · 다음 주의 일정"
    $ location = "지난 목요일 오전 · 탕비실"
    r "[ri('도현아, 서윤 언니 요즘 전화 받으러 자꾸 나가는 거 알아?', '도현 씨, 서윤 언니 요즘 전화 받으러 자꾸 나가는 거 알아요?')]"
    d "[ri('클라이언트 전화겠지.', '클라이언트 전화겠죠.')]"
    r "[ri('클라이언트 전화를 비상계단에서 받아? 그리고 돌아올 때 표정이... 언니 그런 표정 처음 봤어.', '클라이언트 전화를 비상계단에서 받아요? 그리고 돌아올 때 표정이... 언니 그런 표정 처음 봤어요.')]"
    "리아가 종이컵을 구기며 목소리를 낮췄다."
    r "[ri('무슨 일 있으면 네가 좀 챙겨. 언니는 남 챙기는 건 일등인데 자기 일은 농담으로 다 덮거든.', '무슨 일 있으면 도현 씨가 좀 챙겨요. 언니는 남 챙기는 건 일등인데 자기 일은 농담으로 다 덮거든요.')]"
    dn "리아도 저렇게 농담을 붙이니까. 그래서 먼저 알아봤나."
    $ location = "일요일 저녁 여섯 시 반 · 서점 앞"
    if memory.get("seoyun_publicity") == "agreed_yujin":
        d "어제 정한 메시지, 같이 보낼까요?"
        s "응. 나도 지금 옆에 있다고 써 줘."
        call phone_deliver("seoyun_r11_disclose", "dohyun", "유진 씨, 저 서윤 씨랑 사귀어요. 지금 둘이 같이 보내는 거예요. 다른 분들께는 저희가 직접 말할게요.", contact="yujin")
        call phone_deliver("seoyun_r11_congrats", "yujin", "축하해요!! 두 분이 같이 말씀해 주셔서 더 반가워요\n다른 분들께 먼저 전하지 않을게요. 다음에 얼굴 보고도 축하할래요 :)", contact="yujin")
        $ remember("seoyun_publicity", "told_yujin")
        $ remember("seoyun_disclosure_delivered")
    s "오늘은 네가 길 정해 줘. 나 좀 따라가 보고 싶어."
    dn "이 근처를 나보다 잘 아는데 길을 맡긴다니. 내가 골라 둔 데부터 데려가기로 했다."
    d "마음에 안 들면 말씀하셔야 해요."
    s "그건 잘하지~ 근데 지금은 기대하는 중이야."
    d "그럼 천천히 가요. 오늘은 제가 안내할게요."
    "서윤이 웃으며 내 옆으로 한 걸음 다가왔다. 늘 방향을 짚던 손은 가방 끈 위에 얹었다."
    s "...응. 그 말 들으니까 맡기길 잘했네. 늘 가던 골목도 좋고, 네가 보여 주고 싶은 길도 좋아."
    $ progression_enter("seoyun_r11.choice01")
    $ progression_checkpoint("seoyun_r11.choice01")
    menu:
        "서윤의 단골 골목을 걷는다.":
            "서점 뒤 작은 계단에 화분이 늘었다. 서윤도 새로 놓인 화분 하나는 낯선 눈으로 봤다."
            "서윤이 익숙한 계단을 한 칸 지나쳤다가 나를 따라 돌아섰다."
            s "이 화분 언제 늘었지? 단골이 더 늦게 봤네."
            d "오늘은 제가 안내한댔잖아요."
            s "누가 하나 더 갖다 놨나 봐. 전에 있던 건 같고. 여기 좀 더 보고 가자."
            $ remember("seoyun_walk_route", "familiar")
            $ remember("seoyun_walk_detail", "서점 뒤 계단에 늘어난 작은 화분")
        "내가 궁금했던 다리로 간다.":
            $ cg("seoyun_r11")
            "내가 고른 다리 아래로 걸었다. 난간 사이로 바람이 들어와 우리는 잠깐 멈췄다."
            call minigame("photo", "seoyun_r11")
            d "여기 오면 저도 목소리가 작아져요. 말 잘 못해도 바람 탓할 수 있고요."
            s "핑계부터 좋은 데네~ 그럼 아까 하고 싶던 말 해 봐."
            d "[memory.get('seoyun_private_name', '서윤 씨')]랑 여기 오고 싶었어요. 그게 다인데요."
            "서윤은 난간 쪽을 보다가 내 쪽으로 다시 고개를 돌렸다."
            s "...응. 바람 없이도 잘 들리네."
            $ remember("seoyun_walk_route", "riverside")
            $ remember("seoyun_walk_detail", "난간 사이 바람 때문에 목소리를 낮춘 다리")
        "골목 반, 강변 반으로 걷는다.":
            "그늘진 골목을 먼저 걷고 강변 입구에서 돌아왔다. 돌아갈 지점은 바람을 맞으며 같이 정했다."
            s "골목도 보고 강변도 봤네. 넌 집에 가는 길까지 좀 돌아가는 편이야?"
            d "오늘은요. 혼자 오면 버스부터 탈 때도 있어요."
            s "그럼 오늘은 나도 여기까지만 걷고 돌아갈래."
            $ remember("seoyun_walk_route", "both")
            $ remember("seoyun_walk_detail", "그늘 골목 뒤 강변 입구에서 함께 고른 귀가 지점")
    "걷다가 서윤의 휴대폰이 울렸다. 서윤은 화면을 보고 걸음을 늦췄다가, 전원 버튼을 길게 눌렀다."
    d "받으셔도 돼요."
    s "저쪽이랑은 내일 출근해서 얘기해도 돼. 지금 받으면 또 길어져."
    "서윤은 꺼진 휴대폰을 가방 맨 아래에 넣었다. 그러고는 평소보다 조금 세게 내 팔을 잡았다."
    dn "팔을 잡은 손에 힘이 들어왔다. 화면에 어떤 이름이 떴냐고 묻고 싶었지만 입이 안 떨어졌다."
    s "우리 아까 걷던 데까지 그냥 더 갈까? 나 아직 들어가기 싫어."
    s "다음 주엔 월요일부터 목요일까지 외근이 잡혔어. 금요일 저녁 일곱 시는 비워 둘 수 있어."
    d "저도 금요일 좋아요. 중간에도 연락해요. 별일 없었다는 얘기여도요."
    s "응. 금요일 일곱 시에 이 앞에서. 못 본 얘기 쌓아 놓고 올게."
    $ remember("seoyun_reunion_plan", "금요일 저녁 일곱 시, 서점 앞 재회")
    dn "금요일 일곱 시. 아무 생각 없이 잡아 놨던 개인 일정을 하나 옮겼다."
    $ location = "일요일 밤 · 각자의 집, 개인 메시지"
    call phone_deliver("seoyun_r11_x1", "seoyun", "집 도착\n휴대폰 다시 켰는데 부재중은 안 봤어. 네 메시지만 볼래", contact="seoyun")
    call phone_deliver("seoyun_r11_x2", "dohyun", "잘 들어가셨어요?\n금요일까지 매일 한 줄씩 보낼게요", contact="seoyun")
    call phone_deliver("seoyun_r11_x3", "seoyun", "한 줄이면 서운한데\n두 줄", contact="seoyun")
    $ award_once("seoyun_R11", "seoyun", 0)
    $ progression_note_ending()
    return

label seoyun_r12:
    $ progression_enter("seoyun_r12")
    $ progression_checkpoint("seoyun_r12")
    if not dating or active_route != "seoyun":
        $ progression_note_ending()
        return
    $ chapter = "서윤 R12 · 이번엔 날짜까지 말할게"
    $ location = "월요일 아침 · 회사 비상계단"
    "월요일 아침. 서윤이 캐리어를 끌고 사무실에 들렀다. 나흘짜리 외근이었다. 자리에서 서류를 챙기던 서윤이 내 쪽은 보지 않고 휴대폰을 두드렸다. '비상계단. 일 분만.'"
    "비상계단 문이 닫히자 서윤이 캐리어 손잡이에 기대섰다."
    s "나흘이야. 길지도 않은데 왜 이렇게 가기 싫지."
    d "클라이언트 쪽 일정이 빡빡해요?"
    s "일정은 괜찮아. 사람이... 아니야. 가서 일만 하고 올게."
    "서윤이 내 셔츠 깃을 괜히 한 번 매만졌다."
    s "나 없는 동안 누가 커피 사 준다고 따라가지 마~"
    d "그런 사람 없어요."
    s "있을걸. 넌 네가 어떻게 보이는지 몰라서 그래."
    "계단 아래에서 문 여는 소리가 났다. 서윤은 한 걸음 물러서면서도 내 소매 끝을 마지막까지 잡고 있었다."
    s "금요일 일곱 시. 그것만 보고 갔다 올게."
    dn "‘사람이.’ 나흘 내내 거기서 끊긴 말에 혼자 다음 말을 붙였다 지웠다."
    $ location = "화요일 저녁 · 각자의 자리, 개인 메시지"
    call phone_deliver("seoyun_r12_tuesday", "seoyun", "오늘 이동이 길었어. 클라이언트 저녁 자리도 있었고...\n좀 지치네. 금요일엔 너랑만 저녁 먹고 싶어~", contact="seoyun")
    $ location = "목요일 퇴근 후 · 개인 메시지"
    call phone_deliver("seoyun_r12_thursday", "seoyun", "외근 끝!\n내일 일곱 시 서점 앞 그대로야. 내일은 얼굴 보고 보고 싶었다고 말할래", contact="seoyun", important=True)
    call phone_deliver("seoyun_r12_reply", "dohyun", "저도요. 내일 일곱 시 서점 앞에서 봬요\n오늘은 푹 쉬세요", contact="seoyun")
    $ location = "금요일 저녁 일곱 시 · 서점 앞"
    $ date_outfit_on("seoyun")
    "외근 내내 클라이언트 쪽 저녁 자리가 이어졌다고 했다. 서윤은 서점 앞에 서자마자 휴대폰을 가방 깊숙이 넣었다."
    dn "휴대폰을 가방 깊숙이 넣는 손이 평소보다 급했다. 무슨 연락을 피하는지는 묻지 못했다."
    "메시지 화면 대신 서로의 얼굴을 보고 인사했다."
    s "보고 싶었어. 이번 주는 메시지로만 주고받으니까 할 말이 더 쌓이더라."
    d "저도요. 일요일에 걸었던 데 생각도 났고요."
    s "[memory['seoyun_walk_detail']], 그거? 나도 생각났어."
    "함께 저녁을 먹었다. 서윤은 오늘 만나려고 꺼내 입었다는 옷의 소매를 정리했다."
    d "피칭 끝나면 [memory.get('seoyun_private_name', '서윤 씨')] 친구들한테 저도 소개해 주실래요?"
    s "벌써 공개 연애 신청이야? 경쟁 PT보다 떨리는데~"
    d "농담 아니에요. 회사에서 [memory.get('seoyun_private_name', '서윤 씨')] 마주쳤을 때 언제까지 모른 척해야 하나 싶기도 하고요."
    "서윤은 냅킨을 접다가 같은 모서리를 다시 눌렀다."
    s "...그건 다음에 제대로 얘기하자. 겁나니까 장난부터 나왔네. 피칭 끝나기 전엔... 좀 복잡해."
    dn "그 전화 얘기를 하는 건지, 회사 얘기를 하는 건지 구분이 안 갔다."
    d "복잡한 게 저 때문이에요, 아니면 다른 누구 때문이에요?"
    "서윤이 접던 냅킨을 놓았다. 대답까지 평소보다 오래 걸렸다."
    s "...너 때문은 아니야. 그건 확실해. 나머지는... 오늘 말하면 다 망칠 것 같아. 도망은 안 가."
    d "그럼 월요일 저녁에요. 그 얘기 하나만 들으러 갈게요."
    s "응. 일곱 시에 카페에서 봐. 그땐 오늘 못 한 얘기부터 할게."
    $ remember("seoyun_future_question", "주변에 서로를 소개하고 공개적으로 만나고 싶다는 제안, 서윤이 피칭을 이유로 미룸")
    $ remember("seoyun_future_question_status", "아직 제대로 답하지 않은 질문")
    $ remember("seoyun_r13_appointment", "월요일 저녁 일곱 시, 카페에서 앞으로의 관계 이야기")
    "저녁 뒤 서윤의 개인 작업실에 들렀다. 서윤은 물을 건네고 내가 옆에 앉기를 기다렸다."
    s "오늘 다시 만나서 좋아. 그건 지금 분명히 말할 수 있어. 오늘은 여기서 같이 밤을 보내고 싶어. 너도 괜찮으면."
    call seoyun_private_evening("r12", "special")
    dn "월요일 얘기는 여전히 마음에 걸렸다. 그래도 지금 내 대답은 따로 하고 싶었다."
    $ date_outfit_off("seoyun")
    $ award_once("seoyun_R12", "seoyun", 4)
    $ progression_note_ending()
    return
