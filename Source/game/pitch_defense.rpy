# R16 연말 피칭 질의응답에서 플레이어가 직접 고르는 '받쳐 주기' 선택.
# 브라우저 시안 Preview/pitch-qa-v001.html의 질의응답 리듬을 본편 대사로 옮긴 것.
#  - 호감도(affinity)·완료 목록(completed)·마음 점수는 바꾸지 않는다. 기록(memory)과 하트 피드백만 남긴다.
#  - 기존 순차 회귀 테스트의 선택지 순서를 지키기 위해, 테스트 중에는
#    dopamine_choices_in_test가 켜진 전용 검사에서만 선택지가 열린다.

init python:
    PITCH_DEFENSE_KINDS = ("evidence", "pass", "boundary")

    def pitch_defense_open():
        # 실제 플레이에서는 항상 열고, 테스트 중에는 전용 검사에서만 연다.
        return not renpy.is_in_test() or getattr(renpy.store, "dopamine_choices_in_test", False)

default pitch_cb_kind = None

label r16_pitch_defense(who):
    if not pitch_defense_open():
        return
    $ silk_sfx("pen_down")
    "심사석 끝에서 마지막 질문이 나왔다. “좋은 얘기인데, 현장에서 안 되면 누가 책임집니까?”"
    $ closeup("close")
    if who == "ria":
        "리아가 대답하려다 반 박자 멈췄다. 책상 아래 리아의 운동화 끝이 도현의 구두를 톡 건드렸다."
    elif who == "jihyun":
        "지현이 또 혼자 일어서려는 게 보였다. 어깨가 먼저 굳었다."
    elif who == "yujin":
        "유진의 시선이 리모컨에서 도현에게로, 다시 심사석으로 옮겨 갔다. 숨을 한 번 삼키는 소리가 들렸다."
    else:
        "정민재가 펜 끝으로 책상을 두 번 두드렸다. 서윤의 웃음이 아주 잠깐, 굳었다."
    menu:
        "현장 사진과 수치부터 띄워 받친다.":
            $ silk_sfx("click")
            d "제가 보충드리겠습니다. 시험 운영 때 찍은 사진과 대기 시간 기록입니다. 다음 장입니다."
            "화면에 사진 두 장과 숫자 한 줄이 떴다. 질문한 심사위원이 몸을 앞으로 기울였다."
            $ remember(who + "_r16_pitch_defense", "evidence")
        "그 사람에게 마이크를 넘기고 고개를 끄덕인다.":
            "도현은 말 대신 마이크를 그쪽으로 밀어 주고, 아주 작게 고개를 끄덕였다."
            if who == "ria":
                r "현장 책임은 제가 집니다. 그래서 교대 시간마다 제가 직접 확인하게 짜 뒀어요."
            elif who == "jihyun":
                j "제가 집니다. 다만 혼자가 아니라, 담당별로 나눠서요. 그게 이번 안의 핵심입니다."
            elif who == "yujin":
                y "디자인이 현장에서 안 보이면 제 책임이에요. 그래서 설치 전날 제가 직접 가서 볼 거예요."
            else:
                s "카피가 현장에서 안 읽히면 제 책임이죠. 그래서 세 번 읽혀 봤어요. 기록 드릴게요."
            "목소리가 흔들리지 않았다. 심사석 가운데 남자가 처음으로 메모를 했다."
            $ remember(who + "_r16_pitch_defense", "pass")
        "멈추는 조건과 담당 범위를 붙여 막는다.":
            $ silk_sfx("pen_down")
            d "한 곳에서 먼저 시험하고, 대기 십오 분을 넘으면 그 자리에서 멈춥니다. 멈추는 판단은 현장 담당이 바로 내립니다."
            "‘멈춘다’는 말에 심사석 분위기가 오히려 풀렸다. 누군가 작게 “그게 현실적이네요”라고 했다."
            $ remember(who + "_r16_pitch_defense", "boundary")
    $ silk_sfx("coat_rustle")
    if who == "ria":
        "책상 아래에서 리아의 새끼손가락이 도현의 손가락에 한 번 걸렸다가 떨어졌다."
    elif who == "jihyun":
        "지현이 자리에 앉으며, 아무도 못 보게 도현 쪽 의자 팔걸이를 한 번 짚었다."
    elif who == "yujin":
        "유진이 리모컨을 내려놓으며 책상 아래로 도현의 소매 끝을 살짝 잡았다."
    else:
        "서윤이 마이크를 밀어 두고, 책상 아래에서 도현의 손등을 손끝으로 한 번 쓸었다."
    $ bond_moment(who, 2, "함께 막아 낸 질문 · 마음이 가까워졌다")
    $ closeup(None)
    return

label r16_pitch_callback(who):
    $ pitch_cb_kind = memory.get(who + "_r16_pitch_defense")
    if pitch_cb_kind not in PITCH_DEFENSE_KINDS:
        return
    $ closeup("intimate")
    if who == "ria":
        if pitch_cb_kind == "evidence":
            r "[ri('사진 띄울 때 알았어. 내가 찍은 거 하나도 안 버리고 갖고 있었구나.', '사진 띄우실 때 알았어요. 제가 찍은 거 하나도 안 버리고 갖고 계셨구나.')]"
        elif pitch_cb_kind == "pass":
            r "[ri('마이크 밀어 줄 때. 그때 나 진짜 일하는 사람 된 것 같았어.', '마이크 밀어 주실 때요. 그때 저 진짜 일하는 사람 된 것 같았어요.')]"
        else:
            r "[ri('멈춘다는 말, 멋있었어. 나는 맨날 더 하자고만 하는데.', '멈춘다는 말, 멋있었어요. 저는 맨날 더 하자고만 하는데.')]"
    elif who == "jihyun":
        if pitch_cb_kind == "evidence":
            j "자료 넘길 때 네가 먼저 일어서더라. ...나 그거 좀 반했어."
        elif pitch_cb_kind == "pass":
            j "마이크 넘겨줄 때, ‘혼자 아니에요’라고 하는 것 같았어. 그래서 ‘나눠서’라고 말할 수 있었어."
        else:
            j "멈추는 조건, 내가 쓰려던 문장이었어. 네가 먼저 말해서... 처음으로 안 억울했어."
    elif who == "yujin":
        if pitch_cb_kind == "evidence":
            y "사진 띄워 주셨을 때 손 떨리는 거 멈췄어요. 제 그림이 진짜 현장에 서 있더라고요."
        elif pitch_cb_kind == "pass":
            y "고개 끄덕여 주신 거, 봤어요. 그거 보고 ‘제 책임이에요’가 나왔어요."
        else:
            y "멈출 수 있다고 하니까 이상하게 무섭지 않았어요. 도망칠 데가 있는 게 아니라, 같이 볼 사람이 있는 거라서요."
    else:
        if pitch_cb_kind == "evidence":
            s "기록 띄울 때 정민재 표정 봤어? 나 삼 년 만에 처음 이긴 기분이었어~"
        elif pitch_cb_kind == "pass":
            s "마이크 밀어 줄 때 손이 안 떨리더라. 네가 옆에 있는 거 알아서."
        else:
            s "멈춘다는 말, 그 사람은 평생 못 하던 말이야. 넌 그걸 회의실에서 하더라."
    $ silk_sfx("coat_rustle")
    $ closeup("close")
    return
