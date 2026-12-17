# BGM 라이선스·생성 기록

작성 2026-12-07. **현재 기록된 생성 음원은 없다.** 이 문서는 기록 방법과 아직 확인하지 못한 항목을 정리한다.

## 1. 기록 파일
- `generation_log.csv` — 생성 후보 1개당 1줄. 받은 즉시 기록한다(채택 여부와 무관).
- `../bgm_manifest.csv` — 곡 단위 상태. `license_status`는 `unverified` → `cleared`(출시 가능) / `blocked`(사용 불가)만 쓴다.

| 열 | 내용 |
|---|---|
| candidate_file | `AudioAssets/originals/` 안의 파일명 |
| service / model | 예: Gemini 앱 / Gemini API, 모델 ID(예: `lyria-3.5`) — 화면·응답에 표시된 그대로 |
| generated_at | 생성 날짜·시각(KST) |
| prompt_ref / prompt_text_sha256 | 프롬프트 문서의 곡 번호+버전(예: `v1#7 base`, `v1#7 base+improve`)과 실제 붙여 넣은 전체 문장의 SHA-256 |
| plan_at_generation | 생성 당시 구독·요금제(예: Google AI Pro, API 유료 등급). 무료 등급이면 그대로 적는다 |
| account_owner_note | 생성 계정이 개인/사업자 중 무엇인지(계정 주소·토큰은 적지 않는다) |
| commercial_terms_ref | 생성 당시 확인한 약관 URL과 확인 날짜, 해당 조항 요약 |
| adult_use_checked | 성인 등급 게임 사용 조건을 확인했는지(Y/N)와 근거 |
| synthid_or_watermark | 워터마크(SynthID 등) 포함 여부 — 서비스 안내 기준 |
| original_sha256 | 원본 파일 해시(`sha256sum`) |
| processing | `audio_pipeline.py` 처리 기록(트림·반복 구간·크로스페이드·이득). candidates의 JSON 로그 경로 |
| approved_master / game_file | 승인 WAV 경로, 게임 OGG 경로 |
| qa_technical | `inspect` 결과 요약(LUFS, 트루피크, 클리핑) |
| qa_listen_scores | 사람이 들은 경우에만 12항목 점수. 듣지 않았으면 비움 |
| qa_decision / qa_by | 합격·수정·재생성 / 판정한 사람 |

## 2. 출시 전에 공식 자료로 확인해야 할 것 (모두 미확인)
이 작업 환경에서는 `ai.google.dev`, `policies.google.com`, `store.steampowered.com`에 접속하지 못했다(DNS 차단). 아래는 **확인할 항목과 찾아볼 곳**이며, 내용에 대한 주장이 아니다.

| # | 확인 항목 | 찾아볼 공식 자료 |
|---|---|---|
| L1 | 생성 음원을 유료 게임에 넣어 판매할 수 있는가(상업 이용), 권리 귀속 | Gemini API 추가 서비스 약관(ai.google.dev/gemini-api/terms), Google 서비스 약관, Gemini 앱을 썼다면 Gemini 앱 이용 약관 |
| L2 | 무료 등급과 유료 등급의 차이(입력·출력 데이터 사용, 상업 이용 제한 여부) | 같은 약관의 Unpaid/Paid Services 조항, 요금제 안내 |
| L3 | **성인 등급(19금) 게임에서의 사용** 제한 여부. 음악 자체는 비노골적이어도 사용 맥락이 문제 되는지 | 생성형 AI 금지 사용 정책(policies.google.com/terms/generative-ai/use-policy), 서비스별 추가 정책 |
| L4 | Lyria 모델의 사용 가능 지역·연령·미리보기(preview) 모델의 상업 이용 제한 | Gemini API 음악 생성 문서, 모델 카드, 미리보기 서비스 조항 |
| L5 | SynthID 워터마크 포함 여부와 표시 의무 | 음악 생성 문서 |
| L6 | 생성물이 기존 곡과 유사할 때의 책임(면책·보증 범위) | 약관의 보증·면책 조항 |
| L7 | Steam 생성형 AI 공개: 사전 생성 콘텐츠 설명 문구, 실시간 생성 여부, 안전장치 설명 | Steamworks 콘텐츠 설문(Content Survey) 안내, Steam 공지 |
| L8 | 크레딧·스토어 페이지 표기 문구 | L1·L7 결과에 따름 |

확인한 날짜·URL·조항을 이 표 아래에 추가하고, 해당 곡의 `license_status`를 바꾼다. 확인이 불명확하면 `unverified`로 둔다.

## 3. Steam 생성형 AI 공개용 정리 (작성 예정 초안)
- 사전 생성 콘텐츠: 배경음악 N곡을 Google Lyria(모델 ID, 생성 기간)로 생성하고, 개발자가 선곡·편집(트림, 반복 구간, 음량 보정)했다.
- 실시간 생성: 없음(게임은 미리 만든 OGG만 재생, 네트워크 통신 없음).
- 위 문장은 실제 생성·채택이 끝난 뒤 곡 수·모델·기간을 채워 확정한다.

## 4. 기존 임시곡
`Source/game/audio/bgm/*.ogg` 8곡과 `audio/sfx/*.ogg`는 `Source/tools/make_audio.py`가 numpy로 합성한 것이다(`Docs/sound-v001.md`). 외부 샘플을 쓰지 않았다는 것은 해당 스크립트의 설명과 코드 구조에 근거한다.
