# sprites-244-nb3-gemini-v003 — 얼굴 부분 수정 후보 (2차)

- 상태: **후보(미승인)**. 게임 폴더에는 반영하지 않았다.
- 작업일: 2026-12-09. 사용자가 Gemini API 결제를 직접 연결한 뒤 재생성을 지시했다.
- 외부 전송: Google Gemini API(`gemini-3-pro-image`, Nano Banana Pro)에 입력 사진 17장과 참고 얼굴 크롭 5장을 보냈다. 대본·코드·다른 파일은 보내지 않았다.
- 우선순위: v003 > v002(`../sprites-244-nb3-upscale-v002/`) > v001(`../sprites-244-nb3-fix-v001/`) > 업로드 zip 원본.

## 1차본을 버린 이유

1차본(커밋 2017300)은 Gemini가 다시 그린 얼굴 전체(타원)를 덮었다. 재검수에서 다음 문제가 나와 폐기했다.
- 얼굴 설계가 바뀜: 눈 모양·눈동자 색(유진 주황 → 탁한 갈색), 안경테 굵기·색, 코 표현, 입 모양.
- **서윤 생활복 pose01 teary에서 매력점(APPEARANCE_CURRENT 명세)이 사라짐.**
- 선이 원본보다 옅음(가장 어두운 5% 밝기 7~25 → 12~39). 전역 색 보정이 선까지 밝혔다.
- 리아 teary 눈동자 일부가 흰 덩어리로 바뀜, 지현 teary 흰 눈물 덩어리.

## 2차 방법 (원본 유지, 필요한 부분만)

| 파일 | 바꾼 부분 | 방법 |
|---|---|---|
| yujin office pose01·02·03, special pose01 laugh | 두 눈만 | Gemini의 감은 눈 영역만 덮음. 안경테(같은 포즈 neutral에서 찾은 테 픽셀)와 이를 드러낸 원래 입·코는 원본 유지 (`tools/v2_eyes.py`) |
| jihyun_home_pose02_smile | 오른쪽(윙크) 눈만 | 같은 방법 |
| jihyun_home_pose02_surprise | 입만 | 입 타원(중심 551,232 / 반지름 21×11.5)만 Gemini의 'o' 입 |
| yujin_casual_pose02_neutral | 오른쪽 눈동자 색만 | **Gemini 미사용.** 오른쪽 눈동자 픽셀의 색 분포를 왼쪽 눈동자에 맞춤 |
| 생활복 teary 8장 (지현·리아·서윤·유진 각 2) | 눈물만 | 같은 포즈 sad 원본 위에, 평평한 피부에서 Gemini와 달라진 선·물방울과 아래 눈꺼풀 바로 밑의 흰 눈물만 가져와 대비 1.8배로 얹음. 눈동자·입·코·점·안경은 원본 (`tools/v2_tears.py`) |

색 보정은 마스크 주변 고리에서 3%·60% 분위수 두 점을 맞추는 채널별 선형 변환이다.

## 검사

- 15장 모두 1024×1536 RGBA, 알파가 기준 파일과 완전히 같음.
- 바뀐 픽셀 수: 눈 4장 1,682~2,025px, 윙크 690px, 입 326px, 눈동자 색 325px, 눈물 303~737px. 모두 얼굴 상자 안.
- 6배 확대: 유진 laugh 4장·지현 윙크 눈에 눈동자·흰자 없음. 안경테·입·코 원본과 같음. 서윤 점 두 장 모두 남아 있음.
- 게임 크기(0.9배) 비교: 눈물이 sad와 구분되는 정도는 지현 2장·리아 2장·서윤 pose02·유진 pose02는 보임, 서윤 pose01·유진 pose01은 1차에서 약했으나 3차 재생성으로 보완(아래).
- 남은 차이: 유진 laugh 렌즈 안 볼터치에 Gemini의 빗금이 조금 들어감. 유진 special laugh 왼쪽 눈 위에 원본 눈꺼풀 선이 옅게 남음.
- 실제 Ren'Py 실행 확인은 하지 않았다.

## 반영하지 않은 것

