# 네 히로인 업무복 v2 — 무광 그림체(Anima s7) · 3포즈 × 8표정 (2026-12-01)

2026-12-01 사용자 지시로 게임에 연결했다(96장). 이전 v1(마스터 그림체, 광택 있음)은 `heroine-office-master-v001/`, `seoyun-office-master-v002/`와 Git 이력에 남아 있다.

- 마스터: [`../heroine-masters-v002/final_2048x3072/`](../heroine-masters-v002/final_2048x3072/) (2048×3072 투명, 머리끝 96·발끝 2975)
- `{h}/unified_2048/`: 2048 원본 24장씩, `{h}/game_1024x1536/`: 게임 규격 24장씩(`_metrics_manifest.json`)
- 설정: `Source/tools/heroine_master_sprites/configs/{h}_v2.json`
- `work/`: 정렬 재료·몸·목선·표정 시안(로컬, 커밋 안 함)

## 만든 방법 (로컬 ComfyUI만, 외부 이미지 API 없음)

1. **무광 마스터**: v1 마스터를 Anima + lineart 0.65, denoise 0.72, "무광·2단계 셀 음영" 문구로 다시 그림(seed 7, `matte_masters_sample.py`).
   - 셔츠: 목선만 인페인트해 단추를 풀고 검은 레이스 속옷이 살짝 보이게(B안).
   - 서윤·지현 눈: 원래 마스터를 IP-Adapter 기준으로 눈만 다시 그림(s303).
   - 유진: 안경테를 얇은 회색 금속테로, 머리핀 하나로(두 번째 핀은 지우고 머리카락으로 덮음).
   - 사원증: 원래 마스터 양식의 이름 카드를 새로 그려 넣음(`name_cards` 방식).
   - `prep_master.py`: RealESRGAN anime x4 → 2048 → ToonOut 누끼 → 가장 큰 덩어리만(반짝이·바닥 그림자 제거) → 규격.
2. **포즈 몸**: v1의 포즈 몸(pose02·03, 지현 pose01 생각하는 자세, 유진 pose01 한 손 머그컵)을 새 마스터에 맞춰 팔·몸통을 붙이고 그 부분만 새 그림체로 다시 그림(lineart 0.85, 새 마스터 IP-Adapter 0.5, denoise 0.40, seed 11). 사원증은 붙인 이름 카드 유지.
3. **목선**: 붙인 몸은 셔츠가 잠겨 있어 목선만 다시 풀어 B안에 맞춤(사원증 문구를 빼야 가슴에 가짜 카드가 안 생김).
4. **표정**: 새 마스터에서 눈·입(blush는 뺨) 인페인트, 시드 3개 중 선택. surprise는 "살짝 놀람"(denoise 0.70), sad는 "울기 직전", pout는 "볼 부풀림".
   - 서윤 smile 303, laugh 404, surprise 303, serious 303, blush 404, pout 303, sad 303
   - 지현 smile 303, laugh 404, surprise 303, serious 303, blush 404, pout 303, sad 303
   - 리아 smile 303, laugh 404, surprise 303, serious 404, blush 303, pout 303, sad 404
   - 유진 smile 303, laugh 404, surprise 303, serious 404, blush 303, pout 303, sad 404
5. **얼굴 통일**: 마스터 표정 얼굴을 세 포즈에 복사. 서윤 pose03 펜 끝·지현 pose01 손가락 끝은 몸 원본 유지, 유진 안경테 선 보존.
6. **게임 규격**: 마스터 상자 기준 같은 변환, 96장 모두 머리끝 44·발끝 1509.

## 확인한 것 / 못 한 것

- 96장 1024×1536 RGBA, `check_image_assets.inspect` 모두 PASS_TECHNICAL, sha256·측정값이 SPRITES/SPRITE_METRICS와 일치.
- 육안: 얼굴표·전신 비교 그림으로 확인(바탕화면 `1234/v2_final/`).
- 실제 Ren'Py 화면 확인은 하지 않았다(공식 SDK 8.5.3 없음).
- 셔츠를 푼 업무복이 회사 장면 전체에 쓰인다. 장면 분위기와 맞는지는 대본과 함께 확인 필요.

