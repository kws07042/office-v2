# 실시간 리그 자산 만들기 (시험판)

`codex/character-rigs` 브랜치(c1a5c0b7)의 `CharacterRigs/<인물>/` WebGL 리그를 게임 안에서 실시간으로 움직이기 위한 자산을 만드는 도구입니다. 게임 쪽 코드는 `Source/game/live_rig.rpy`이고, 결과물은 `Source/game/images/characters/<인물>/live/<의상>_<포즈>/`에 들어갑니다. 지금은 리아 업무복 pose01(리그 포즈 번호 2) 하나만 만들어 두었습니다.

`Source/tools/rig_faces/`(정지 파츠)와 달리 몸을 굳히지 않습니다. 리그의 꼭짓점 가중치를 그대로 옮기고, 호흡·고개 기울기·끄덕임·상체 이동·머리카락 관절 18개는 게임이 매 프레임 계산해 셰이더로 넘깁니다.

## 순서

모든 경로는 직접 지정합니다. 작업용 폴더는 저장소 밖에 둡니다.

```bash
git archive origin/codex/character-rigs CharacterRigs | tar x -C "$WORK"
node export.cjs "$WORK/CharacterRigs" ria 2 "$WORK/live/ria_office_pose01"
python3 -I pack.py "$WORK/live/ria_office_pose01" Source/game ria office_pose01
```

1. `export.cjs`: Playwright Chromium에서 리그의 `textures.js`, `source.js`(있을 때), `face.js`, `rig.js`를 불러옵니다. `studio.js`는 불러오지 않고, 파일 밖으로 나가는 요청은 모두 차단합니다. 다음을 저장합니다.
   - 몸·앞머리 원본 텍스처
   - 몸·얼굴·앞머리 메쉬의 꼭짓점 가중치(`binding()` 값과 앞머리 가중치)를 담은 `fields.json`
   - 게임 표정 9종의 얼굴·눈썹 시트(깜빡임 2단계, 입 모양 2단계 포함). 표정 대응은 `rig_faces`와 같습니다.
   - 검증용 기준 프레임 5장(`rest`, `tilt`, `sway`, `breath_in`, `hair`)과 그 파라미터
2. `pack.py`: 게임용으로 묶습니다.
   - 가중치는 메쉬마다 RGB PNG 7장에 담습니다. 알파는 255로 고정해 Ren'Py가 값을 바꾸지 않게 합니다. 범위가 넓은 `lever`만 두 채널(16비트)을 씁니다.
   - 몸 텍스처는 절반 크기(1040×1560)로 줄입니다. 지금 게임 입상과 같은 해상도입니다.
   - 얼굴·눈썹 시트는 원본 크기로 두고, 같은 그림은 한 장만 저장합니다.

리아 업무복 pose01의 결과는 3.1MB입니다(같은 포즈의 정지 파츠는 2.6MB).

## 게임에서의 동작

- `live_rig.rpy`의 셰이더 `afterwork.live_rig`가 `rig.js`의 `transform()`을 그대로 옮긴 식으로 꼭짓점을 움직입니다. 층 순서는 몸 → 얼굴 시트 → 앞머리 → 눈썹 시트로 리그와 같습니다.
- 머리카락 스프링(`Hair`)과 자동 연기(`studio.js`의 `performancePose`, 세기 0.84)는 Python으로 옮겼습니다.
- 깜빡임은 2.4~5.6초 간격으로 반쯤 감음 → 다 감음 시트를 바꿔 끼웁니다. 대사 중에는 입 모양 시트를 씁니다.
- 실시간 리그가 없는 포즈는 예전처럼 정지 파츠(`heroine_face_parts.rpy`) 또는 표정별 정지 입상을 씁니다. `LIVE_RIG_ON = False`로 모두 끌 수 있습니다.
- 꼭짓점 셰이더에서 텍스처를 읽습니다(vertex texture fetch). 대부분의 PC 그래픽카드와 ANGLE은 지원하지만, 실제 Windows 기기에서 확인해야 합니다.

## 검증 (2026-12-18, Linux 컨테이너·소프트웨어 렌더러)

- 기준 프레임 5장을 같은 파라미터로 게임에서 그려 브라우저 리그와 비교했습니다. 평균 오차는 0.48~0.50/255로 자세에 상관없이 같았습니다(몸 텍스처를 절반으로 줄인 차이). 자세에 따른 움직임 자체는 1.5~6.3/255였습니다.
- 정지 상태로 고정하면 기존 정지 파츠 입상과 위치가 같습니다(어긋남 0px).
- `rig_face_checks`의 `rig_blink_and_live`가 깜빡임 횟수와 머리카락 움직임을 확인합니다.
- 같은 장면을 그래픽카드 없는 소프트웨어 렌더러로 8초씩 돌렸을 때 실시간 리그 22.1fps, 정지 파츠 21.7fps로 차이가 없었습니다. 리그 계산의 Python 시간은 한 프레임에 약 0.5ms였습니다. 실제 그래픽카드에서의 프레임 속도는 Windows에서 따로 확인해야 합니다.