- 16 `seoyun_special_pose01` 머리 띠, 17 `jihyun_office_pose03` 머리색: Gemini가 머리 윤곽을 다시 그려 원본 알파에 맞출 수 없었다. 17은 두 후보 모두 안경을 추가했다.

## 파일 해시

| 파일 | SHA-256 |
|---|---|
| jihyun/jihyun_casual_pose01_teary.png | `5d8bd6fdc7c7c49a67ecf078acf3704ad5e5bfd0f886f538434be6b534da066a` |
| jihyun/jihyun_casual_pose02_teary.png | `6d1e19edc5bbe8e45d2e8a31cfa6f911208ac6f89d9ee884aa480db6ee721c7e` |
| jihyun/jihyun_home_pose02_smile.png | `4995415523e05071f24843901b13e9c50434398cb294bd3747daa348edefcd8c` |
| jihyun/jihyun_home_pose02_surprise.png | `0dccd7bb45c1e0fc7b3983ba5567cc9d69cc5aec539579f3efd7c68e9d9ca28e` |
| ria/ria_casual_pose01_teary.png | `d1682c68122f51d964113501e0bd6fa87958998aaacb4a520b6b59f96b93f58e` |
| ria/ria_casual_pose02_teary.png | `e18b9ee5c667b090518c61d158bc4c5bbe550b4bc6445359a5b5a8795efbe808` |
| seoyun/seoyun_casual_pose01_teary.png | `34d51adde63df3df85fca283226f04d1a07370307c1488231ef2367beec79892` |
| seoyun/seoyun_casual_pose02_teary.png | `204fe16f4b7a6fc63e588f2d8ddb2569ce8056c5e1b06e9d4187d736e8bfa01d` |
| yujin/yujin_casual_pose01_teary.png | `a152ead37379301e13460d013c76b69ad2f38b3ecb11e884407c63a39d9a61b0` |
| yujin/yujin_casual_pose02_neutral.png | `db391918a361a763564ac669bb94b28d98081c250e8ee4c9a1d965928b4afa15` |
| yujin/yujin_casual_pose02_teary.png | `834d9946c72a3a5b2f9158c082ea2e6de6e8901f3da147504505e85a72fe86d1` |
| yujin/yujin_office_pose01_laugh.png | `275a50890c3730499a97ce1f25a566dd347f40f32bc4bd89681e352f3faaee8f` |
| yujin/yujin_office_pose02_laugh.png | `c05b0ad93c342a20e34dc519e6ed496131a87a64d59b03a2019b0cc6dc00e8ab` |
| yujin/yujin_office_pose03_laugh.png | `7a30381e433a291a3dd346a7aabdaca5f4b7e029958437de999a371765c6e01a` |
| yujin/yujin_special_pose01_laugh.png | `56afe5e9335879f87c0b7382487416051139b31accc3c3d4f238602bfd8bb512` |

## 3차: 약한 눈물 2장 재생성

- 대상: `seoyun_casual_pose01_teary`, `yujin_casual_pose01_teary`.
- 외부 전송: 두 포즈의 sad 입력 이미지 2장만 Gemini 이미지 모델에 다시 보냄(장당 후보 3개, c3~c5). 다른 파일 전송 없음.
- 프롬프트: 기존 `#4`보다 눈물 양을 키운 `#4b`(아래쪽 눈꺼풀에 맺힌 눈물 + 볼을 타고 내려가는 눈물 줄기 한 줄씩, 다른 곳은 변경 금지).
- 선택: 서윤 c3, 유진 c3. 기존 방식대로 눈물만 추출해 원래 sad 위에 얹음.
- 추가 보호: 입 영역과 눈 윗선 위(앞머리·눈썹·이마)는 원본 sad 픽셀로 되돌림. 서윤 매력점·코·입, 유진 안경테·코·입 변화 없음을 5배 확대로 확인.
- 변경 픽셀: 서윤 약 740, 유진 약 700. 투명도(alpha)는 원본과 동일.

## 4차: 눈물 표정 추가 검수 후 정리

