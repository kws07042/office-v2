# 리깅 표정 파츠 만들기

`codex/character-rigs` 브랜치(c1a5c0b7)의 `CharacterRigs/<인물>/` WebGL 리그로 게임용 몸 입상과 얼굴 파츠를 만드는 도구입니다. 결과물은 `Source/game/images/characters/<인물>/rig/`와 `Source/game/images/characters/RIG_PARTS.json`에 들어갑니다. 게임 연결 코드는 `Source/game/heroine_face_parts.rpy`에 있습니다.

## 순서

모든 경로는 직접 지정합니다. 작업용 폴더는 저장소 밖에 둡니다.

```bash
git archive origin/codex/character-rigs CharacterRigs | tar x -C "$WORK"
node render.cjs "$WORK/CharacterRigs" ria all "$WORK/frames/ria"
python3 -I process.py "$WORK/frames/ria" Source/game ria
python3 -I verify.py "$WORK/frames/ria" Source/game ria
```

1. `render.cjs`: Playwright Chromium에서 리그의 `textures.js`, `source.js`(있을 때), `face.js`, `rig.js`를 불러옵니다. `studio.js`는 불러오지 않습니다. 파일 밖으로 나가는 요청은 모두 차단합니다. 포즈 다섯 개마다 게임 표정 9종과 각 표정의 깜빡임 2단계(`_blink1`, `_blink`), 입 모양 2단계(`_talk1`, `_talk2`)를 2080×3120 PNG로 저장합니다. 몸이 그대로 있도록 고개 기울기·호흡·흔들림·머리카락 움직임은 0으로 둡니다.
2. `process.py`: 프레임을 1040×1560으로 줄입니다. 기본 얼굴(neutral)은 몸 입상 `<key>_body.png`로 저장합니다. 그 밖의 표정은 기본 얼굴과 다른 곳만, 깜빡임과 입 모양은 해당 표정과 다른 곳만 남겨 같은 상자 크기로 자릅니다. 상자 위치와 머리끝·발끝 높이는 `meta.json`에 적습니다.
3. `verify.py`: 몸 입상과 파츠를 다시 합쳐 원래 프레임과 비교합니다. 2026-12-17에 만든 판은 불투명한 부분의 최대 오차가 5/255였습니다.

`RIG_PARTS.json`은 네 명의 `meta.json`을 합쳐서 만듭니다. 출처 커밋과 표정 대응표도 함께 기록합니다.

## 실시간 리그 자산에서 만들기 (`from_live.py`)

이 환경(2026-12-18)의 헤드리스 Chromium에서는 리그가 다시 그린 얼굴 시트가 WebGL 캔버스에 반영되지 않아, `render.cjs`의 프레임이 모든 표정에서 같은 얼굴로 찍혔습니다. 그래서 리아 파츠(2026-12-18)는 실시간 리그 자산(`Source/game/images/characters/<인물>/live/`)에서 합성해 만들었습니다.

```bash
python3 -I from_live.py Source/game ria "$WORK/frames/ria"
python3 -I process.py "$WORK/frames/ria" Source/game ria
python3 -I verify.py "$WORK/frames/ria" Source/game ria
```

쉬는 자세에서는 정점 셰이더의 변위가 0이므로, 층마다 정적 텍스처나 상태별 시트를 메쉬의 쉬는 자세 사각형에 그대로 그립니다. 입을 벌릴 때 턱이 내려가는 메쉬 변형(2080 기준 약 1.6px, 파츠 해상도에서 1px 미만)은 빠집니다. 그다음 `process.py`가 쓴 `meta.json`의 값을 `RIG_PARTS.json`의 해당 포즈에 넣습니다.

## 표정 대응

| 게임 표정 | 리그 값 (눈 / 눈썹 / 입 / 홍조) |
|---|---|
| neutral | calm(원화 얼굴). 리아는 E_eye106: relaxed(1.06, arc .12) / gentle / smile 1.15 / 0.25 |
| smile | soft / gentle(없으면 up) / smile / 0.35 |
| laugh | happy / gentle / laugh / 0.6 |
| blush | down / sad / smile / 1 |
| sad | soft / sad / sad / 0.18 |
| serious | normal / stern / plain / 0 |
| surprise | wide / up / oh / 0.1 |
| pout | normal / stern / small / 0.45 |
| teary | down / sad / sad / 0.5 |

리깅이 있는 것은 네 명의 생활복(casual) pose01·02와 업무복(office) pose01·02·03입니다. 집옷·겨울옷·데이트복은 기존 표정별 정지 입상을 그대로 씁니다.
