# Adult colleague from another team. Personal choices do not affect job evaluation.
default jihyun_prepared = False

label jihyun_r01:
    $ progression_enter("jihyun_r01")
    $ progression_checkpoint("jihyun_r01")
    $ cream_focus = "jihyun"
    $ chapter = "지현 R01 · 팀장님 말고 여자로"
    $ location = "목요일 늦은 오후 · 블라인드 친 회의실"
    "회의가 끝나고 팀원들이 다 빠져나간 뒤, 지현이 문고리를 잡은 채 낮게 나를 불러 세웠다."
    $ closeup("close")
    j "…잠깐, 도현 씨. 일 분만 남아."
    d "자료에 수정할 게 남았습니까?"
    j "아니, 일 얘기 아냐. …오늘 밤에 나랑 밖에서 따로 봐. 회사 사람들 안 오는 조용한 바가 있어."
    "그때 복도에서 다른 팀 과장이 고개를 들이밀자 지현은 순식간에 차가운 팀장 표정으로 펜 뚜껑을 탁 닫았다."
    j "자세한 건 개인 메시지로 보낼게."
    $ closeup(None)
    $ location = "목요일 퇴근 직후 · 개인 메시지"
    call phone_deliver("jihyun_r01_invite", "jihyun", "오늘 밤 일곱 시 반, 뒷골목 지하 위스키 바로 와\n정장 재킷은 벗고 편하게 와도 돼", contact="jihyun", important=True)
    call phone_deliver("jihyun_r01_accept", "dohyun", "일곱 시 반에 맞춰 가겠습니다\n오늘 밤엔 팀장님이라고 안 불러도 됩니까?", contact="jihyun")
    call phone_deliver("jihyun_r01_question", "jihyun", "…와서 내 얼굴 보고 직접 물어봐", contact="jihyun")
    $ remember("jihyun_r01_appointment", "목요일 밤 일곱 시 반, 뒷골목 지하 위스키 바")
    $ location = "같은 목요일 밤 일곱 시 반 · 어두운 지하 위스키 바 부스"
    "조명이 낮게 깔린 지하 바 안쪽 부스. 먼저 와 있던 지현을 본 순간 숨이 잠깐 멎었다. 회사에서의 딱딱한 정장 대신, 몸의 굴곡을 부드럽게 감싸는 버건디색 슬림 니트 원피스 차림으로 머리를 길게 풀어 내리고 있었다."
    $ closeup("close")
    $ face("jihyun", "blush")
    j "…그렇게 뚫어져라 보지 마. 퇴근하고 집 들렀다 나오느라 갈아입은 것뿐이야."
    d "너무 잘 어울리셔서요. 회사에서 이 차림이셨으면 팀원들 아무도 일 못 했을 겁니다."
    j "…앉기나 해. 첫 잔은 내가 마시던 싱글 몰트로 시켜 뒀어."
    "좁은 원형 테이블 아래로 지현의 검은 스타킹 무릎이 내 다리와 아슬아슬하게 맞닿았다. 위스키 온더록스의 얼음이 달그락거리는 사이 지현이 턱을 괴고 나를 바라봤다."
    j "아까 메시지로 물었지, 팀장님이라고 안 불러도 되냐고. 그 대답은 이따 할게. 너부터 말해 봐. 오늘 밤 뭐가 제일 궁금한데?"
    $ progression_enter("jihyun_r01.choice01")
    $ progression_checkpoint("jihyun_r01.choice01")
    menu:
        "낮에 팀장님으로 참느라 쌓인 긴장을 오늘 밤 제가 다 풀어 드리고 싶다고 한다.":
            d "낮엔 늘 완벽하게 선 그으시잖아요. 오늘 밤엔 저한테만 빈틈 보여 주셔도 됩니다."
            $ face("jihyun", "blush")
            j "…빈틈 보여 주면 네가 어떻게 할 건데? 벌써 충분히 선 넘어와 놓고."
            d "더 넘어갈 겁니다. 지현 씨가 싫다고 안 하실 때까지요."
            j "…하, 첫 잔도 다 안 비웠는데 벌써 열 오르네."
            $ remember("jihyun_r01_topic", "decision")
        "밤에 혼자 방에서 무방비하게 있을 때의 지현이 궁금하다고 도발한다.":
            d "회사 밖에서 머리 풀고 계신 모습을 보니까, 밤에 집에서 혼자 계실 땐 얼마나 더 부드러우실지 욕심이 납니다."
            $ face("jihyun", "blush")
            j "…너 은근히 사람 애태우는 말만 골라서 하더라. 집에선 그냥 조립 키트 만지작거리며 혼자 술 한잔해."
            d "조만간 그 옆자리에 제가 들어가도 되겠습니까?"
            j "…오늘 네가 하는 거 봐서 결정할게."
            $ remember("jihyun_r01_topic", "hobby")
        "다른 사람 말고 왜 하필 저를 밤에 단둘이 부르셨는지 단도직입적으로 묻는다.":
            d "왜 하필 저였습니까? 팀장님이 퇴근 후에 남자를 단둘이 부르는 분은 아니잖아요."
            "지현이 얼음 잔을 내려놓고 피하지 않은 채 내 눈을 깊게 응시했다."
            $ face("jihyun", "blush")
            j "…회의 시간마다 네 시선이랑 손끝이 자꾸 신경 쓰여서 일에 집중이 안 됐어. 확인해 봐야겠더라고, 내 착각인지 아닌지."
            d "착각 아닙니다. 저도 회의 내내 팀장님만 봤으니까요."
            j "…대답 한번 위험하게 하네, 진짜."
            $ remember("jihyun_r01_topic", "why_me")
    $ closeup("intimate")
    "두 번째 잔이 비워질 무렵, 지현의 뺨에 발그레한 취기가 돌았다. 지현이 잔을 집으려다 내 손등 위에 자기 손가락을 겹치듯 얹었다."
    $ silk_sfx("coat_rustle")
    j "…손 치우지 마. 지금 내 손 차가운지 네가 봐 달라고 올린 거야."
    "내가 손바닥을 뒤집어 지현의 가녀린 손을 단단히 감싸 쥐고 엄지로 손목 맥박이 뛰는 곳을 느릿하게 문질렀다."
    $ face("jihyun", "blush")
    j "흐읏… 손목 안쪽은 간지러워… 심장 빨리 뛰는 거 다 들키잖아."
    "바 밖으로 나온 밤거리에서 지현이 코트 깃을 여미며 한 발짝 내게 다가섰다."
    j "토요일 두 시. 동네 서점 앞에서 봐. …그날은 회사 생각 하나도 안 하고 네 옆에만 있을 테니까."
    $ face("jihyun")
    $ closeup(None)
    $ remember("jihyun_r02_appointment", "토요일 오후 두 시, 동네 서점 앞")
    $ award_once("jihyun_R01", "jihyun", 4)
    $ progression_note_ending()
    return