전체 15장의 변경 픽셀을 겹쳐 본 검수에서, 눈물 외 부분이 바뀐 곳을 원본 sad 픽셀로 되돌림.
- `yujin_casual_pose02_teary`: 입 모양 변화, 안경 브리지의 주황·흰 얼룩, 렌즈 안 주황빛 눈물 픽셀 → 원본으로.
- `ria_casual_pose01_teary`, `ria_casual_pose02_teary`: 코·입 영역(코의 흰 광택 덩어리, 입선 변화) → 원본으로.
- `jihyun_casual_pose01_teary`: 코·입 영역, 눈 위 앞머리·눈썹의 흰 점 → 원본으로.
- 결과: 눈물 줄기·맺힘만 남음. 투명도는 원본과 동일. 해시 표 갱신.

## 5차: 눈썹 수정 (Gemini 사용 안 함, 픽셀 보정)

- `jihyun_home_pose02_smile`: 2차본의 감은 눈이 눈썹 바로 밑에 위로 휜 곡선으로 그려져 눈썹이 두 개처럼 보였음. 원래 그림의 윙크 선(정상 높이)으로 되돌리고, 바깥 끝의 회색·흰 덩어리와 검은 뭉침을 주변 피부색으로 채운 뒤 짧은 바깥 속눈썹 3가닥을 그림. 눈썹과 눈 사이 분홍 세로 얼룩도 제거.
- `seoyun_casual_pose01_sad`, `seoyun_casual_pose02_sad` (새 파일)와 같은 포즈의 `teary`: 보이는 쪽 눈썹 아래 분홍빛 흐린 붓자국(두 번째 눈썹처럼 보임)을 주변 피부색으로 채움. 눈썹 선·머리카락·눈은 그대로.
- Gemini 재시도는 결제 한도(HTTP 402)로 실패해 쓰지 않음. 이 단계에서 외부로 보낸 이미지: 눈썹 후보 생성용 sad 4장(지현·서윤 생활복 pose01·02), 결과는 눈동자까지 바뀌어 채택하지 않음.
- 모든 파일 투명도(alpha)는 원본과 동일.

## 게임 반영 (2026-12-09)

- `Source/game/images/characters/` 244장을 v003 > v002 > v001 > zip 원본 순서로 교체. `SPRITES.json`의 sha256·출처 갱신(누락돼 있던 16장 항목 추가), `SPRITE_METRICS.json` 20장 갱신.
- 확인: 244장 열기·크기(1024x1536 RGBA)·중복 해시 0(check_image_assets.py), 위치 정보와 실제 머리끝·발끝 차이 3px 이하(244장 전부).
- 공식 Ren'Py 8.5.3 SDK(해시 고정값 일치)로 lint 통과, `sprite_checks` 통과(실행 1건, 단언 10개). `ria_expression_checks`는 반영 전 코드에서도 같은 시간초과로 실패(기존 문제).

### 5차 추가 파일 해시

| 파일 | SHA-256 |
|---|---|
| seoyun/seoyun_casual_pose01_sad.png | `bc1914b1afb6c3648416e1269617f3b1c1f65cc75a7e89ad71cebafc9fe24a9a` |
| seoyun/seoyun_casual_pose02_sad.png | `d8d3be01d13c1c81d1f4f20a149e82f9a9d7595582646252079a9d0b00fb10a4` |

## 안 쓰이는 teary 6장 게임에서 제거 (2026-12-09)

- 대본의 울먹 장면 8곳을 엔진에서 확인한 결과, 실제로 보이는 teary는 `ria_casual_pose01_teary`, `seoyun_casual_pose01_teary` 두 장뿐이었다. 나머지 장면은 업무복이라 sad로 대체된다.
- 게임 폴더에서 제거: 지현 생활복 pose01·02, 유진 생활복 pose01·02, 리아 생활복 pose02, 서윤 생활복 pose02의 teary. `SPRITES.json`·`SPRITE_METRICS.json` 항목도 삭제(238장).
- 후보 폴더의 파일은 기록용으로 남겨 둔다.
- 확인: lint 통과, `sprite_checks`·`art_checks` 통과.

## 6차 (2026-12-09, 전체 재검수 후)

