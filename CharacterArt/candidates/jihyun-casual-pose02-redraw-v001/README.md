# 지현 생활복 pose02 전체 다시 그리기 v001 (2026-12-06, 게임 연결됨 2026-12-06)

## 사용자 지시
- "포즈 2를 전체 다시 그리는 건 어떰" → "다시 그려줘" → (얼굴이 다른 포즈와 다르다는 지적에 업무복 얼굴 시험 붙이기 확인) → "시드 7로 완성"

## 결과
- `final_1024/`: 7장(blush·neutral·sad·serious·smile·surprise·teary). 1024×1536 RGBA, 파일명은 게임과 같다. `_manifest.json`에 sha256과 머리끝·발끝(alpha>16)을 적었다.
- 머리끝·발끝: 새 판 10/1497, 지금 게임 10/1498. 틀은 그대로다.
- 비교 그림:
  - `compare_pose02.png`: 지금 게임 | 새 판 | 포즈1, 얼굴 비교, 표정 7장.
  - `cands_labeled.png`: 시드 4개 후보.
  - `face_compare.png`: 다른 포즈와 얼굴 비교.

## 만든 방법 (로컬 ComfyUI 127.0.0.1만)
1. **안내 그림**: `jihyun-casual-hair-v001/final_1024`의 v2 neutral(왼쪽 뒷머리를 원래 가닥으로 덧댄 판)을 2048로 키웠다. 파일은 `guide_2048/`.
2. **다시 그리기**: `regen_pose.py`, `configs/jihyun_v2.json`, denoise 0.65, 1344.
   - 옷 문구: open long beige trench coat / wine-red cable knit turtleneck / long dark burgundy skirt / brown ankle boots / brown leather shoulder bag.
   - 자세 문구: 정면, 고개 바로, 양쪽 머리 볼륨, 오른손 가방끈.
   - seed 7·11·23·31 중 **seed 7**을 사용자가 골랐다.
3. **기본 몸**: `degreen.py`를 돌리고, 실루엣 안 막힌 구멍 1567px을 다시 그린 그림 픽셀로 메웠다.
4. **얼굴**: 지금 게임과 같은 원본인 `heroine-office-v3-v001/face_src/jihyun`(업무복 표정)을 썼다.
   - `face_graft_fixed.py --shape --shift=-46,-77`. 이동값은 `find_face_shift.py`로 찾았고, 지금 판(-45,-75)과 거의 같다.
   - teary는 기존처럼 sad 얼굴이다. 지금 게임의 teary와 sad도 차이가 1px이다.
5. **마무리**: `ria_v2_outfits_finish.py`(몸 되돌림 + premultiplied 1024) → `ria_v2_outfits_touchup.py` → `hair_edge_clean.py` → `hair_rim_fix.py`.

## 확인한 것 / 못 한 것
- 확인한 것(눈으로):
  - 7장 얼굴을 밝은·어두운 배경에서 봤다.
  - 전신을 지금 판·포즈1과 비교했다.
  - 얼굴 이음새와 가방끈 손을 3배로 확대해 봤다.
  - 다른 포즈와 얼굴을 비교했다(같은 업무복 얼굴).
- 바뀐 점: 코트 주름·단추 위치·니트 무늬·부츠 모양이 조금 다르다. 머리는 양쪽이 고르게 내려온다.
- 못 한 것:
  - 7장 전수를 원래 크기로 확대 검수하지 않았다(neutral만 확대).
  - (2026-12-06 게임 연결 완료: 자산 검사 0 오류, 공식 SDK lint·화면 시험 통과, 화면 5장 육안 확인)
- 중간 재료(`regen_2048/`, `base_2048/`, `graft_2048/`, `graft_test/`, `fin_1024/`, `tu_1024/`, `edge_1024/`)는 로컬에 두고 커밋하지 않는다.