label jihyun_r02:
    $ progression_enter("jihyun_r02")
    $ progression_checkpoint("jihyun_r02")
    $ chapter = "지현 R02 · 오늘은 네가 정해 줘"
    $ location = "금요일 오후 · 회의 공간"
    "금요일 오후. 회의가 끝나고 지현이 수첩을 덮다 말았다. 토요일 칸에 물음표 하나가 적혀 있었다."
    j "하나 물어봐도 돼. 업무 아니야."
    d "네, 팀장님."
    j "내일 두 시 말이야. 만나자고는 내가 해 놓고, 막상 뭘 할지는 아직 못 정했어. 넌 쉬는 날 보통 뭐 해?"
    "농담인 줄 알고 웃으려다 말았다. 지현의 얼굴은 보고서를 검토할 때만큼 진지했다."
    d "전 그냥 걸어요. 서점에 들렀다가, 배고프면 눈에 보이는 데서 먹고요."
    j "계획 없이?"
    d "계획 없이요."
    j "그게 되는구나."
    "지현이 물음표 옆에 뭔가를 적었다. 거꾸로 봐서 정확하진 않았지만 '걷기(계획 X)'처럼 보였다."
    j "그럼 내일은 네가 말한 대로 해 보자. 대신 나, 못 견디면 중간에 일정 짤 수도 있어."
    d "그럼 내일은 그 수첩, 제가 맡아 둘게요."
    "지현이 수첩을 가슴 쪽으로 당겼다. 그러면서도 웃고 있었다."
    dn "내일은 길도 내가 보고 시간도 내가 보자. 그 수첩이 주머니에서 나올 일 없게."
    $ location = "토요일 오후 두 시 · 동네 서점 앞"
    "지현은 가벼운 가방 하나를 들고 서 있었다. 나를 보자 휴대폰의 일정표를 닫았다."
    dn "내가 아직 시간도 안 물었는데 바로 화면부터 껐다."
    j "네 시엔 집에 갈 거야. 그 전까진 좀 쉬자. 어디부터 갈지는 네가 골라 줘."
    d "두 시간이면 충분하겠네요. 시끄러운 데는 저도 빼고요. 음료는 차가운 거 괜찮으세요?"
    j "따뜻한 거. 그거 말곤 다 맡길게."
    $ progression_enter("jihyun_r02.choice01")
    $ progression_checkpoint("jihyun_r02.choice01")
    menu:
        "찻집에서 따뜻한 차부터.":
            d "서점은 다음에 보고, 저 찻집 어때요? 앉아서 얘기 좀 하고 싶어요."
            j "그래. 자리도 네가 골라 줘."
            $ location = "같은 토요일 오후 · 조용한 찻집"
            "따뜻한 차를 하나씩 시켰다. 지현은 창밖을 한 번 보고서야 내 쪽을 봤다."
            "내가 따뜻한 찻잔 쪽으로 손을 뻗자 지현이 잔받침을 가까이 밀어 줬다."
            j "일단 식기 전에 마셔. 나 쳐다보다 다 식겠다."
            d "차도 보고 있었어요. 순서는 좀 밀렸지만요."
            "지현이 찻잔을 들어 향을 맡았다. 나는 한 모금 마신 뒤 잔을 내려놓았다."
            j "어때?"
            d "첫 모금보다 두 번째가 낫네요. 아까는 뜨거운 줄도 모르고 마셔서."
            j "뜨거우면 뜨겁다고 해. 참는다고 차가 빨리 식진 않아."
            d "네. 이번엔 좀 기다렸다 마실게요."
            "지현도 바로 마시지 않고 찻잔을 손 안에서 천천히 돌렸다."
            j "나도. 아까 나도 좀 데었어."
            $ remember("jihyun_r02_plan", "tea_first")
            $ remember("jihyun_r02_action", "도현이 고른 조용한 찻집에서 따뜻한 차를 각자 선택함")
        "공원 한 바퀴, 돌아와서 차 한 잔.":
            d "저 공원까지만 걸을까요? 돌아와서 차 마시면 네 시 전에 끝나요."
            j "응. 길은 돌아가도 돼. 돌아갈 시각만 그대로 두고."
            $ location = "같은 토요일 오후 · 공원 산책길"
            "공원 입구에서 한 바퀴만 걸었다. 지현은 시계를 보려다 손목을 내리고 나와 보폭을 맞췄다."
            d "전 지금 정도 속도가 좋네요. 옆에서 얘기하기도 편하고요."
            j "나도. 근데 아까 그 갈림길에서 좀 망설였지?"
            d "들켰어요? 돌아가는 길이 더 좋아 보여서요."
            j "그럼 돌아가자. 네 시는 아직 안 됐으니까."
            "갈림길로 돌아가자 내가 멈춰 섰다. 길은 금방 끝나고 벤치 하나가 나왔다."
            d "생각보다 금방 끝나네요. 숨겨진 산책로인 줄 알았는데."
            j "그럼 앉았다 가자. 돌아온 보람은 있어야지."
            d "벤치 보고 이렇게 반가운 건 처음이에요."
            j "내가 먼저 봤어. 거기까지는 내가 안내한 걸로 해."
            "잠깐 앉았다가 돌아오는 길에 따뜻한 차를 샀다. 지현은 이번엔 내가 가자는 길을 따라 걸었다."
            $ remember("jihyun_r02_plan", "walk_then_tea")
            $ remember("jihyun_r02_action", "공원 한 바퀴 뒤 따뜻한 차, 귀가 시각 유지")
        "서점 한 선반, 그다음 찻집.":
            d "전 서점 잠깐 보고 차 마시는 순서가 좋아요. 팀장님은 꼭 하고 싶은 거 있으세요?"
            j "책등 예쁜 데. 너 지금 내용도 안 보고 사냐고 하려 했지?"
            d "아직 아무 말도 안 했어요!"
            j "그럼 내가 자백한 셈이네. 내용은 앉아서 볼 거야."
            d "그럼 책등 예쁜 선반 하나만요. 그다음엔 제가 찾은 찻집으로요."
            "한 선반 앞에서 지현은 반듯한 책등을, 나는 비스듬히 누운 책을 집었다."
            j "일부러 반대로 집는 거 아니지?"
            d "아뇨. 저건 혼자 누워 있길래 눈에 띄었어요."
            "지현이 그 책을 똑바로 세워 주고 한 발 물러났다."
            d "지금은 덜 궁금해졌는데요."
            j "다시 눕히지는 마. 이제 내가 내용이 궁금해졌으니까."
            "서로 집었던 제목을 외워 두고 찻집으로 옮겼다. 나가기 전, 지현은 반듯해진 책등을 한 번 더 돌아봤다."
            $ location = "같은 토요일 오후 · 서점 옆 찻집"
            $ remember("jihyun_r02_plan", "choose_together")
            $ remember("jihyun_r02_action", "서점 한 선반의 제목을 고르고 도현이 고른 찻집으로 이동함")
    $ remember("jihyun_r02_delegated_scope", "네 시 귀가, 조용한 장소·따뜻한 음료, 장소와 순서는 맡기거나 함께 좁힘")
    if c06_person == "jihyun" and c06_topic == "weekend":
        j "주말엔 소파에서 조립 키트나 만진다고 했던 거, 오늘은 거짓말이 됐네. 키트 대신 네가 고른 길로 나왔으니까."
    elif c06_person == "jihyun" and c06_topic == "place":
        j "그때는 티백만 쥐여 보냈는데. 오늘은 같이 앉아서 마셨네."
    else:
        j "다음 일정 안 정해 놓고도 앉아 있을 수 있구나. 나."
    d "그럼 질문 하나만 할게요. 저 만나 보고 제일 의외였던 거 뭐예요?"
    j "말 안 돌리는 거. 일할 때만 그런 줄 알았어."
    d "오늘은 회의도 아닌데 굳이 말을 돌릴 게 있나요."
    j "그래. 그럼 나도 곧장. 오늘 좋았어. 너랑 있어서."
    "네 시가 되기 전에 서점 앞에서 택시를 잡았다. 바래다주겠다며 따라 타자, 지현은 말없이 안쪽으로 자리를 옮겼다."
    call adult_r02_tension("jihyun")
    "집 앞에서 택시를 내리던 지현이 고개를 한 번 더 돌렸다."
    j "오늘 마신 차 이름, 나중에 보내. 또 마시고 싶어졌으니까."
    d "차 이름이요? 메뉴판에 있던 건데요."
    j "메뉴판에 있던 건 나도 알아. 네가 고른 거라서 다시 묻는 거야."
    j "보통은 아는 메뉴만 시켜. 근데 네가 고른 거, 이름도 처음 듣는데 맛있더라."
    d "그럼 다음에도 제가 골라요?"
    j "한 번만 더. 그다음엔 내가 고를 거야. 이번엔 무난한 거 말고."
    $ remember("jihyun_r02_time_kept")
    $ location = "같은 토요일 저녁 · 지현의 집 — 지현 시점"
    "지현은 덜 끝낸 조립물을 책상 위에 두고 오늘 마신 차 이름을 메모했다. 옆엔 다음에 보여 주고 싶은 부품 하나를 올려 뒀다."
    jn "쉬자는 말이 내 입에서 다 나오네. 다음엔 설명할 거리부터 찾지 말자."
    $ cream_focus = None
    dn "지현이 세 번 웃었다. 내가 이거 하자고 할 때마다."
    $ award_once("jihyun_R02", "jihyun", 7)
    $ progression_note_ending()
    return

