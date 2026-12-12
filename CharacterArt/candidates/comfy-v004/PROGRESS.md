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
- 다음 할 일: **1단계 전체 진단.**
  1. 238장 자동 검사(`tools/diag_auto.py`).
  2. 얼굴 4배·전신 2배를 밝은/어두운 배경에서 육안 검수.
  3. 238행 표(`DIAG.md`)를 만들고 멈춰서 보고.
- 끝난 파일: 없음(수정 전).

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
