# 프롤로그 — 금요일 심야, 불 꺼진 3층 회의실에서의 아슬아슬한 밀회를 먼저 보여 주고
# "두 달 전, 첫 출근 날"로 돌아간다. 누구의 숨결인지는 각 루트 R13(피칭 당일 밤)의
# prologue_payoff에서 회수한다.

default persistent.seen_prologue = False

label prologue:
    $ chapter = "프롤로그 · 내일 회의실에서도 볼 얼굴"
    $ location = "12월, 연말 피칭이 끝난 날 밤 열한 시 반 · 불 꺼진 3층 회의실"
    $ dialogue_cg_begin()
    $ cg("prologue_hands")
    $ silk_sfx("door_lock")
    $ bgm("silence")
    "찰칵. 안쪽에서 잠금장치가 돌아가는 소리가 유난히 크게 울렸다."
    "회식 2차가 끝난 뒤 아무도 없어야 할 3층 회의실. 반쯤 내린 블라인드 틈으로 강남의 네온 불빛만 붉게 번져 들어왔다."
    $ silk_sfx("coat_rustle")
    $ bgm("heartbeat")
    "누군가의 뜨거운 숨결이 턱 끝을 스치더니, 곧바로 내 넥타이가 거칠게 잡아당겨졌다."
    "\"…미쳤지, 진짜. 내일 아침 아홉 시에 또 아무렇지 않은 척 회의해야 하는데.\""
    "회의용 긴 테이블 끝에 걸터앉은 그녀의 무릎이 내 허벅지 사이를 파고들었다. 얇은 치마 자락 너머로 전해지는 체온이 술기운보다 훨씬 뜨거웠다."
    "\"쉿… 목소리 낮춰. 복도에 아직 경비 아저씨 돌아다니잖아.\""
    "그녀가 셔츠 첫 단추를 마저 풀어 내리며, 내 손을 잡아 자기 허리선 안쪽으로 깊숙이 끌어당겼다."
    $ silk_sfx("coat_rustle")
    "\"…그만 볼 거 아니면, 입 다물고 여기부터 만져.\""
    dn "이성 따위는 진작에 끊어졌다. 낮에는 같은 회의실에서 누구보다 진지하게 발표하던 사람이, 밤에는 내 셔츠 자락을 구기며 숨을 삼키고 있었다."
    dn "도대체 어디서부터 이렇게 선을 넘어 버렸더라. 시작은 분명, 두 달 전 첫 출근 날이었는데—"
    "— 두 달 전, 10월의 첫 출근 —"
    $ persistent.seen_prologue = True
    return

# 프롤로그 회수 — 각 루트 R13, 피칭 당일 저녁 장면 직후에 호출한다.
label prologue_payoff(who):
    if memory.get("prologue_payoff_seen"):
        return
    $ remember("prologue_payoff_seen", who)
    $ _prev_loc = location
    $ location = "피칭 당일 밤 열한 시 반 · 불 꺼진 3층 회의실"
    "회식 2차가 끝나고 다들 택시를 잡는 사이, 사무실에 두고 온 노트북을 핑계로 둘이서만 다시 3층에 올라왔다."
    $ silk_sfx("door_lock")
    "찰칵. 안쪽에서 잠금장치가 돌아가는 소리가 유난히 크게 울렸다."
    $ closeup("intimate")
    if who == "ria":
        $ face("ria", "blush")
        r "[ri('…미쳤지, 진짜. 내일 아침 아홉 시에 또 아무렇지 않은 척 회의해야 하는데.', '…미쳤죠, 진짜. 내일 아침 아홉 시에 또 아무렇지 않은 척 회의해야 하는데요.')]"
    elif who == "jihyun":
        $ face("jihyun", "blush")
        j "…미쳤지, 진짜. 내일 아침 아홉 시에 또 아무렇지 않은 척 회의해야 하는데."
    elif who == "yujin":
        $ face("yujin", "blush")
        y "…미쳤나 봐요, 저. 내일 아침 아홉 시에 또 아무렇지 않은 척 회의해야 하는데…"
    else:
        $ face("seoyun", "blush")
        s "…미쳤지, 진짜. 내일 아침 아홉 시에 또 아무렇지 않은 척 회의해야 하는데."
    "그렇게 말하면서도 먼저 내 넥타이를 잡아당긴 건 그녀 쪽이었다."
    dn "두 달 전 첫 출근 날부터 조금씩 넘어 온 선이, 결국 여기까지 왔다. 그날 밤 불 꺼진 회의실의 숨결은— 처음부터 이 사람이었다."
    $ face(who)
    $ closeup(None)
    $ location = _prev_loc
    return