label jihyun_r03:
    $ progression_enter("jihyun_r03")
    $ progression_checkpoint("jihyun_r03")
    $ chapter = "지현 R03 · 네 안을 다시 봤어"
    $ location = "월요일 오전 · 탕비실"
    "월요일 오전. 탕비실에서 지현과 마주쳤다. 토요일 이후 처음이었다."
    j "주말 잘 쉬었어?"
    d "네. 팀장님은요?"
    j "쉬어 봤어. 일요일에 네 말대로 그냥 걸었거든. 이십 분 만에 돌아오긴 했지만."
    d "이십 분이면 처음치고 길어요."
    j "그래? 십 분쯤 지나니까 불안하더라. 어디로 가는지 모르는 게."
    "지현이 커피를 내리면서 덧붙였다."
    j "근데 돌아오는 길에 처음 보는 꽃집이 있었어. 삼 년을 다닌 길인데."
    d "계획이 있었으면 못 봤겠네요."
    j "응. 내가 맨날 반대편으로만 다녔더라."
    "문 쪽에서 발소리가 났다. 지현은 한 걸음 물러서며 목소리를 평소대로 돌렸다."
    j "오후에 검토. 네 메모 가져와."
    d "네, 팀장님."
    "나가다 말고 지현이 아주 작게 말했다."
    j "꽃집 얘기는 너한테만 한 거야."
    dn "삼 년이나 지나다닌 꽃집 얘길 나한테만 했다. 월요일 아침부터 이래도 되나."
    $ location = "같은 월요일 오후 · 협업 자료 검토 자리"
    $ cream_focus = "jihyun"
    "지현은 ‘출근길 중심’이라 적은 가정을 다시 열었다. 검토할 곳에 표시하고 내 쪽으로 화면을 돌렸다."
    dn "팀장님이 먼저 자기 가정을 다시 보자고 했다. 그런 회의는 드문데."
    if memory.get("jihyun_intro") == "evidence":
        j "점심에 다시 와도 되냐는 질문, 다시 봤어. 몇 분 얘기라도 출근길만 보긴 어렵겠네."
    elif memory.get("jihyun_intro") == "check_later" and memory.get("jihyun_followup_delivered"):
        j "다음 날 준 메모 봤어. 기록 없는 데도 표시해 줬더라. 그쪽 시간대부터 더 볼게."
    elif memory.get("jihyun_intro") == "check_later":
        j "더 본다고 했지? 결과는 아직이니까 아는 데까지만 보자."
    elif memory.get("jihyun_intro") == "compare":
        j "첫날 비교했던 두 시간대, 둘 다 다시 볼 거야. 어느 쪽이 맞는진 아직 몰라."
    else:
        j "이 시간대부터 다시 보자. 당장 확인할 수 있는 건 어디까지야?"
    "지현은 내가 쓴 메모를 시간대 표 옆에 붙였다."
    $ progression_enter("jihyun_r03.choice01")
    $ progression_checkpoint("jihyun_r03.choice01")
    menu:
        "생각을 바꾼 이유가 좋았다고 말한다.":
            d "팀장님이 먼저 틀렸다고 하시는 거, 처음 봤어요. 녹음해 둘 걸 그랬네요."
            j "녹음하면 압수야. ...근데 틀렸다고 말하는 거, 해 보니까 할 만하더라."
            $ remember("jihyun_r03_response", "reason")
        "나도 틀릴 수 있다고 웃는다.":
            d "더 보면 제 생각도 달라질 수 있어요. 현장에서 물을 건 제가 추릴게요."
            j "좋아. 난 시간대 가정 다시 본다. 왜 바꿨는지까지 같이 남기자."
            $ remember("jihyun_r03_response", "share_check")
        "팀장님이 직접 다시 본 게 좋았다고 한다.":
            d "제 메모 때문에 바꾸신 거 아니죠? 직접 다시 보신 거죠?"
            j "응. 의견을 검토한 거야. 착각하지 마. ...그래도 그렇게 물어보니까 좀 기분 좋네."
            $ remember("jihyun_r03_response", "attitude")
    $ remember("jihyun_core_understanding")
    "검토가 끝나자 회의실에는 둘만 남았다. 지현은 화이트보드에 적힌 '출근길 중심'을 지우개로 지웠다. 내가 지우개를 하나 더 집어 반대쪽부터 지웠다."
    j "안 해도 돼. 내가 쓴 거야."
    d "그 옆에 제 메모도 붙어 있잖아요. 같이 지워요."
    "지현이 지우던 손을 멈췄다. 화이트보드 한가운데에 물음표 하나만 남았다."
    j "이건 남겨 두자. 다음에 내가 또 너무 빨리 정하면 이거 가리켜."
    d "가리켜도 화 안 내시는 거죠?"
    j "화는 낼 거야. 그래도 볼게."
    "창밖은 벌써 어두웠다. 지현은 재킷을 걸치다 말고 내가 걸친 얇은 겉옷을 봤다."
    j "내일부터 더 춥대. 그 옷으로는 좀 춥겠어."
    dn "퇴근길에 목도리를 하나 샀다. 내일 하고 오면 알아볼까."
    $ location = "같은 월요일 퇴근 후 · 개인 메시지"
    if memory.get("jihyun_r01_topic") == "why_me":
        call phone_deliver("jihyun_r03_personal", "jihyun", "왜 따로 보자고 했냐고 물었지\n일 얘기 끝나도 네 다음 말이 궁금했어. 그날 못 한 답이야", contact="jihyun", important=True)
        $ remember("jihyun_r01_reason_answered")
    elif memory.get("jihyun_r01_topic") == "hobby":
        call phone_deliver("jihyun_r03_personal", "jihyun", "첫 구경꾼 자리 궁금하다며\n아직 덜 만들었어. 토요일에 보니까 넌 옆에서 재촉 안 하더라. 보여 줄게", contact="jihyun")
    else:
        call phone_deliver("jihyun_r03_personal", "jihyun", "업무 말고 하나 더\n지난 토요일 좋았어. 다음에도 회사 밖에서 보자", contact="jihyun", important=True)
    call phone_deliver("jihyun_r03_reply", "dohyun", "저도요. 금요일 저녁 일곱 시 어때요?\n따로 드릴 말씀이 있어요", contact="jihyun")
    call phone_deliver("jihyun_r03_confirm", "jihyun", "좋아. 회사 앞 카페\n무슨 얘긴지는 금요일까지 안 물어볼게", contact="jihyun")
    $ remember("jihyun_r04_appointment", "금요일 저녁 일곱 시, 회사 앞 카페")
    dn "그 한 줄 보내기까지 꽤 오래 걸렸겠지. 회의실에선 펜 뚜껑만 세 번 닫던 사람이."
    $ award_once("jihyun_R03", "jihyun", 8)
    $ progression_note_ending()
    return