- `jihyun_home_pose02_surprise`: 'o' 입 위·오른쪽에 남아 있던 예전 미소 입꼬리 점과 옅은 윗입술 호를 피부색 채움(skinfill)으로 제거. 알파 변화 없음. 게임 폴더 파일과 같은 파일.
- 픽셀 보정을 시도했다가 쓰지 않은 것: `seoyun_special_pose01` 오른쪽 머리 연보라 띠·떠 있는 조각. 보정 시 가장자리가 점선처럼 거칠어져 원본 유지.
- Gemini 웹 처리 대기 목록(저장소 밖 `cache/review/gemini_web_kit`): 지현 잠옷 smile 윙크, 유진 laugh 4장 볼터치·감은 눈, 유진 생활복2 neutral 눈, 서윤 업무복3 sad/serious/surprise 입, (선택) 서윤 특별복 머리, 지현 업무복3 머리.

## 7차 (2026-12-10, 사용자가 Gemini 웹으로 만든 결과 반영)

- 입력: 사용자 업로드 `edited_character_sprites.zip` (SHA-256 `f8cd59d44b623fe5884ed9d3a610d08943ac0273324a3a5c21cc4e9ec4c61e65`, 13장, 832×1248). 외부 전송은 사용자가 직접 함.
- 방법: Real-ESRGAN 애니 모델로 선명화 → SIFT 정렬 → 고칠 부위 타원만 색 맞춰 합성. 알파·나머지 픽셀은 원본 그대로.
- 반영: `jihyun_home_pose02_smile`(윙크 눈), `seoyun_office_pose03_sad`·`serious`(X자 입 → 한 줄 입), `seoyun_office_pose03_surprise`(겹친 입 → 작은 벌린 입).
- 쓰지 않음:
  - 08 유진 생활복2 neutral: Gemini 눈은 모양·안경 콧등이 바뀌고 분홍빛이라 기존 유지.
  - 02~05 유진 laugh: 얼굴 전체가 흐려지고 볼터치 개선이 미미.
  - 06·07 머리: 머리 모양이 바뀌어 원래 몸에 맞출 수 없음.
- 추가(같은 날): `jihyun_home_pose02_smile`은 윙크가 어색하다는 피드백으로, 두 눈 모두 Gemini 웹 결과의 감은 웃는 눈으로 교체(눈 두 곳만 합성). 같은 잠옷 pose01 smile과 같은 표정 방식.
- 재수정(같은 날): 오른쪽 눈썹 아래에 예전 윙크 선과 흰 덩어리가 남아 눈썹이 두 줄로 보이던 문제 → 합성 범위를 눈썹 아래까지 넓혀 제거.

## 8차 (2026-12-10, 유진 생활복 셔츠)

- 입력: 사용자 업로드 `yujin_casual_shirt_fixed_v3.zip` (SHA-256 `0edf1e2d51927ba53bd72983118794b00ad07c28a850719749f7c36c0747485a`, 14장). 원본 zip 그림 위에 셔츠만 바뀐 상태였음(업스케일·이후 보정 전 버전 기반). v2 zip(`707e4be2…167b`)은 v3로 대체되어 쓰지 않음.
- 방법: v3 neutral을 v002와 같은 설정(Real-ESRGAN 애니, PRE 0.75)으로 업스케일 → v3와 원본 zip의 차이 영역(셔츠)만 마스크 → 현재 게임 그림의 손(피부) 영역은 제외 → 각 포즈의 표정 6장에 같은 셔츠를 합성. 알파·얼굴·카디건은 그대로.
- 대상: `yujin_casual_pose01_*`, `yujin_casual_pose02_*` 각 6장(게임에 있는 표정). teary(게임에서 제외됨)는 손대지 않음.

## 9차 (2026-12-10, 지현 smile 감은 눈 7장)