- 2026-12-01 수정: 서윤 pose02·03은 팔을 붙일 때 턱 주변이 v1 재료에서 와서 턱이 길어 보였다. 턱 영역(펜 제외)을 마스터 픽셀로 되돌리고 16장을 다시 만들었다. 이전 것은 `_superseded/seoyun_longchin/`.
- 2026-12-01 재수정: pose03은 펜 보호 영역이 넓어 펜 주변에 흰 테두리와 옛 턱선 조각이 남았다. 펜 모양 그대로의 다각형만 보호하고 8장을 다시 만들었다. 이전 것은 `_superseded/seoyun_pose03_pen_halo/`.
- 2026-12-01: 서윤 laugh를 눈 감은 웃음에서 눈 뜨고 입 벌린 밝은 웃음(L_open s404)으로 교체, 세 포즈 3장. 이전 것은 `_superseded/seoyun_laugh_closed/`.
- 2026-12-01: 지현 얼굴을 순하게(F1 s404) 바꿔 마스터·24장 재제작. 이전 것은 `_superseded/jihyun_sharp/`, 마스터는 `heroine-masters-v002/_superseded/`.
- 2026-12-01: 지현 표정 시드를 모두 303으로 통일(laugh·pout·sad 교체).

## v3 후보 (2026-12-02) — 포즈 그림체 통일·손·셔츠·서윤 머리색

사용자 지적: 포즈 1·2·3 그림체가 다르고(포즈 몸이 v1 광택 그림체를 약하게만 다시 그림) 어색한 곳이 많음, 지현 표정이 다른 사람 같음, 서윤 안쪽 분홍 머리·손목 검은 줄 제거, 셔츠 불투명, 손가락 정상.
게임에는 아직 넣지 않았다(승인 후 연결). 결과: `{h}/unified_2048_v3/`, `{h}/game_1024x1536_v3/`(각 24장).

- **포즈 몸 다시 그리기**(`restyle_body.py`): 마스터 만든 방법과 같은 무광 Anima 전체 다시 그리기, denoise 0.62, lineart 0.9, 불투명 셔츠 문구, 머리(턱 아래까지)·목선은 원래 픽셀, 사원증은 보호. 알파는 머리 경계에서 섞지 않음(잔상 방지).
  - 고른 몸: 서윤 pose02 s8·pose03 s7, 지현 pose01 s7·pose02 s7·pose03 s7, 리아 pose02 s7·pose03 s8, 유진 pose01 s7(머그컵·사원증 보호)·pose02 s7·pose03 s7. 서윤·리아 pose01은 마스터.
- **손**(`hand_fix.py`): 손 타원만 lineart 0.55 + 인페인트 denoise 0.6. 서윤 pose02 s6, 지현 pose01 s5, 리아 pose02 s5, 유진 pose03 s6.
- **지현 표정**: 입을 먼저(denoise 0.92~1.0) 바꾸고 눈은 낮게(0.72~0.88) 다시 그려 마스터 눈 모양 유지. laugh는 눈 뜬 밝은 웃음.
- **서윤**: 안쪽 분홍 머리를 어두운 머리색으로 픽셀 변환(`recolor_hair.py`, 눈·입·볼·귀·목 앞 손 제외), 프롬프트에서 분홍 머리 문구 삭제. pose01 손목 검은 줄은 픽셀로 지우고 윤곽선 다시 그림.
- **지현 pose02**: 폴더에 붙은 빈 사원증에 BAEK JIHYUN 글자 넣음.
- 발끝이 1507~1510으로 1~2px 차이(다시 그린 윤곽 때문). 게임 연결 때 측정값을 새로 기록해야 한다.

확인한 것: 네 히로인 포즈 비교·표정표·손 확대를 눈으로 확인. 못 한 것: 실제 Ren'Py 화면, 96장 전수 확대 검사.
남은 점: 유진·리아 셔츠는 여전히 약간 비침, 리아 pose02 스타킹 얼룩, 리아 pose03 손목 밴드, 지현 표정은 차이가 약한 편.
