# comfy-v004 진행 기록

입상 전체를 게임에 바로 넣을 수 있게 정리하는 작업이다. 중간에 멈추면 이 파일의 "다음 할 일"부터 이어간다.

## 기본 정보
- 대상: 이 브랜치 `claude/loving-pascal-6z59es`의 `Source/game/images/characters` **238장**이다.
  - 로컬 작업 폴더는 `Documents/Codex/office-v2-comfy`(git worktree).
  - 238장인 브랜치는 이것 하나다. 사용자 Gemini 수정 17커밋이 들어간 최신 세트라 기준으로 삼았다.
  - 다른 브랜치: main 244장, game-1080p 228장.
- 원본은 덮어쓰지 않는다. 결과는 이 폴더에 238장 전체 세트로 만든다.
- 저장 규칙: 캐릭터 하나가 끝날 때마다, 그리고 30분마다 결과를 이 폴더에 저장하고 이 브랜치에 커밋·푸시한다.

## 현재 상태
- 0단계(준비) 끝. 사용자 결정(2026-12-12):
  - Anima 사용 가능(카드에 생성 결과물은 상업 이용 가능이라고 적혀 있음).
  - LaMa는 확실하면 설치.
- LaMa 설치 끝(아래 기록).
- **1단계(전체 진단) 끝, 2026-12-12.** 결과는 `DIAG.md`(238행)다.
  - 심각도 집계: 높음 100 / 중간 73 / 낮음 46 / 정상 19.
  - 자동 검사 원자료: `diag_auto_before.json`.
  - 검사 지도: `diag_sheets/`.
  - 도구: `tools/diag_auto.py`, `review_sheets.py`, `issue_map.py`, `hole_crops.py`, `diag_table.py`.
- 사용자 보고 후 멈춤. 다음 할 일은 **2단계 지현**(사용자 승인 후 시작)이다.
  1. 포즈별 공통 몸 정리: 외곽 알파 A, 탈색·소매 자국 D.
  2. 표정 얼굴 선명도 복원(B), 공통 몸에 얼굴만 합성(C).
  3. 입·눈 부분 인페인트(D).
  4. 전후 비교 시트를 만들고 커밋·푸시한 뒤 보고.
- 끝난 파일: 없음(수정 전).

## 2단계 지현 — 완료(사용자 검수 대기, 2026-12-12)
- 끝난 파일: 지현 59장 전부(`characters/jihyun/`). 나머지 179장은 원본 그대로 복사본.
- 도구: `tools/fixlib.py`, `tools/fix_pose.py <who> <pose>`, `tools/fix_body.py`(포즈·표정별 부분 수정), `tools/compare_sheets.py <who>`.
  - 재현: `fix_pose.py jihyun <pose>`를 casual_pose01→…→winter_pose01 순서로(집2는 집1 결과의 입을 씀).
- 방식
  - 공통 몸 = 포즈 neutral → 부분 수정 → 외곽 알파 정리(4배 확대·닫힘·가우시안 σ2·0.2~0.8 램프·축소, 가장자리 3px 띠만).
  - 표정 얼굴: neutral 대비 0.9 미만이면 Real-ESRGAN anime 4배 → 원래 크기(INTER_AREA). 업무2·집2·겨울1은 포즈 전체를 같은 설정으로.
  - 합성: 표정이 실제로 다른 곳(눈·눈썹·입)은 덩어리 마스크, 홍조처럼 옅은 차이는 차이 크기에 비례한 부드러운 섞음. 얼굴 피부 범위 밖과 알파는 공통 몸과 같다.
- 부분 수정
  - 업무1: 턱에 댄 손가락 끝을 모든 표정에서 유지(사용자 지적), 왼쪽 점선 머리카락 한 가닥을 곡선으로 다시 그림.
  - 업무3: 왼쪽 어깨 쪽 살구색(탈색처럼 보이던) 가닥 → 같은 머리의 장밋빛 하이라이트 색(명암 유지).
  - 캐주얼2 smile: 감은 눈 위 흰 회색 속눈썹 잔상 제거(OpenCV Telea).
  - 집2 sad/serious: 웃는 입을 LaMa로 지우고 집1 sad/serious 입(선·입술 명암만, 0.9배)을 얹음 — 확인 필요.
- 손대지 않음(확인 필요): 겨울1 왼쪽 어깨 V자(코트 주름 디자인으로 보임), 겨울1 오른쪽 머리끝 진한 빨강(디자인으로 보임), pout 입 모양(작은 꼬불선), 머리 가닥 고리 사이로 배경이 보이는 틈(업무2·겨울1 등, 잔머리 표현으로 보여 메우지 않음).
- 자동 재검사(`diag_auto`): 얼굴 밖 차이 59장 모두 0(전: 최대 167px). 얼굴 선명도 비율 0.44~0.59 → 0.74~1.0(감은 눈 smile이 0.74~0.83으로 가장 낮음). 머리 외곽 알파 255 비율 0.09~0.19 → 거의 0. 구멍·핀홀 수는 그대로(위 틈).
- 머리끝·발끝: 최대 1px 변화 → `SPRITE_METRICS_proposed_jihyun.json`.
- 검수 시트: `review/jihyun/face_<pose>.jpg`(위 원본·아래 수정, 2.5배), `game_<pose>.jpg`(게임 크기 나란히).
- 사용자 승인(2026-12-12) 후 아래 재생성으로 다시 만듦.