label jihyun_r04:
    $ progression_enter("jihyun_r04")
    $ progression_checkpoint("jihyun_r04")
    if not memory.get("jihyun_core_understanding"):
        $ progression_note_ending()
        return
    $ chapter = "지현 R04 · 결정은 같이 하자"
    $ location = "목요일 밤 열 시 · 사무실"
    "두고 온 충전기 때문에 사무실로 돌아갔다. 불 꺼진 층에 스탠드 하나가 켜져 있었다."
    "지현이 삼각김밥 포장을 뜯고 있었다. 다른 손은 아직 마우스를 쥐고 있었다."
    j "왜 왔어. 퇴근했잖아."
    d "충전기요. 팀장님은 저녁이 그거예요?"
    j "효율적이야. 삼 분이면 먹어."
    "나는 충전기 대신 탕비실로 갔다. 컵라면 두 개에 물을 붓고 돌아와 하나를 지현의 책상에 놓았다."
    d "이것도 삼 분이에요. 대신 삼 분 동안은 아무것도 못 해요. 기다려야 해서."
    "지현이 컵라면과 모니터를 번갈아 보다가 마우스에서 손을 뗐다."
    j "삼 분 동안 뭐 해, 그럼."
    d "그냥 있어요."
    "우리는 스탠드 불빛 아래서 뚜껑 위에 젓가락을 올려 두고 앉아 있었다. 창밖으로 첫서리가 내린 주차장이 보였다."
    j "이상하네. 삼 분이 긴데, 안 아까워."
    dn "내일 저녁 일곱 시. 세 문장이나 준비했는데 방금 무슨 말부터 하려 했더라."
    $ location = "금요일 저녁 일곱 시 · 약속한 카페"
    $ cream_focus = "jihyun"
    "지현이 나를 보고 휴대폰을 가방에 넣었다. 나는 맞은편에 앉아 준비해 온 말을 속으로 한 번 더 굴렸다."
    dn "준비한 말은 세 문장이었다. 첫 문장부터 목이 말랐다."
    $ closeup("close")
    j "오늘은 네가 할 말 있다고 했지. 나도 질문 안 할게. 해."
    while not dating and not memory.get("jihyun_relationship_declined"):
        $ progression_enter("jihyun_r04.choice01")
        $ progression_checkpoint("jihyun_r04.choice01")
        menu:
            "좋아한다고 고백한다.":
                $ bgm("silence")
                d "토요일에 헤어지고 나서도 서점 앞을 괜히 한 번 더 지나갔어요. 그냥… 지현 씨랑 조금이라도 더 같이 있고 싶어서요. 저랑 사귀실래요?"
                $ cg("jihyun_r04")
                $ silk_sfx("cup_down")
                "지현은 무의식중에 물컵에서 손을 떼고, 나를 똑바로 바라봤다. 늘 신중하던 평소와 달리 대답은 망설임이 없었다."
                $ bgm("confession")
                j "응.{w=0.3} 나도 좋아해. …잠깐, 너무 빨리 대답했나. 원래는 좀 고민하는 척이라도 해야 되는데."
                d "기다리셨다는 뜻으로 알아들어도 되죠?"
                j "…맞아. 사실 나도 네 입에서 그 말 나오길 기다렸어."
                $ dating = True
                $ remember("jihyun_confession_accepted")
                dn "묻자마자 대답이 돌아왔다. 그제야 지현의 얼굴이 제대로 보였다."
                $ award_once("jihyun_R04", "jihyun", 5)
            "마음은 있지만, 겁나는 것도 말한다." if not jihyun_prepared:
                d "저 연애는 처음이에요. 회사에선 혹시 제가 너무 평소처럼 굴어도 좀 봐주세요."
                j "나도 이런 말 잘 못 해. 그래도 지금은 팀장한테 보고하는 자리 아니잖아. 늦어도 그냥 말해."
                d "일에서 의견 다르면 그대로 말할게요. 보고 싶을 때도 그냥 말할게요."
                j "회의에서 네 안에 반대했다고 삐치진 말기. 나도 네 얼굴만 보고 단정 안 할게."
                $ jihyun_prepared = True
                $ remember("jihyun_prepared_conversation")
            "이번 회차는 연애를 시작하지 않고 동료로 지낸다 — 동료 결말로 이어짐.":
                d "전 회사에서 좋은 동료로 지내고 싶어요. 그 얘기부터 드리고 싶었어요."
                $ progression_enter("jihyun_r04.choice02")
                $ progression_checkpoint("jihyun_r04.choice02")
                menu:
                    "동료로 지내겠다는 뜻을 확인한다.":
                        j "알겠어. 오늘 대답은 그대로 받을게. 일할 때 네 의견 듣는 것도 그대로고."
                        $ remember("jihyun_relationship_declined")
                        call end_common
                        $ progression_note_ending()
                        return
                    "결정을 무른다.":
                        pass
                    "지현이 원하는 걸 먼저 듣는다.":
                        $ face("jihyun", "blush")
                        j "난 너랑 사귀고 싶어. 넌 어때? 네 얘기도 다시 듣고 싶어."
                        $ face("jihyun")
    if not jihyun_prepared:
        d "저 연애는 처음이에요. 고백하는 것까진 연습해 왔는데, 그다음이 더 떨리네요."
        j "난 네가 말하기 전에 눈치챌 줄 알았어. 막상 앉으니까 아무것도 모르겠더라."
    j "회사에선 지금처럼 의견 말해. 내 부탁도 싫으면 싫다고 하고."
    d "네. 대신 싫다고 할 때 회의실 표정은 하지 마세요. 그거 진짜 무서워요."
    j "당분간 회사에는 말하지 말자. 누군가한테 말하고 싶어지면 먼저 나한테 얘기해 줘."
    $ remember("jihyun_work_boundary", "업무 검토와 연애를 구분, 사적 부탁 거절 가능, 일정·의견은 먼저 물음")
    $ remember("jihyun_publicity", "private")
    $ progression_enter("jihyun_r04.choice03")
    $ progression_checkpoint("jihyun_r04.choice03")
    menu:
        "첫 데이트 장소는 내가 정한다.":
            d "다음엔 제가 장소 후보 가져올게요. 시간은 팀장님 비는 데로요."
            j "좋아. 후보는 세 개 이상. 이번엔 기대하면서 기다릴게."
            $ remember("jihyun_next_date_plan", "dohyun_suggests")
            dn "지현이 수첩을 폈다가 다시 덮었다. 내 답을 기다려 주려나 보다."
        "각자 시간도, 같이 볼 날도 남기자고 한다.":
            d "각자 하던 것도 남겨 두고 싶어요. 같이 보는 날도 하나 잡고요."
            j "응. 너랑 있을 시간 만든다고 내 일정까지 다 비울 필요는 없겠네. 네 것도 그렇게 두자."
            $ remember("jihyun_next_date_plan", "own_and_shared")
        "팀장님 추천에 내 취향을 얹는다.":
            d "팀장님이 보여 주고 싶은 데도 궁금해요. 제 취향도 하나 끼워 넣을게요."
            j "좋아. 이번에도 조용한 데일 확률이 높긴 한데. 네 취향 들어갈 자리는 남겨 둘게."
            $ remember("jihyun_next_date_plan", "both_suggest")
    if memory["jihyun_next_date_plan"] in ("both_suggest", "dohyun_suggests"):
        j "아까는 지현 씨라고 하더니, 벌써 다시 팀장님이네."
    else:
        j "아까 지현 씨라고 불렀지. 그건 좀 낯설더라."
    d "좋아한다는 말보다 호칭이 더 오래 걸릴 수도 있겠네요."
    j "기다려 줄게. 대신 아까 그 말, 한 번만 더 해."
    d "좋아해요, 지현 씨."
    "지현이 컵 손잡이를 놓고 나를 똑바로 보았다."
    j "응.{w=0.25} 이번엔 안 서두르고 대답했어."
    $ silk_sfx("coat_rustle")
    "카페 문을 나설 때 지현의 손끝이 내 코트 소매를 짧게 스쳤다가 떨어졌다. 돌아보니 지현은 귀끝만 붉어진 채 정면을 보고 있었다."
    $ remember("jihyun_r04_complete")
    $ remember("jihyun_first_kiss_plan", "R05에서 교제 후 선택 가능, 현재는 발생하지 않음")
    $ progression_note_ending()
    return

