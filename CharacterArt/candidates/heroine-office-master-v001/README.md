# 지현·리아·유진 업무복 마스터 그림체 — 3포즈 × 8표정 후보 (2026-11-30)

서윤 v002(`../seoyun-office-master-v002/`)와 같은 방식으로, 로컬 ComfyUI(Anima Turbo 1.1, 127.0.0.1)만 써서 만들었다. 외부 이미지 API는 쓰지 않았다.
**아직 게임에 연결하지 않은 후보**다.

- `{jihyun,ria,yujin}/unified_2048/`: 2048×3072 원본 24장씩 (`_unify_log.json`: 몸·얼굴 출처)
- `{jihyun,ria,yujin}/game_1024x1536/`: 게임 규격 24장씩 (`_metrics_manifest.json`: 머리끝·발끝, sha256)
- `_review_{h}_24.png`: 포즈(세로) × 표정(가로) 얼굴표
- 설정: [`Source/tools/heroine_master_sprites/configs/`](../../../Source/tools/heroine_master_sprites/configs/) (눈·입·뺨 마스크, 유진 안경테 보존 영역)
- `work/`: 정렬한 포즈 재료, 몸·표정 시안(로컬 작업 폴더)

## 만든 방법

1. **pose01** = [마스터](../heroine-masters-v001/final_2048x3072/) 그대로(리아).
   - 지현·유진은 2026-11-30 사용자 요청으로 새 자세: `pose_inpaint.py`로 마스터 몸 위에 팔을 새로 그리고(LLLite inpainting, denoise 1.0, 마스터 IP-Adapter 0.5) 새 윤곽은 ToonOut 누끼. 사원증·옷깃은 마스크에서 빼서 마스터 그대로.
   - 지현: 턱에 손가락(생각하는 자세), 다른 팔은 허리 앞에서 팔꿈치 받침 — s55. 손가락 끝은 얼굴 통일 때 원본 유지.
   - 유진: 두 손으로 머그컵 — s33.
2. **pose02·03 몸**: 게임에 있는 같은 포즈의 원본(`chatgpt-v001/*_office_pose0{2,3}_neutral_v00*.png`, 1024×1536)을 머리끝·발끝으로 마스터에 맞추고(배율 약 2.0), 팔·몸통을 마스터 위에 붙인 뒤 그 부분만 다시 그림(lineart 0.85, 마스터 IP-Adapter 0.5, denoise 0.40). 윤곽(알파)은 섞지 않고 마스크 경계로 나눔(반투명 잔상 방지). 사원증은 붙인 픽셀 유지.
   - 지현: 어깨 아래 전체를 붙이고 상체만 다시 그림(다리 폭 차이 때문). 시드 s121.
   - 리아: 치마 끝단 아래까지 붙이고 상체만 다시 그림(치마가 비치게 그려지는 문제 때문). 시드 s99. 블라우스 프롬프트에 "불투명" 추가.
   - 유진: 가디건·팔 전체 + pose02는 안경을 만지는 손. 시드 s33.
3. **표정**: 마스터(pose01)에서 눈·눈썹·입(blush는 뺨) 인페인트(denoise 0.85), 시드 3개 중 선택. 유진은 다시 그린 뒤 안경테 선만 원본으로 되돌림.
   - 지현 smile s404, laugh s404, surprise **살짝 놀람 A s404**, serious s303, blush s303, pout **PA s404**, sad **SB s404**
   - 리아 **neutral: 입 다문 미소 C s303(입만 다시 그림)**, smile s303, laugh s404, surprise s303, serious s505, blush s303, pout **PA s404**, sad **SB s505**
   - 유진 smile s303, laugh s404, surprise **살짝 놀람 A s404**, serious s404, blush s303, pout **PA s303**, sad **SB s404**
4. **얼굴 통일**: pose01 얼굴을 pose02·03에 복사(같은 표정은 세 포즈에서 같은 얼굴). 유진 pose02 손가락 끝은 원본 유지.
5. **지현 다리색**: pose02·03은 다리를 원본에서 가져와 스타킹이 밝고 붉었다. 치마 끝단 아래만 Lab 평균·표준편차를 마스터 다리에 맞춤(어두운 선·구두는 덜 바꿈) → `work/jihyun/*_s121_legs.png`.
6. **게임 규격**: 마스터 상자 기준 같은 변환(머리끝 44, 발끝 1509, 가운데). 지현 pose02·03은 다리를 원본에서 가져와 발끝이 1511.

이전 결과는 `_superseded/*/round1/`(1차), `round2/`(2차)에 둔다.

- sad·pout (2026-11-30 재작업): sad는 "눈썹 안쪽이 올라간 걱정스러운 눈 + 처진 입"(SB), pout는 "볼 부풀림 + 물결 입"(PA), denoise 0.90.

## 확인한 것

- 72장 1024×1536 RGBA, `check_image_assets.inspect` 모두 PASS_TECHNICAL.
- 몸 바꾸기 뒤 얼굴 영역: 지현 마스터와 차이 0, 리아 눈·입 영역 0(가장자리 머리카락만 다름), 유진 pose02는 손가락 부분만 다름.
- 반투명 잔상(알파 0~1 사이 픽셀)이 마스터 수준으로 돌아온 것을 수치로 확인. 육안: 남은 손 조각·비치는 치마·허벅지 단차를 고친 뒤 확인.

## 남은 점

- 게임 연결·SPRITE_METRICS/SPRITES.json 갱신·실제 Ren'Py 화면 확인은 안 했다.
- 현재 게임의 지현·리아·유진 입상은 676×1014이고 이 후보는 1024×1536이다(서윤과 같은 규격).
- 사원증 글자(BAEK JIHYUN 등)는 원본 그대로다.
