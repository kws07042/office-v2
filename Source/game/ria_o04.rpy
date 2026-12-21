# 리아 O04 — 단골 포차 취기 플러팅부터 역 앞 네온 모텔 직행까지 전면 19+ 개편.

label ria_o04_offer:
    if not dating or active_route != "ria" or "ria_R15" not in completed or memory.get("ria_o04_outcome"):
        return
    if not any(memory.get(key) == "shared" for key in ("ria_r07_intimacy", "ria_r12_intimacy", "ria_r15_intimacy")):
        return

    $ progression_enter("ria_o04_offer")
    $ progression_checkpoint("ria_o04_offer")
    $ chapter = "리아 O04 · 오늘은 집으로 안 보낼 거야"
    $ location = "목요일 밤 · GY브랜딩 앞"
    "퇴근길 빌딩을 나서자마자 리아가 내 코트 자락을 확 잡아채더니 골목 그늘로 끌어당겼다."
    $ closeup("close")
    $ face("ria", "blush")
    r "[ri('오늘 바로 집에 갈 생각 마. 역 뒤에 내 단골 포차 가서 소주 마시자. …나 오늘 너한테 좀 취하고 싶거든.', '오늘 바로 집에 갈 생각 마세요. 역 뒤 포차에서 소주 마셔요. …오늘 도현 씨한테 좀 취하고 싶거든요.')]"
    $ progression_enter("ria_o04_offer.choice01")
    $ progression_checkpoint("ria_o04_offer.choice01")
    menu:
        "리아의 허리를 감싸 안으며 단골 포차로 바로 향한다.":
            d "[ri('좋지. 오늘 취하면 내가 끝까지 책임지고 데리고 간다?', '좋죠. 오늘 취하시면 제가 밤새 책임집니다?')]"
        "오늘은 너무 피곤해서 아쉽지만 집에서 쉬겠다고 달랜다.":
            d "[ri('오늘은 컨디션이 바닥이라 아껴 뒀다가 다음에 밤새 마시자.', '오늘은 컨디션이 바닥이라 다음에 밤새 마셔요.')]"
            r "[ri('쳇… 봐준다! 대신 다음번엔 막차 끊길 때까지 빼기 없기야!', '쳇… 다음번엔 막차 끊길 때까지 빼기 없기예요!')]"
            $ face("ria")
            $ closeup(None)
            $ remember("ria_o04_outcome", "skipped")
            return

    $ location = "목요일 밤 · 역 뒤 골목 포차 구석"
    "주황색 천막 포차 가장 구석 자리. 소주 반 병쯤 비우자 리아가 아예 의자를 내 옆으로 바짝 붙여 앉아 테이블 아래로 내 허벅지 위에 자기 손을 얹었다."
    $ silk_sfx("coat_rustle")
    $ closeup("intimate")
    r "[ri('하아… 술 들어가니까 몸이 뜨거워. 야, 너 아까부터 내 입술만 보고 있는 거 다 알거든?', '술 들어가니까 몸이 확 달아오르네요… 아까부터 제 입술만 보시는 거 다 알거든요?')]"
    d "[ri('안주보다 네가 훨씬 달아 보여서 그래. 손은 왜 자꾸 위로 올라오는데?', '안주보다 리아 씨가 더 달아 보여서요. 손 위치가 꽤 위험한데요?')]"
    "리아의 손가락이 내 허벅지 안쪽을 느릿하게 쓸어 올리며 발칙하게 힘을 주었다."
    r "[ri('…참기 싫어서. 계산하고 빨리 나가자, 응?', '…더는 참기 싫어서요. 빨리 계산하고 나가요, 네?')]"

    $ location = "목요일 깊은 밤 · 네온 불빛 번지는 역 뒤 골목"
    "포차를 나오자마자 리아가 지하철역 반대편, 은은한 조명이 켜진 부티크 모텔 골목 쪽으로 내 손목을 잡아끌었다."
    $ face("ria", "blush")
    r "[ri('오늘은 길 잃은 거 아냐. 내 집까지 가는 지하철 타는 시간도 아까워서 그래.', '오늘은 길 잃은 거 아니에요. 집까지 가는 시간도 아까워서 멈춘 거예요.')]"
    "리아가 까치발을 들어 내 귓가에 뜨거운 술기운이 섞인 숨을 불어 넣었다."
    r "[ri('저기 들어가서… 오늘 밤새 나 안아 줄래? 속옷도 예쁜 거 입고 왔단 말이야.', '저기 들어가서… 밤새 저 안아 주실래요? 오늘 속옷도 예쁜 거 입고 왔단 말이에요.')]"
    $ progression_enter("ria_o04_offer.choice02")
    $ progression_checkpoint("ria_o04_offer.choice02")
    menu:
        "말없이 리아의 허리를 끌어안고 곧장 모텔 방으로 들어간다.":
            d "[ri('그런 말을 길 한복판에서 하면 어떡해. 들어가자, 오늘 한숨도 못 잘 줄 알아.', '길 한복판에서 그런 유혹을 하시면 어떡해요. 들어가요, 오늘 밤새 안 재울 겁니다.')]"
            $ location = "목요일 깊은 밤 · 역 뒤 모텔 거울 방"
            $ silk_sfx("door_lock")
            $ cg("ria_o04")
            "모텔 방문이 잠기기가 무섭게 리아를 벽에 밀어붙였다. 전면 거울에 달아오른 우리 둘의 몸이 겹쳐 비쳤다."
            r "[ri('흐으읍…! 응, 츄웁… 하아, 거울에 우리 다 비쳐… 그래서 더 야해… 빨리 벗겨 줘…', '흐으읍…! 하아… 거울에 다 비쳐서 더 야해요… 빨리 만져 주세요…')]"
            d "[ri('네가 먼저 불 지른 거야. 아침까지 후회해도 안 멈춘다.', '리아 씨가 먼저 불 지르신 겁니다. 아침까지 안 멈출 거예요.')]"
            $ remember("ria_o04_outcome", "motel")
            $ event_play_text_scene("ria_o04:motel", r)
            scene bg plain with fade
        "골목 어둠 속에서 진하게 키스만 나누고 아슬아슬하게 바래다준다.":
            $ silk_sfx("coat_rustle")
            d "[ri('오늘은 집까지 곱게 보내 줄게. 대신 여기서 키스 오 분만 하고.', '오늘은 곱게 바래다드릴게요. 대신 여기서 키스만 실컷 하고요.')]"
            "골목 벽에 기대 긴 입맞춤을 나누자 리아가 다리에 힘이 풀려 내 품에 주저앉을 뻔했다."
            r "[ri('하아… 나쁜 놈, 이렇게 애만 태워 놓고 보내기야…?', '하아… 이렇게 애만 태워 놓고 보내시기예요…?')]"
            $ remember("ria_o04_outcome", "walk")
        "취기가 과하니 오늘은 역 개찰구까지 안전하게 데려다준다.":
            d "[ri('오늘은 술기운 때문일 수도 있으니까, 맨정신일 때 더 진하게 하자.', '오늘은 취하셨으니까, 다음번에 맨정신으로 밤새 안아 드릴게요.')]"
            r "[ri('흥… 나 안 취했거든?! 다음번엔 가운만 입고 기다릴 거야!', '흥… 안 취했거든요?! 다음엔 진짜 안 봐줄 거예요!')]"
            $ remember("ria_o04_outcome", "home")

    $ face("ria")
    $ closeup(None)
    $ location = "금요일 아침 · 개인 메시지"
    if memory.get("ria_o04_outcome") == "motel":
        call phone_deliver("ria_o04_morning_motel", "ria", ri("출근하는데 아직도 허리랑 허벅지 안쪽이 얼얼해… 어제 거울 앞에서 네가 했던 거 생각나서 지하철에서 내내 다리 꼬고 있는 중 ♡ 오늘 밤에도 또 볼래?", "출근했는데 아직도 허벅지가 떨려요… 어젯밤 거울 앞에서 하신 거 자꾸 떠올라서 큰일 났어요 ♡ 저녁에 또 봐요!"), important=True)
    elif memory.get("ria_o04_outcome") == "walk":
        call phone_deliver("ria_o04_morning_walk", "ria", ri("어제 골목에서 키스만 하고 보내서 밤새 뒤척였잖아!! 조만간 각오해~", "어제 키스만 하고 보내셔서 밤새 잠 설쳤잖아요!! 다음엔 각오하세요~"), important=True)
    else:
        call phone_deliver("ria_o04_morning_home", "ria", ri("어제 신사인 척 바래다준 거 점수 줬어 ㅋㅋ 다음번엔 브레이크 없다~", "어제 매너 있게 보내 주신 거 기억해 둘게요 ㅋㅋ 다음번엔 브레이크 없어요~"), important=True)
    return
