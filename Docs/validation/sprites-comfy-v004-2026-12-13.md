# 입상 238장 comfy-v004 게임 적용 기록 (2026-12-13)

## 무엇을 바꿨나
- `Source/game/images/characters`의 입상 238장을 모두 `CharacterArt/candidates/comfy-v004/characters`의 정리본으로 교체했다.
  - 크기는 1024x1536 RGBA로 같다. 그림체·얼굴·의상은 바꾸지 않았다.
  - 정리한 것은 외곽 계단, 구멍, 티, 배경 번짐, 합성 자국, 흐림이다.
  - 머리 가닥·손가락·다리 외곽도 다듬었다.
- `SPRITES.json`: 238항목의 `from`·`sha256`·`source_sha256`·`note`를 갱신했다. 맨 위 `source`·`approved_by_user`에 이번 적용을 덧붙였다.
- `SPRITE_METRICS.json`: 54항목(8포즈의 모든 표정)의 머리끝 또는 발끝을 1px 고쳤다.
  - 고친 포즈: 지현 캐주얼1·집1, 리아 캐주얼2·업무3, 서윤 집1, 유진 캐주얼2·업무3·특별1.
  - 계산식: 현재 값 + (새 그림 측정값 − 이전 그림 측정값). 측정 기준은 알파 16 초과 픽셀이다.
- 작업 과정·검수 기록: `CharacterArt/candidates/comfy-v004/PROGRESS.md`. 원래 진단표는 `DIAG.md`다.
- 사용자 승인: 2026-12-13 7차 전수 검수 뒤 "게임에 적용" 지시.

## 사용한 모델
최종 238장에 쓴 모델은 아래 두 개다. 둘 다 로컬 GPU에서만 실행했고 모델 파일은 저장소에 넣지 않았다.

| 모델 | 용도 | 출처 | SHA-256 | 라이선스 |
|---|---|---|---|---|
| Real-ESRGAN `RealESRGAN_x4plus_anime_6B.pth` | 4배 확대 후 면적 평균으로 되돌리는 선명화. 재묘사는 하지 않는다. | https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth | `f872d837d3c90ed2e05227bed711af5671a6fd1c9f7d7e91c911a61f155e99da` | BSD-3-Clause |
| big-lama (`big-lama.pt`를 텐서만 꺼내 `big-lama.safetensors`로 변환) | 잘못 그려진 입·얼룩 자리를 국소로 메움 | https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt (원저자 advimman/lama) | 원본 `344c77bbcb158f17dd143070d1e789f38a66c04202311ae3a258ef66667a9ea9`, 변환본 `326ae1889b92d07c8819c35eaf561f8b290d057536eeb12524b72997f31005ec` | Apache-2.0 |

- 불러오기 코드는 spandrel 0.4.2(MIT, ComfyUI에 들어 있던 것)를 썼다.
- Real-ESRGAN `.pth`는 `torch.load(weights_only=True)`로 텐서만 읽었다.
- big-lama 원본(TorchScript)은 `torch.jit.load`로 불러오지 않았다. 허용 목록 Unpickler로 텐서만 꺼냈다(`tools/lama_extract.py`).
- Anima(CircleStone Labs 비상업 모델 라이선스, 생성물 상업 이용 가능 표기), BiRefNet, ToonOut은 채택하지 않은 시험에만 썼다. 최종 238장에는 쓰지 않았다.

## 확인한 것
- `check_image_assets.py`
  - 실행: `python -I -X utf8 Source/tools/check_image_assets.py`.
    - Windows 기본 인코딩(cp949)에서는 UTF-8 JSON을 읽다 실패해서 UTF-8 모드를 켰다. 도구는 고치지 않았다.
  - 결과: 238장 모두 `PASS_TECHNICAL`(1024x1536 RGBA), 오류 0, 중복 해시 0.
  - 미제작 이벤트 CG 80건과 메시지 이미지 1건 누락은 이번 변경 전부터 있던 상태다.
