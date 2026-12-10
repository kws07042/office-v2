# comfy-v004 진행 기록

입상 전체를 게임에 바로 넣을 수 있게 정리하는 작업이다. 중간에 멈추면 이 파일의 "다음 할 일"부터 이어간다.
- 대상: `Source/game/images/characters`. 브랜치는 `claude/game-1080p`, 작업 폴더는 office-v2-1080p.
- 원본은 덮어쓰지 않는다. 결과는 이 폴더에 전체 세트로 만든다.
- 저장 규칙: 캐릭터 하나가 끝날 때마다, 그리고 30분마다 이 폴더에 결과를 저장하고 같은 브랜치에 커밋·푸시한다.

## 현재 상태
- 단계: **0단계(준비) 완료. 사용자 승인 대기 중이며, 승인 전에는 1단계를 시작하지 않는다.**
- 끝난 파일: 없음.
- 다음 할 일: 승인받은 도구로 1단계 전체 진단을 한다. 228장 자동 검사를 먼저 하고, 그다음 얼굴 4배·전신 2배를 밝은/어두운 배경에서 육안으로 본다.

## 0단계 결과 (2026-12-10)

### 대상 입상
- 실제 개수는 **228장**이다(요청서의 238장과 다름).
  - 지현 60장, 유진 60장, 리아 54장, 서윤 54장. 모두 9포즈씩이다.
  - 공통: office 3포즈×8표정, special 1포즈×8, winter 1포즈×3, casual/home 2포즈씩.
  - casual/home 표정 수는 지현·유진이 6~7, 리아·서윤 pose01은 3이다.
  - 포즈 수는 4명 합계 36이다.
  - 전부 1024×1536 RGBA다.
- office-v2(`claude/chatgpt-office-pose01`)에도 228장이 있다. 유진 v002 연결(79e2211)이 들어간 쪽은 office-v2-1080p이므로 이쪽을 기준으로 한다.

### GPU
- NVIDIA GeForce RTX 4060, VRAM 8 GB(8188 MiB), 드라이버 621.01.

### ComfyUI(이미 설치됨, 새로 설치하지 않음)
- 위치: `Documents/Codex/VNCCS33/ComfyUI`.
  - origin: `https://github.com/Comfy-Org/ComfyUI.git`. comfyanonymous/ComfyUI가 옮겨 간 공식 저장소다.
  - 버전 0.44.0, 커밋 `70bcb4e9fc70f19b7cdb340966351ed6479f2188`(2026-11-04). 추적 파일 수정은 없다.
- 실행: `--listen 127.0.0.1 --port 8188`로 로컬에서만 연다. 확인할 때 8188 포트는 닫혀 있었다(꺼져 있음).
- 추가 경로: `2026-11-06/.../work/comfy-pilot`(`--base-directory`, `pilot-models.yaml`).

### 커스텀 노드(설치되어 있음)
| 노드 | 출처 | 커밋 | 라이선스 | 이번 작업에서 |
|---|---|---|---|---|
| ComfyUI 기본 RemoveBackground / LoadBackgroundRemovalModel | ComfyUI 코어 | 위와 같음 | GPL-3.0 | 배경 제거(BiRefNet)에 사용. 별도 노드는 필요 없다 |
| ComfyUI 기본 UpscaleModelLoader / ImageUpscaleWithModel | ComfyUI 코어 | 위와 같음 | GPL-3.0 | 업스케일에 사용 |
| ComfyUI-Impact-Pack | github.com/ltdrdata/ComfyUI-Impact-Pack | eace4a9 (2026-11-03) | GPL-3.0 | 사용 계획 없음 |
| ComfyUI-Impact-Subpack | github.com/ltdrdata/ComfyUI-Impact-Subpack | 50c7b71 (2025-07-22) | AGPL-3.0 | 사용 계획 없음 |
| ComfyUI_VNCCS / VNCCS_Utils | github.com/AHEKOT/... | b673c69 / 334eee5 | MIT | 사용 계획 없음 |
| comfyui_controlnet_aux | github.com/Fannovel16/comfyui_controlnet_aux | c2655d2 (2026-11-17) | Apache-2.0 | lineart 전처리에 사용 가능 |
| ComfyUI-Anima_IP-Adapter, ComfyUI_IPAdapter_plus | git 기록 없음(복사본) | — | Apache-2.0 / GPL-3.0 | 출처 커밋 미확인 |
| ComfyUI-HeroineSprite 외 2개 | 이 프로젝트에서 만든 로컬 노드 | — | — | 기존 제작용 |

