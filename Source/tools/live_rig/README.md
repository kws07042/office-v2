# 실시간 리그 자산 만들기

`codex/character-rigs` 브랜치(c1a5c0b7)의 `CharacterRigs/<인물>/` WebGL 리그를 게임 안에서 실시간으로 움직이기 위한 자산을 만드는 도구입니다.

- 게임 쪽 코드: `Source/game/live_rig.rpy`
- 결과물: `Source/game/images/characters/<인물>/live/<의상>_<포즈>/`
- 대상: 네 명의 생활복 pose01·02, 업무복 pose01·02·03 (20포즈). `Source/tools/rig_faces/`의 정지 파츠와 같은 범위입니다.

## 원리

네 리그는 층 구성, 꼭짓점 가중치, 머리카락 관절 수, 팔 관절(IK)이 서로 다릅니다. 그래서 리그 코드를 인물마다 옮겨 적는 대신, 리그를 직접 돌려 그 결과를 맞춥니다.

- 리그의 `transform()`이 계산하는 꼭짓점 이동량은 꼭짓점마다 다음 "특징"의 선형 결합으로 쓸 수 있습니다.
  - 고개 기울기의 cos−1과 sin, 끄덕임, 상체 이동, 호흡, 입 벌림
  - 유진은 목·손목도 포함합니다.
  - 머리카락 관절 값(리아 18, 지현 11, 유진·서윤 14개)
  - 팔 뼈의 회전·위치(유진 생활복 pose02·업무복 pose02, 서윤 업무복 pose03)
- `export.cjs`는 여러 자세와 머리카락 상태로 리그의 `render()`를 돌리고, 리그가 실제로 계산한 꼭짓점 위치를 표본으로 저장합니다.
- `pack.py`는 꼭짓점마다 계수를 최소제곱으로 맞춰 텍스처(basis)에 담습니다.
- 게임은 매 프레임 특징 값만 계산해서 넘기고, 셰이더가 `계수 × 특징`을 더해 꼭짓점을 옮깁니다.
- 얼굴·눈썹·안경처럼 리그가 매 프레임 다시 그리는 캔버스는 표정 9종, 깜빡임 2단계, 입 모양 2단계 시트로 미리 뽑아 두고 바꿔 끼웁니다.

이 방식이 정확하지 않은 곳은 앞머리 끝의 아주 작은 2차 항(`bang²`, 지현은 `|bang|`)뿐입니다. 맞출 때 쓰지 않은 표본으로 잰 오차는 `fit.json`에 남깁니다.

## 순서

모든 경로는 직접 지정합니다. 작업용 폴더는 저장소 밖에 둡니다.

```bash
git archive origin/codex/character-rigs CharacterRigs | tar x -C "$WORK"
node export.cjs "$WORK/CharacterRigs" ria all "$WORK/live/ria"
python3 -I pack.py "$WORK/live/ria/office_pose01" Source/game ria office_pose01
```

`pack.py`는 포즈마다 한 번씩 실행합니다. `samples.bin`은 포즈당 수십~200MB이므로 묶은 뒤 지워도 됩니다.

### `export.cjs`

Playwright Chromium에서 리그의 `textures.js`, `source.js`(있을 때), `face.js`, `rig.js`를 불러옵니다. `studio.js`는 불러오지 않고, 파일 밖으로 나가는 요청은 모두 차단합니다. 포즈마다 다음을 저장합니다.

- 층마다 쉬는 자세의 꼭짓점 위치와 텍스처 좌표(`mesh_<n>.bin`), 정적 텍스처(`tex_<n>.png`)
  - 텍스처는 몸처럼 큰 층이면 리그 1단위당 0.5px(지금 게임 입상과 같은 해상도), 나머지는 1px로 저장합니다.
