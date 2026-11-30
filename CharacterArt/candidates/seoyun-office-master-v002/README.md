# 서윤 업무복 마스터 그림체 v002 — 3포즈 × 8표정 (2026-11-29)

2026-11-29 사용자 지시로 게임에 연결했다(`Source/game/images/characters/seoyun/seoyun_office_pose0{1,2,3}_*.png`, 24장).
이전 연결본(제미나이 3 Pro 2K 16장, 커밋 8943164)을 대체한다. 이전 그림은 Git 이력과 `gemini-office-2k-v001/`에 남아 있다.

- `unified_2048/`: 2048×3072 투명 PNG 원본 24장 (`_unify_log.json`: 몸·얼굴 출처)
- `game_1024x1536/`: 게임 규격 24장 (`_metrics_manifest.json`: 머리끝·발끝, sha256, 출처 sha256)
- `_review_*.png`: 비교 그림. `_review_final_24.png`가 최종 얼굴표
- 도구: [`Source/tools/heroine_master_sprites/`](../../../Source/tools/heroine_master_sprites/README.md)

## 만든 방법 (로컬 ComfyUI, Anima Turbo 1.1)

1. **몸**
   - pose01: [마스터](../heroine-masters-v001/final_2048x3072/seoyun_office_pose01_neutral_v001.png) 그대로(손가락을 입술에).
   - pose02(팔짱)·pose03(펜을 턱에, 한 손 허리): 제미나이 2K 같은 포즈(`gemini-office-2k-v001/seoyun/`)를 초록 배경 제거 → 머리끝·발끝으로 마스터와 정렬(배율 1.209/1.208) → 팔·몸통 띠만 마스터 위에 붙이고 그 영역만 다시 그림(lineart 0.85, 마스터 IP-Adapter 0.5, denoise 0.40, seed 11). 사원증은 붙인 빈 카드 픽셀 유지.
   - 머리·얼굴·다리는 세 포즈 모두 마스터 픽셀.
2. **표정**: pose02 몸에서 눈·눈썹·입(blush는 뺨) 마스크 인페인트(denoise 0.85, IP-Adapter 0.4, LLLite inpainting 1.0), 표정마다 시드 3개 중 선택. 매력점 반경 7px은 원본 복원.
   - smile s404, laugh s404, serious s404, blush s404, pout s505, sad s505
   - surprise: 처음 안(s303)은 눈이 동그랗게 커져 다른 사람 같아 교체 → "살짝 놀람" 안 A(denoise 0.70) s404
3. **얼굴 통일**: pose02 얼굴을 pose01·pose03에 같은 위치로 복사(같은 표정은 세 포즈에서 같은 얼굴). pose01 손가락 끝·pose03 펜 끝은 각 포즈 원본 픽셀로 되돌림.
4. **게임 규격**: 마스터 알파 상자(임계 16)로 자르고 머리끝 y=44·발끝 y=1509, 가로 가운데. 세 포즈가 같은 변환이라 포즈가 바뀌어도 머리·다리 위치가 같다.

## 확인한 것

- 24장 1024×1536 RGBA, `check_image_assets.inspect` 모두 PASS_TECHNICAL, 머리끝·발끝 24장 모두 44/1509.
- 육안(확대 비교): 매력점 그림 오른쪽 하나, 귀걸이 없음, 마스크 경계 안 보임, 손가락·펜이 입 위로 자연스럽게 겹침.
- pose02 몸 바꾸기: 바뀐 픽셀은 y 416~1718(입~허벅지) 안뿐, 눈·매력점 영역은 마스터와 차이 최대 7/255.

## 남은 점

- 사원증: 2026-11-30 사용자 지시로 pose02·03 빈 카드 위에 pose01 마스터의 `HAN SEOYUN` 카드를 그대로 붙여 세 포즈를 맞췄다(다른 히로인처럼 이름 표기). 빈 카드 버전은 `_superseded/badge_blank/`.
- pose01 neutral의 입은 마스터 원본이 아니라 pose02 neutral 입(통일 때문). 마스터보다 입선이 약간 옅다.
- 실제 Ren'Py 실행 화면 확인은 하지 않았다.
- 탐색용 중간 결과(`seoyun-master-expr-v001/`, `seoyun-master-pose-v001/`, `gemini-office-1k-v001/seoyun/comfy_v002/`, 약 210MB)는 커밋하지 않고 로컬에만 둔다.