### 모델(이미 있음) — sha256, 라이선스(공식 페이지 확인)
| 모델 | 용도 | sha256 | 라이선스 / 상업 이용 |
|---|---|---|---|
| birefnet.safetensors (424MB) | 배경 제거 | 9ab37426…a154 | ZhengPeng7/BiRefNet: MIT, 가능 |
| toonout_anime.safetensors (844MB) | 애니 배경 제거(BiRefNet 미세조정) | 5ff451d2…6093 | joelseytre/toonout: MIT, 가능(학습 데이터는 CC-BY 4.0) |
| RealESRGAN_x4plus_anime_6B.pth (17MB) | 애니 업스케일 | f872d837…99da | xinntao/Real-ESRGAN: BSD-3, 가능(고지 유지). 가중치에 따로 적힌 조건은 없다. pickle 형식(.pth)이다 |
| anima-base-v1.0 / anima-turbo-v1.1 (각 4GB) | 지금까지 입상을 그린 체크포인트 | bd43b7cf…006e / fba11953…f7eb | **circlestone-labs/Anima: CircleStone Labs 비상업 라이선스.** 모델 자체는 비상업 전용이고, 카드에는 생성 결과물은 상업 이용 가능이라고 적혀 있다. 기반 모델은 NVIDIA Cosmos-Predict2(NVIDIA Open Model License) |
| anima-lllite-inpainting-v2 / lineart-1 | Anima용 인페인트·선 제어 | 5242e677…ef5 / 1abfde93…79e9 | Anima 파생(sd-scripts로 학습). 라이선스 표기 없음 → 확인 필요 |
| qwen_3_06b_base, qwen_image_vae | Anima 텍스트 인코더·VAE | cd2a5120…eba / a70580f0…1e9 | 미확인 |
| Illustrious-XL-v1.0.safetensors (6.6GB) | SDXL 애니 체크포인트 | 735cf3fe…b4bd | HF 태그는 sdxl-license이고 본문 조건은 페이지에 없다 → **미확인**. v0(early release)는 Fair AI Public License |
| animagine-xl-3.1.safetensors (6.6GB) | SDXL 애니 체크포인트 | e3c47aed…b6b0 | 공식 카드: CreativeML Open RAIL++-M, 상업 이용 가능(사용 제한 조항 있음). 파일 메타데이터에는 FAIPL로 적혀 있지만 3.1에서는 카드가 이를 대체한다고 밝힘 |

전체 해시는 이 폴더의 `model_sha256.txt`에 있다.

### 없는 것: LaMa(구멍 메우기)
- 후보 노드: Acly/comfyui-inpaint-nodes(GPL-3.0). 설치하려면 사용자 승인이 필요하다.
- 가중치 big-lama:
  - 공식 코드 advimman/lama: Apache-2.0.
  - HF smartywu/big-lama: apache-2.0 태그. 원저자 배포처(Yandex)는 끊겼고 이 미러가 README에 적힌 링크다.
  - Acly 노드 README는 제3자 릴리스(Sanster/models)의 big-lama.pt를 가리킨다.
  - 둘 다 .pt/.zip 안이 pickle 형식이라 로드할 때 코드 실행 위험이 있다.
- 대안(설치 없음): OpenCV TELEA/NS 인페인트(이미 사용 중, BSD), 그리고 Anima lllite 인페인트.
