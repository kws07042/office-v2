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

## 2단계 진행(지현, 2026-12-12 시작) — 중간 저장
- `characters/`에 원본 238장을 기준 세트로 복사했다. 아직 손대지 않은 파일은 원본과 같다.
- 도구: `tools/fixlib.py`(선명화·외곽 정리·얼굴 마스크·합성), `tools/fix_pose.py <who> <pose>`(포즈 단위 실행), `tools/fix_body.py`(포즈·표정별 부분 수정).
- 방식
  - 공통 몸 = 그 포즈의 neutral → 부분 수정 → 외곽 알파 정리(4배 확대·닫힘·평활·축소, 가장자리 띠에서만).
  - 표정: 얼굴이 흐리면(neutral 대비 0.9 미만) Real-ESRGAN anime 4배 → 원래 크기로 축소. 업무2는 포즈 전체를 같은 설정으로 선명화.
  - 표정이 neutral과 실제로 다른 곳(눈·눈썹·입·홍조)만 얼굴 피부 범위 안에서 덩어리로 골라 공통 몸 위에 합성. 얼굴 밖 픽셀·알파는 모든 표정이 같다.
  - 업무1: 턱에 댄 손가락 끝을 표정 원본들이 지우고 있어서, 공통 몸의 손가락을 모든 표정 위에 보호(사용자 지적 반영). 왼쪽 점선 머리카락 한 가닥을 곡선으로 다시 그림.
- 1차 생성: 지현 9개 포즈 59장 전부(검수 전, 확정 아님).
- 다음 할 일(지현)
  1. 남은 부분 수정: 업무3 탈색 머리, 겨울1 소매 홈·빨간 줄, 캐주얼2 감은 눈 번짐, 집2 sad/serious 웃는 입(확인 필요), 업무1 blush 볼 경계, pout 입.
  2. 자동 재검사(diag_auto)·확대 검수·0.91배 나란히 보기·전후 시트.
  3. SPRITE_METRICS 변화 확인, PROGRESS 갱신, 커밋·푸시, 보고 후 멈춤.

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