- 입력: 사용자 업로드 `jihyun_closed_eyes_1024x1536.zip` (SHA-256 `49a39c2f6e7146f0a7891e1d3eb8f90e00789a8eca0d3c05e882a3b724400e3f`, 7장, 1024×1536 파란 배경). 외부 전송은 사용자가 직접 함.
- 방법: SIFT 정렬(배율 1.000, 이동 1px 미만) → 두 눈 타원(왼쪽 27×13, 오른쪽 31×13)만 색 맞춰 합성. 합성 전에 눈 위 빨간 쌍꺼풀 선·흰 반사·회색 잔선은 인페인트로 지움(눈썹 두 줄 방지). 업스케일 버전은 속눈썹 위 흰 점이 생겨 쓰지 않음.
- 대상: `jihyun_casual_pose01_smile`, `casual_pose02_smile`(감은 눈 사이 눈동자 보임), `home_pose01_smile`, `office_pose01/02/03_smile`, `winter_pose01_smile`(흰 얼룩·흐림). 알파 변화 없음, 파일당 바뀐 픽셀 약 2,000~2,300개(눈 주변만).
- (아래 10차에서 반영) 같이 올라온 `jihyun_winter_pose01_fixed_1024x1536.zip` (SHA-256 `6a868bd2a7798983979f4ba9f42794f0db60ec15f93b7b8098b467db7c1fc95e`, blush/neutral/smile). 조끼가 없어지고 링 버클 벨트가 갈색 벨트로 바뀌는 등 의상 디자인 변경이고, 현재보다 흐리며, 오른쪽 아래 배경에 Gemini 별 워터마크가 있음. 사용자 확인 전까지 반영하지 않음.

## 10차 (2026-12-10, 지현 겨울옷 교체 — 사용자 결정)

- 입력: `jihyun_winter_pose01_fixed_1024x1536.zip` (SHA-256 `6a868bd2a7798983979f4ba9f42794f0db60ec15f93b7b8098b467db7c1fc95e`, blush/neutral/smile, 검은 배경). 사용자가 의상 변경(조끼 제거, 링 버클 → 갈색 벨트)을 승인.
- 방법: SIFT 정렬(배율 1.000) → Real-ESRGAN 애니(PRE 0.75) 선명화 → 3장 모두 neutral의 몸을 공통으로 쓰고 얼굴 타원만 각 표정 그림에서 합성(표정 전환 시 몸 흔들림 방지) → 기존 게임 파일의 알파 그대로 사용, 반투명 가장자리는 검은 배경을 걷어 내 색 복원. 배경의 Gemini 별 워터마크는 알파 밖이라 제거됨.
- 추가 보정: 오른쪽 소매의 보라빛 사각 자국(기존 그림부터 있던 문제)을 녹색 채널 보정으로 회색 코트 색에 맞춤. 머리카락은 보정에서 제외. 소매 윗부분의 각진 모서리 모양은 남음.
- 대상: `jihyun_winter_pose01_blush/neutral/smile`. 9차의 winter smile 감은 눈 보정은 이 교체로 대체됨(새 smile 얼굴은 업로드 그림의 감은 눈).

## 11차 (2026-12-10, 지현 겨울옷 재교체 — 검은 벨트)

- 입력: 사용자가 채팅에 직접 첨부한 Gemini 이미지 3장(webp, 1024×1536, 검은 배경; SHA-256 앞 16자리 blush `ad89e675d11e9699`, neutral `308c285db9069902`, smile `82e743ab11084d84`). 10차 그림에서 벨트를 검은색으로, 셔츠 깃·치마 일부를 다시 그린 버전. 윤곽은 10차와 같음.
- 방법: 10차와 동일(SIFT 정렬 → Real-ESRGAN PRE 0.75 → neutral 몸 공통 + 표정별 얼굴 → 기존 알파 유지 → 소매 보라빛 색 보정, 머리카락 제외).
- 대상: `jihyun_winter_pose01_blush/neutral/smile`. 10차 파일을 대체.

## 12차 (2026-12-10, 지현 겨울옷 벨트 색)

- 사용자 요청: 겨울옷 벨트 색을 원래 복장(업무복) 벨트 색에 맞춤.
- 방법: 벨트 위아래 검은 외곽선 사이를 열마다 찾아 가죽 부분 마스크를 만들고(버클 금속은 제외), `jihyun_office_pose03` 벨트 가죽의 평균 색·명암 폭에 맞춰 밝기 구조를 유지한 채 다시 칠함. 알파 변화 없음, 바뀐 범위는 벨트 주변만.
- 대상: `jihyun_winter_pose01_blush/neutral/smile`.