- 표정·깜빡임·입 모양별 시트(`sheets/`)와 각 상태의 입 벌림 값
- 표본(`samples.bin`)
  - 게임과 같은 자동 연기로 머리카락을 시뮬레이션한 궤적
  - 무작위 자세 120개. 이때 팔 뼈 값은 `solveArm`을 바꿔 서로 독립인 무작위 값으로 넣습니다. 자연스러운 움직임에서는 뼈 값이 고개·호흡과 거의 비례해서, 서로 상쇄되는 큰 계수가 나오고 양자화에 약해지기 때문입니다.
  - 맞출 때 쓰지 않는 검증용 궤적
- 검증용 기준 프레임 4장(`reference/`)과 그 파라미터(`reference.json`)

표정 대응은 `Source/tools/rig_faces/render.cjs`와 같습니다. 기본 표정(neutral)은 리그의 calm(원화 얼굴)이지만, 파일 위의 `NEUTRAL`에 인물별 값을 두면 그 값을 씁니다. 지금은 리아만 2026-12-18에 고른 시안 E_eye106(눈 relaxed 1.06·아래 눈꺼풀 arc .12 / 눈썹 gentle / 입 smile 1.15 / 홍조 .25)을 씁니다. 기본 표정의 깜빡임·입 모양도 이 값에서 만듭니다.

주의: 이 환경(2026-12-18)의 헤드리스 Chromium에서는 리그가 매 프레임 다시 그리는 얼굴 시트가 WebGL 캔버스에 반영되지 않았습니다. 시트는 캔버스에서 직접 저장하므로 게임 자산은 영향을 받지 않지만, `reference/`의 얼굴은 처음 올린 시트(쉬는 자세의 기본 표정)로 찍힙니다. 기준 프레임은 몸·머리카락의 움직임 비교에만 씁니다.

### `pack.py`

- 아주 약한 릿지 정규화를 더한 최소제곱으로 계수를 맞춥니다.
- 층마다 최대 기여가 0.05px 미만인 특징은 버리고, 남은 계수를 특징별 배율로 나눠 12비트로 양자화합니다. 꼭짓점 하나의 특징 k개가 basis 텍스처의 가로 k칸(RGB 한 칸에 x 12비트 + y 12비트)을 차지하고, 텍스처 폭은 2048px 이하입니다.
- 같은 그림의 시트는 한 장만 둡니다.
- 검증용 표본으로 잰 오차(양자화 전·후)를 `fit.json`에 적습니다.

## 게임에서의 동작

- `live_rig.rpy`가 포즈마다 리그의 메쉬를 그대로 만들고(`Mesh2`, 꼭짓점 속성 `a_tex_coord`, `a_live_index`), 특징 수에 맞는 셰이더 `afterwork.live_rig<k>`로 그립니다.
- 머리카락 스프링(`Hair`), 팔 IK(`solveArm`, `solveArm03`), 자동 연기(`studio.js`의 `performancePose`, 세기 0.84)는 Python으로 옮겼습니다.
- 깜빡임은 2.4~5.6초 간격이고, 대사 중에는 입 모양 시트를 씁니다.
- 실시간 리그가 없는 의상(집옷·겨울옷·데이트복)은 예전처럼 표정별 정지 입상을 씁니다. `LIVE_RIG_ON = False`면 정지 파츠(`heroine_face_parts.rpy`)로 돌아갑니다.
- 꼭짓점 셰이더에서 텍스처를 읽습니다(vertex texture fetch). 대부분의 PC 그래픽카드와 ANGLE은 지원하지만, 실제 Windows 기기에서 확인해야 합니다.

## 검증

- `pack.py`의 `fit.json`: 맞출 때 쓰지 않은 표본에서의 오차(양자화 후 포함)
- 기준 프레임을 같은 파라미터로 게임에서 그려 브라우저 리그와 비교합니다(Ren'Py 테스트로 화면을 찍어 비교).
- `rig_face_checks`의 `rig_blink_and_live`(깜빡임·머리카락 움직임)와 `live_rig_all_poses`(20포즈 모두 불러와 그리기)