## 2단계 지현 재생성(2026-12-12, 승인 후 결함 발견)
- 사용자 지적: 눈썹이 두 줄이거나 길게 이어진 표정이 있음. 점검 중 캐주얼2 sad 입이 neutral 웃는 입으로 남은 것도 발견.
- 원인: 합성 범위를 얼굴 아래쪽 피부 한 조각으로만 잡아 앞머리 사이 이마 조각(눈썹 자리)이 빠졌고, 2px 흐림·문턱 16이라 가는 입선을 놓침.
- 수정: 피부 조각 전체(합집합)+8px 확장, 흐림 1px·문턱 12, 그리고 합성 후 '표정 원본과 다른 픽셀(resid)'을 마스크에 더해 0이 될 때까지 다시 합성.
- 결과: 지현 59장 전부 resid 0. `review/jihyun/` 시트 다시 생성.

## 2단계 유진 — 완료(사용자 검수 대기, 2026-12-12)
- 끝난 파일: 유진 59장 전부(`characters/yujin/`). 재현: `fix_pose.py yujin <pose>`.
- 유진은 얼굴 선명도가 원래 정상이라 선명화 없음(같은 설정 기준 0.9 이상).
- 부분 수정
  - 집2 neutral: 안경테 모양·렌즈 위치가 다른 표정과 다르고 흐림 → 같은 포즈 smile 얼굴 + neutral 입(LaMa로 smile 입 지우고 neutral 입선만 얹음) — 확인 필요.
  - 캐주얼2 neutral: 눈 색이 옅은 회갈색 → 같은 방식(smile 얼굴 + neutral 입) — 확인 필요.
  - laugh 4장(업무1·2·3, 특별): 렌즈 안 빗금 홍조 → 부드러운 홍조(안경테·속눈썹 등 어두운 선과 그 주변은 그대로).
  - 특별: 재킷·스커트 바깥 가장자리 색이 회색 점선처럼 끊김 → 외곽 2px 띠 색을 띠를 따라 고르게.
  - 업무3 카디건 오른쪽 소매 외곽 점선, 머리끝 계단: 공통 외곽 정리로 이어짐.
- 자동 검사: resid 0, 얼굴 밖 차이 0(아래 diag 결과 참조).
- 다음 할 일: 사용자 검수 → 리아.

## 도구·모델 기록
- GPU: RTX 4060 8GB.
- ComfyUI 0.44.0: Comfy-Org/ComfyUI 공식, 커밋 70bcb4e, 127.0.0.1 전용.
- 배경 제거: ComfyUI 코어 RemoveBackground.
  - BiRefNet(MIT) `9ab37426…a154`.
  - ToonOut(MIT) `5ff451d2…6093`.
- 업스케일: Real-ESRGAN x4plus anime 6B(BSD-3) `f872d837…99da`.
- 인페인트: Anima base/turbo + anima-lllite-inpainting-v2.
  - Anima는 CircleStone Labs 비상업 라이선스다. 모델 카드에 생성 결과물은 상업 이용 가능이라고 적혀 있다. 사용자 승인을 받았다.
- **LaMa(구멍 메우기), 2026-12-12 설치**
  - 받은 것: `big-lama.pt`(205,669,692 B), sha256 `344c77bb…9ea9`.
    - 출처는 `github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt`다. spandrel·comfyui-inpaint-nodes 문서가 가리키는 배포본이다.
    - 원저자 코드 advimman/lama는 Apache-2.0이다. HF 미러 smartywu/big-lama도 apache-2.0 태그다.
  - 형식이 TorchScript(zip 안 code/ + data.pkl)라서 `torch.jit.load`/`torch.load`로 불러오지 않았다.
    - `tools/lama_extract.py`로 텐서만 꺼냈다. 허용 목록 밖 클래스는 빈 상자로만 만드는 제한 Unpickler라 파일 안 코드는 실행되지 않는다.
    - 꺼낸 텐서: 989개, 파라미터 51,057,179개.
  - 변환본: `comfy-pilot/models/inpaint/big-lama.safetensors`, sha256 `326ae188…05ec`.
  - 실행: ComfyUI에 이미 들어 있는 spandrel 0.4.2의 LaMa 구조로 불러온다(`tools/lama_run.py`). 새 커스텀 노드는 설치하지 않았다.
  - 시험: 리아 업무복의 사원증·다리에 구멍을 낸 뒤 메워 봤고 자연스럽게 채워졌다.
- 전체 해시: `model_sha256.txt`.