label jihyun_early_route(full_route=False):
    $ active_route = "jihyun"
    $ cream_focus = "jihyun"
    $ phone_active_contact = "jihyun"
    call jihyun_r01
    call jihyun_r02
    call jihyun_r03
    call jihyun_r04
    if memory.get("jihyun_r04_complete") and full_route:
        call jihyun_r05
        call jihyun_o01_offer
        call jihyun_r06
        call special_scene("jihyun", 1)
        call jihyun_r07
        call jihyun_r08
        call work_mini_second
        call jihyun_r09
        call jihyun_r10
        call jihyun_o02_offer
        call jihyun_r10_after
        call jihyun_r11
        call special_scene("jihyun", 2)
        call jihyun_r12
        call jihyun_r13
        call jihyun_r14
        if dating and bond_trust("jihyun") <= BOND_BREAKUP_TRUST:
            call bond_breakup("jihyun")
        if dating and memory.get("jihyun_conflict") == "resolved":
            call jihyun_r15
            call jihyun_o03_offer
            call jihyun_r16
            if memory.get("jihyun_route_completed"):
                call jihyun_x01
                menu:
                    "후일담 읽기 — 약 반년 뒤 쉬는 날의 부탁":
                        call jihyun_e01
                    "본편 결말에서 마치기 — 후일담은 이번에 읽지 않음":
                        $ remember("jihyun_epilogue_skipped")
                    "다음에도 만나고 싶다고 한마디 나누고 후일담 읽기":
                        d "다음엔 제가 만나자고 연락할게요."
                        j "좋아. 이번엔 내가 기다리는 쪽 해 볼게."
                        $ remember("jihyun_epilogue_bridge")
                        call jihyun_e01
    elif memory.get("jihyun_r04_complete"):
        $ ending = "jihyun_early_segment_complete"
        "지현 R01~R04 내부 확인 구간을 마쳤습니다. 시작 화면의 지현 전체 대본 확인에서는 후속 이야기도 이어집니다."
    return

label jihyun_early_preview:
    $ cream_preview_active = False
    "지현 전체 대본 확인입니다. 공통의 세부 선택 기억 없이 시작하며, 최종 그림·영상·음성은 아직 준비 중입니다."
    call jihyun_early_route(full_route=True)
    return