- 공식 Ren'Py 8.5.3 SDK
  - SDK 확인
    - zip SHA-256 `ff57648f9c04f27e381c48af6d8e3ee3cdec296bed4d3831f47f09b0a71b505e`가 `Docs/security/2026-11-02-verification-summary.json`의 기록과 일치한다.
    - 압축을 푼 SDK의 3,222개 파일 CRC가 zip과 모두 일치하고, 빠지거나 추가된 파일은 없다.
  - 실행 방법: `.rpyc`가 섞이지 않도록 HEAD의 Source를 `git archive`로 임시 폴더에 풀고 새 입상·JSON을 덮어써서 실행했다. 저장소에는 컴파일 파일이 생기지 않았다.
  - lint: 오류·경고 없음(대사 5,493블록, 메뉴 223, 화면 66).
  - `test sprite_checks`: 통과(시험 1건, 단언 10개).
    - 캡처 6장을 눈으로 확인했다. 지현 캐주얼·업무, 유진 집옷, 서윤 겨울, 리아 업무 입상이 제자리에 정상으로 나왔다.
    - 첫 캡처(리아 업무)는 장면 전환 페이드 도중에 찍혀 입상이 보이지 않는다. 입상 표시 단언은 통과했다.
- 이미지 검수(적용 전, comfy-v004 폴더)
  - 전신 36포즈는 1배로, 얼굴 238장은 2배로 전수 확인했다.
  - 자동 검사 결과: 끊김 후보 30(원본 그림 또는 확인 완료), 작은 구멍 2(디자인), 조각 0.

## 확인하지 않은 것
- 새 Windows 실행판 빌드와 그 실행판에서의 실행. `Windows/` 실행판은 이전 입상을 담고 있다.
- 전체 회차 플레이, 저장·불러오기, 모든 장면에서의 표정 전환.
- `.agents/skills/renpy-regression/SKILL.md`는 이 저장소에 없어 읽지 못했다. AGENTS.md의 배포 검증 원칙대로 진행했다.

## 바뀐 파일 (Source/game/images/characters)
- `SPRITES.json`, `SPRITE_METRICS.json`
- `jihyun/jihyun_casual_pose01_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `jihyun/jihyun_casual_pose02_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `jihyun/jihyun_home_pose01_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `jihyun/jihyun_home_pose02_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `jihyun/jihyun_office_pose01_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `jihyun/jihyun_office_pose02_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `jihyun/jihyun_office_pose03_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `jihyun/jihyun_special_pose01_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `jihyun/jihyun_winter_pose01_*.png` (3장): blush, neutral, smile
- `ria/ria_casual_pose01_*.png` (7장): blush, neutral, sad, serious, smile, surprise, teary
- `ria/ria_casual_pose02_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `ria/ria_home_pose01_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `ria/ria_home_pose02_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `ria/ria_office_pose01_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `ria/ria_office_pose02_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `ria/ria_office_pose03_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `ria/ria_special_pose01_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `ria/ria_winter_pose01_*.png` (3장): blush, neutral, smile
- `seoyun/seoyun_casual_pose01_*.png` (7장): blush, neutral, sad, serious, smile, surprise, teary
- `seoyun/seoyun_casual_pose02_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `seoyun/seoyun_home_pose01_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `seoyun/seoyun_home_pose02_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `seoyun/seoyun_office_pose01_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `seoyun/seoyun_office_pose02_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `seoyun/seoyun_office_pose03_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `seoyun/seoyun_special_pose01_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `seoyun/seoyun_winter_pose01_*.png` (3장): blush, neutral, smile
- `yujin/yujin_casual_pose01_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `yujin/yujin_casual_pose02_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `yujin/yujin_home_pose01_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `yujin/yujin_home_pose02_*.png` (6장): blush, neutral, sad, serious, smile, surprise
- `yujin/yujin_office_pose01_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `yujin/yujin_office_pose02_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `yujin/yujin_office_pose03_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `yujin/yujin_special_pose01_*.png` (8장): blush, laugh, neutral, pout, sad, serious, smile, surprise
- `yujin/yujin_winter_pose01_*.png` (3장): blush, neutral, smile
