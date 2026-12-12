# comfy-v004 1단계 전체 진단표 (238장)

- 대상: 브랜치 `claude/loving-pascal-6z59es`의 `Source/game/images/characters`, 238장.
- 자동 검사: `tools/diag_auto.py` → `diag_auto_before.json`.
- 육안 검수: 포즈 36개 전부에서 neutral 머리·어깨 외곽 2배와 전신 지도(어두운 배경), 표정 얼굴 약 3~4배(밝은 배경)를 봤다. 얼굴은 서윤 casual_pose02만 아직 못 봤다.
- 확인 필요 표시는 2단계에서 4~6배로 다시 보고 결정한다.

## 고치는 방법 기호

- **A**: 외곽 알파 정리(계단·점선 외곽을 2배에서 다시 매끄럽게, 번진 색 제거)
- **B**: 얼굴 선명도 복원(같은 설정 업스케일 후 축소, neutral 선명도에 맞춤)
- **C**: 공통 몸 합성(얼굴 상자 밖을 포즈 공통 몸으로 통일)
- **D**: 마스크 안 부분 인페인트(Anima lllite) 또는 다른 표정에서 해당 부분 이식
- **E**: LaMa로 작은 자국 메우기

## 자동 검사 요약

- 크기·모드: 238장 모두 1024x1536 RGBA.
- 떨어진 조각(5px 이상): 0장.
- 작은 투명 구멍: 1장당 0~24개.
  - 확대해 보니 대부분 머리카락 가닥 사이 틈이라 정상이다.
  - 몸 안의 진짜 구멍은 못 찾았다.
  - 다만 구멍 테두리의 계단·점선은 외곽 문제(A)에 포함했다.
- 배경색 번짐(초록·파랑·보라·분홍): 경계 띠 비율이 안쪽과 큰 차이 없음.
  - 육안으로 서윤 special의 라벤더 띠, 유진의 붉은 점선 외곽을 따로 찾았다.
- 얼굴 선명도: 지현 6개 포즈의 표정 대부분이 neutral의 0.44~0.59배로 흐리다.
- 얼굴 밖 차이: 리아 special, 서윤 office03이 크다(최대 1249px).

## 심각도 집계

높음 100 / 중간 73 / 낮음 46 / 정상 19

## 파일별 표

| 파일 | 문제 | 심각도 | 고칠 방법 |
|---|---|---|---|
| jihyun/jihyun_casual_pose01_blush.png | 얼굴 흐림(neutral 대비 0.563); 왼쪽 머리 외곽 계단 약간 | 높음 | A,B,C |
| jihyun/jihyun_casual_pose01_neutral.png | 왼쪽 머리 외곽 계단 약간 | 낮음 | A |
| jihyun/jihyun_casual_pose01_sad.png | 얼굴 흐림(neutral 대비 0.467); 왼쪽 머리 외곽 계단 약간 | 높음 | A,B,C |
| jihyun/jihyun_casual_pose01_serious.png | 얼굴 흐림(neutral 대비 0.567); 왼쪽 머리 외곽 계단 약간 | 높음 | A,B,C |
| jihyun/jihyun_casual_pose01_smile.png | 얼굴 흐림(neutral 대비 0.443); 왼쪽 머리 외곽 계단 약간 | 높음 | A,B,C |
| jihyun/jihyun_casual_pose01_surprise.png | 얼굴 흐림(neutral 대비 0.506); 왼쪽 머리 외곽 계단 약간 | 높음 | A,B,C |
| jihyun/jihyun_casual_pose02_blush.png | 실루엣 전체에 두꺼운 검은 외곽·계단 | 높음 | A |
| jihyun/jihyun_casual_pose02_neutral.png | 실루엣 전체에 두꺼운 검은 외곽·계단 | 높음 | A |
| jihyun/jihyun_casual_pose02_sad.png | 실루엣 전체에 두꺼운 검은 외곽·계단 | 높음 | A |
| jihyun/jihyun_casual_pose02_serious.png | 실루엣 전체에 두꺼운 검은 외곽·계단 | 높음 | A |
| jihyun/jihyun_casual_pose02_smile.png | 얼굴 흐림(neutral 대비 0.711); 실루엣 전체에 두꺼운 검은 외곽·계단; [알려진] 감은 눈 끝 회색·흰 속눈썹 번짐 | 높음 | A,B,C,D |
| jihyun/jihyun_casual_pose02_surprise.png | 실루엣 전체에 두꺼운 검은 외곽·계단 | 높음 | A |
| jihyun/jihyun_home_pose01_blush.png | 얼굴 흐림(neutral 대비 0.576); 왼쪽 머리 외곽에 검은 점 찍힘 | 높음 | A,B,C |
| jihyun/jihyun_home_pose01_neutral.png | 왼쪽 머리 외곽에 검은 점 찍힘 | 중간 | A |
| jihyun/jihyun_home_pose01_sad.png | 얼굴 흐림(neutral 대비 0.49); 왼쪽 머리 외곽에 검은 점 찍힘 | 높음 | A,B,C |
| jihyun/jihyun_home_pose01_serious.png | 얼굴 흐림(neutral 대비 0.587); 왼쪽 머리 외곽에 검은 점 찍힘 | 높음 | A,B,C |
| jihyun/jihyun_home_pose01_smile.png | 얼굴 흐림(neutral 대비 0.479); 왼쪽 머리 외곽에 검은 점 찍힘 | 높음 | A,B,C |
| jihyun/jihyun_home_pose01_surprise.png | 얼굴 흐림(neutral 대비 0.525); 왼쪽 머리 외곽에 검은 점 찍힘 | 높음 | A,B,C |
| jihyun/jihyun_home_pose02_blush.png | 포즈 전체가 약간 흐림 | 낮음 | B |
| jihyun/jihyun_home_pose02_neutral.png | 포즈 전체가 약간 흐림 | 낮음 | B |
| jihyun/jihyun_home_pose02_sad.png | 포즈 전체가 약간 흐림; 슬픔인데 입이 웃는 입(확인 필요) | 중간 | B,D |
| jihyun/jihyun_home_pose02_serious.png | 포즈 전체가 약간 흐림; 진지인데 입이 웃는 입(확인 필요) | 중간 | B,D |
| jihyun/jihyun_home_pose02_smile.png | 얼굴 흐림(neutral 대비 0.685); 포즈 전체가 약간 흐림 | 중간 | B,C |
| jihyun/jihyun_home_pose02_surprise.png | 포즈 전체가 약간 흐림 | 낮음 | B |
| jihyun/jihyun_office_pose01_blush.png | 얼굴 흐림(neutral 대비 0.576); [알려진] 왼쪽 머리 외곽 계단; 볼 아래 사각 합성 경계 | 높음 | A,B,C |
| jihyun/jihyun_office_pose01_laugh.png | 얼굴 밖이 neutral과 39px 다름 [550, 106, 570, 272]; [알려진] 왼쪽 머리 외곽 계단 | 중간 | A,C |
| jihyun/jihyun_office_pose01_neutral.png | [알려진] 왼쪽 머리 외곽 계단 | 중간 | A |
| jihyun/jihyun_office_pose01_pout.png | 얼굴 흐림(neutral 대비 0.511); [알려진] 왼쪽 머리 외곽 계단; 입 모양 어색(작은 꼬불선) | 높음 | A,B,C,D |
| jihyun/jihyun_office_pose01_sad.png | 얼굴 흐림(neutral 대비 0.499); [알려진] 왼쪽 머리 외곽 계단 | 높음 | A,B,C |
| jihyun/jihyun_office_pose01_serious.png | 얼굴 흐림(neutral 대비 0.594); [알려진] 왼쪽 머리 외곽 계단 | 높음 | A,B,C |
| jihyun/jihyun_office_pose01_smile.png | 얼굴 흐림(neutral 대비 0.482); [알려진] 왼쪽 머리 외곽 계단 | 높음 | A,B,C |
| jihyun/jihyun_office_pose01_surprise.png | 얼굴 흐림(neutral 대비 0.528); [알려진] 왼쪽 머리 외곽 계단 | 높음 | A,B,C |
| jihyun/jihyun_office_pose02_blush.png | 머리 외곽 전체 계단·점선(가장 심함), 전체 흐림 | 높음 | A,B |
| jihyun/jihyun_office_pose02_laugh.png | 얼굴 밖이 neutral과 167px 다름 [404, 110, 634, 390]; 머리 외곽 전체 계단·점선(가장 심함), 전체 흐림 | 높음 | A,B,C |
| jihyun/jihyun_office_pose02_neutral.png | 머리 외곽 전체 계단·점선(가장 심함), 전체 흐림 | 높음 | A,B |
| jihyun/jihyun_office_pose02_pout.png | 얼굴 약간 흐림(neutral 대비 0.828); 머리 외곽 전체 계단·점선(가장 심함), 전체 흐림; 입 모양 어색(작은 꼬불선) | 높음 | A,B,D |
| jihyun/jihyun_office_pose02_sad.png | 얼굴 약간 흐림(neutral 대비 0.813); 머리 외곽 전체 계단·점선(가장 심함), 전체 흐림 | 높음 | A,B |
| jihyun/jihyun_office_pose02_serious.png | 머리 외곽 전체 계단·점선(가장 심함), 전체 흐림 | 높음 | A,B |
| jihyun/jihyun_office_pose02_smile.png | 얼굴 흐림(neutral 대비 0.786); 머리 외곽 전체 계단·점선(가장 심함), 전체 흐림 | 높음 | A,B,C |
| jihyun/jihyun_office_pose02_surprise.png | 얼굴 약간 흐림(neutral 대비 0.86); 머리 외곽 전체 계단·점선(가장 심함), 전체 흐림 | 높음 | A,B |
| jihyun/jihyun_office_pose03_blush.png | 얼굴 흐림(neutral 대비 0.567); [알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단 | 높음 | A,B,C,D |
| jihyun/jihyun_office_pose03_laugh.png | 얼굴 밖이 neutral과 108px 다름 [546, 107, 746, 619]; [알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단 | 높음 | A,C,D |
| jihyun/jihyun_office_pose03_neutral.png | [알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단 | 높음 | A,D |
| jihyun/jihyun_office_pose03_pout.png | 얼굴 흐림(neutral 대비 0.492); [알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단; 입 모양 어색(작은 꼬불선) | 높음 | A,B,C,D |
| jihyun/jihyun_office_pose03_sad.png | 얼굴 흐림(neutral 대비 0.478); [알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단 | 높음 | A,B,C,D |
| jihyun/jihyun_office_pose03_serious.png | 얼굴 흐림(neutral 대비 0.582); [알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단 | 높음 | A,B,C,D |
| jihyun/jihyun_office_pose03_smile.png | 얼굴 흐림(neutral 대비 0.469); [알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단 | 높음 | A,B,C,D |
| jihyun/jihyun_office_pose03_surprise.png | 얼굴 흐림(neutral 대비 0.515); [알려진] 왼쪽 어깨 쪽 머리가 하얗게 탈색, 외곽 계단 | 높음 | A,B,C,D |
| jihyun/jihyun_special_pose01_blush.png | 얼굴 흐림(neutral 대비 0.542) | 높음 | B,C |
| jihyun/jihyun_special_pose01_laugh.png | 얼굴 밖이 neutral과 53px 다름 [541, 107, 618, 188] | 중간 | C |
| jihyun/jihyun_special_pose01_neutral.png | 이상 없음 | 정상 | 그대로 복사 |
| jihyun/jihyun_special_pose01_pout.png | 얼굴 흐림(neutral 대비 0.471); [알려진] 입 모양 어색(작은 꼬불선) | 높음 | B,C,D |
| jihyun/jihyun_special_pose01_sad.png | 얼굴 흐림(neutral 대비 0.458) | 높음 | B,C |
| jihyun/jihyun_special_pose01_serious.png | 얼굴 흐림(neutral 대비 0.557) | 높음 | B,C |
| jihyun/jihyun_special_pose01_smile.png | 얼굴 흐림(neutral 대비 0.44) | 높음 | B,C |
| jihyun/jihyun_special_pose01_surprise.png | 얼굴 흐림(neutral 대비 0.496) | 높음 | B,C |
| jihyun/jihyun_winter_pose01_blush.png | [알려진] 왼쪽 소매 윗선에 모난 자국; 오른쪽 머리끝 진한 빨강 띠(확인 필요); 포즈 전체 약간 흐림 | 중간 | B,D |
| jihyun/jihyun_winter_pose01_neutral.png | [알려진] 왼쪽 소매 윗선에 모난 자국; 오른쪽 머리끝 진한 빨강 띠(확인 필요); 포즈 전체 약간 흐림 | 중간 | B,D |
| jihyun/jihyun_winter_pose01_smile.png | 얼굴 약간 흐림(neutral 대비 0.83); [알려진] 왼쪽 소매 윗선에 모난 자국; 오른쪽 머리끝 진한 빨강 띠(확인 필요); 포즈 전체 약간 흐림; 감은 왼눈 속눈썹 거침 | 중간 | B,D |
| ria/ria_casual_pose01_blush.png | 얼굴 밖이 neutral과 42px 다름 [523, 56, 675, 296]; 머리 외곽 점선 | 중간 | A,C |
| ria/ria_casual_pose01_neutral.png | 머리 외곽 점선; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 낮음 | A,D |
| ria/ria_casual_pose01_sad.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_casual_pose01_serious.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_casual_pose01_smile.png | 얼굴 밖이 neutral과 45px 다름 [523, 55, 675, 295]; 머리 외곽 점선 | 중간 | A,C |
| ria/ria_casual_pose01_surprise.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_casual_pose01_teary.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_casual_pose02_blush.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_casual_pose02_neutral.png | 머리 외곽 점선; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 낮음 | A,D |
| ria/ria_casual_pose02_sad.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_casual_pose02_serious.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_casual_pose02_smile.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_casual_pose02_surprise.png | 머리 외곽 점선 | 낮음 | A |
| ria/ria_home_pose01_blush.png | 오른쪽 머리 외곽 두꺼운 검은 계단 | 높음 | A |
| ria/ria_home_pose01_neutral.png | 오른쪽 머리 외곽 두꺼운 검은 계단; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 높음 | A,D |
| ria/ria_home_pose01_sad.png | 오른쪽 머리 외곽 두꺼운 검은 계단 | 높음 | A |
| ria/ria_home_pose01_serious.png | 오른쪽 머리 외곽 두꺼운 검은 계단 | 높음 | A |
| ria/ria_home_pose01_smile.png | 오른쪽 머리 외곽 두꺼운 검은 계단 | 높음 | A |
| ria/ria_home_pose01_surprise.png | 오른쪽 머리 외곽 두꺼운 검은 계단 | 높음 | A |
| ria/ria_home_pose02_blush.png | 포즈 전체 흐림(저해상 확대 느낌); 머리 외곽 점선 | 중간 | A,B |
| ria/ria_home_pose02_neutral.png | 포즈 전체 흐림(저해상 확대 느낌); 머리 외곽 점선; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 중간 | A,B,D |
| ria/ria_home_pose02_sad.png | 포즈 전체 흐림(저해상 확대 느낌); 머리 외곽 점선 | 중간 | A,B |
| ria/ria_home_pose02_serious.png | 포즈 전체 흐림(저해상 확대 느낌); 머리 외곽 점선 | 중간 | A,B |
| ria/ria_home_pose02_smile.png | 포즈 전체 흐림(저해상 확대 느낌); 머리 외곽 점선 | 중간 | A,B |
| ria/ria_home_pose02_surprise.png | 얼굴 밖이 neutral과 148px 다름 [296, 58, 653, 737]; 포즈 전체 흐림(저해상 확대 느낌); 머리 외곽 점선 | 중간 | A,B,C |
| ria/ria_office_pose01_blush.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose01_laugh.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose01_neutral.png | 머리 외곽 갈색 점선; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 중간 | A,D |
| ria/ria_office_pose01_pout.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose01_sad.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose01_serious.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose01_smile.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose01_surprise.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose02_blush.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose02_laugh.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose02_neutral.png | 머리 외곽 갈색 점선; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 중간 | A,D |
| ria/ria_office_pose02_pout.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose02_sad.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose02_serious.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose02_smile.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose02_surprise.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose03_blush.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose03_laugh.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose03_neutral.png | 머리 외곽 갈색 점선; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 중간 | A,D |
| ria/ria_office_pose03_pout.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose03_sad.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose03_serious.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose03_smile.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_office_pose03_surprise.png | 머리 외곽 갈색 점선 | 중간 | A |
| ria/ria_special_pose01_blush.png | 머리 외곽 점선; 흔드는 손 모양이 표정마다 다름 | 높음 | A,C |
| ria/ria_special_pose01_laugh.png | 머리 외곽 점선; 흔드는 손 모양이 표정마다 다름 | 높음 | A,C |
| ria/ria_special_pose01_neutral.png | 머리 외곽 점선; 흔드는 손 모양이 표정마다 다름; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 높음 | A,C,D |
| ria/ria_special_pose01_pout.png | 머리 외곽 점선; 흔드는 손 모양이 표정마다 다름 | 높음 | A,C |
| ria/ria_special_pose01_sad.png | 얼굴 밖이 neutral과 247px 다름 [225, 64, 773, 760]; 머리 외곽 점선; 흔드는 손 모양이 표정마다 다름 | 높음 | A,C |
| ria/ria_special_pose01_serious.png | 얼굴 밖이 neutral과 247px 다름 [225, 64, 773, 760]; 머리 외곽 점선; 흔드는 손 모양이 표정마다 다름 | 높음 | A,C |
| ria/ria_special_pose01_smile.png | 얼굴 밖이 neutral과 247px 다름 [225, 64, 773, 760]; 머리 외곽 점선; 흔드는 손 모양이 표정마다 다름 | 높음 | A,C |
| ria/ria_special_pose01_surprise.png | 얼굴 밖이 neutral과 424px 다름 [217, 64, 773, 758]; 머리 외곽 점선; 흔드는 손 모양이 표정마다 다름 | 높음 | A,C |
| ria/ria_winter_pose01_blush.png | 포니테일 오른쪽 점선 외곽 | 중간 | A |
| ria/ria_winter_pose01_neutral.png | 포니테일 오른쪽 점선 외곽; neutral 눈만 밝은 하늘색, 다른 표정은 진한 남색(확인 필요) | 중간 | A,D |
| ria/ria_winter_pose01_smile.png | 포니테일 오른쪽 점선 외곽 | 중간 | A |
| seoyun/seoyun_casual_pose01_blush.png | 머리 외곽 점선; 홍조가 세로 줄무늬 사각형(합성 자국) | 중간 | A,D |
| seoyun/seoyun_casual_pose01_neutral.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_casual_pose01_sad.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_casual_pose01_serious.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_casual_pose01_smile.png | 얼굴 밖이 neutral과 70px 다름 [382, 353, 391, 421]; 머리 외곽 점선 | 중간 | A,C |
| seoyun/seoyun_casual_pose01_surprise.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_casual_pose01_teary.png | 머리 외곽 점선; 눈물이 흰 덩어리로 번짐 | 중간 | A,D |
| seoyun/seoyun_casual_pose02_blush.png | 머리 외곽 점선(얼굴 육안 미확인 → 확인 필요) | 낮음 | A |
| seoyun/seoyun_casual_pose02_neutral.png | 머리 외곽 점선(얼굴 육안 미확인 → 확인 필요) | 낮음 | A |
| seoyun/seoyun_casual_pose02_sad.png | 머리 외곽 점선(얼굴 육안 미확인 → 확인 필요) | 낮음 | A |
| seoyun/seoyun_casual_pose02_serious.png | 머리 외곽 점선(얼굴 육안 미확인 → 확인 필요) | 낮음 | A |
| seoyun/seoyun_casual_pose02_smile.png | 머리 외곽 점선(얼굴 육안 미확인 → 확인 필요) | 낮음 | A |
| seoyun/seoyun_casual_pose02_surprise.png | 머리 외곽 점선(얼굴 육안 미확인 → 확인 필요) | 낮음 | A |
| seoyun/seoyun_home_pose01_blush.png | neutral이 이 표정보다 흐림(비율 1.428); 얼굴 밖이 neutral과 79px 다름 [442, 185, 616, 287]; 머리 외곽 점선 | 중간 | A,B,C |
| seoyun/seoyun_home_pose01_neutral.png | 머리 외곽 점선; 다른 표정보다 흐림 | 중간 | A,B |
| seoyun/seoyun_home_pose01_sad.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_home_pose01_serious.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_home_pose01_smile.png | neutral이 이 표정보다 흐림(비율 1.488); 얼굴 밖이 neutral과 56px 다름 [608, 192, 616, 205]; 머리 외곽 점선 | 중간 | A,B,C |
| seoyun/seoyun_home_pose01_surprise.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_home_pose02_blush.png | neutral이 이 표정보다 흐림(비율 1.548); 머리 외곽 점선 | 중간 | A,B |
| seoyun/seoyun_home_pose02_neutral.png | 머리 외곽 점선; 흐리고 왼눈 밑 점이 안 보임(확인 필요) | 높음 | A,B,D |
| seoyun/seoyun_home_pose02_sad.png | neutral이 이 표정보다 흐림(비율 1.522); 머리 외곽 점선 | 중간 | A,B |
| seoyun/seoyun_home_pose02_serious.png | neutral이 이 표정보다 흐림(비율 1.515); 머리 외곽 점선 | 중간 | A,B |
| seoyun/seoyun_home_pose02_smile.png | neutral이 이 표정보다 흐림(비율 1.559); 머리 외곽 점선 | 중간 | A,B |
| seoyun/seoyun_home_pose02_surprise.png | neutral이 이 표정보다 흐림(비율 1.378); 머리 외곽 점선 | 중간 | A,B |
| seoyun/seoyun_office_pose01_blush.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose01_laugh.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose01_neutral.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose01_pout.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose01_sad.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose01_serious.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose01_smile.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose01_surprise.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose02_blush.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose02_laugh.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose02_neutral.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose02_pout.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose02_sad.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose02_serious.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose02_smile.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose02_surprise.png | 머리 외곽 점선 | 낮음 | A |
| seoyun/seoyun_office_pose03_blush.png | 오른쪽 어깨에 흰 계단 외곽 | 중간 | A,E |
| seoyun/seoyun_office_pose03_laugh.png | 얼굴 밖이 neutral과 620px 다름 [256, 371, 772, 826]; 오른쪽 어깨에 흰 계단 외곽 | 높음 | A,C,E |
| seoyun/seoyun_office_pose03_neutral.png | 오른쪽 어깨에 흰 계단 외곽 | 중간 | A,E |
| seoyun/seoyun_office_pose03_pout.png | 얼굴 밖이 neutral과 620px 다름 [256, 371, 772, 826]; 오른쪽 어깨에 흰 계단 외곽 | 높음 | A,C,E |
| seoyun/seoyun_office_pose03_sad.png | 얼굴 밖이 neutral과 1249px 다름 [257, 365, 771, 820]; 오른쪽 어깨에 흰 계단 외곽 | 높음 | A,C,E |
| seoyun/seoyun_office_pose03_serious.png | 얼굴 밖이 neutral과 198px 다름 [257, 371, 772, 816]; 오른쪽 어깨에 흰 계단 외곽 | 중간 | A,C,E |
| seoyun/seoyun_office_pose03_smile.png | 얼굴 밖이 neutral과 119px 다름 [265, 365, 771, 789]; 오른쪽 어깨에 흰 계단 외곽 | 중간 | A,C,E |
| seoyun/seoyun_office_pose03_surprise.png | 얼굴 밖이 neutral과 148px 다름 [262, 374, 771, 818]; 오른쪽 어깨에 흰 계단 외곽 | 중간 | A,C,E |
| seoyun/seoyun_special_pose01_blush.png | [알려진] 오른쪽 머리에 라벤더 띠·점선 외곽 | 높음 | A,D |
| seoyun/seoyun_special_pose01_laugh.png | [알려진] 오른쪽 머리에 라벤더 띠·점선 외곽 | 높음 | A,D |
| seoyun/seoyun_special_pose01_neutral.png | [알려진] 오른쪽 머리에 라벤더 띠·점선 외곽; 왼눈 밑 점이 안 보임(확인 필요) | 높음 | A,D |
| seoyun/seoyun_special_pose01_pout.png | [알려진] 오른쪽 머리에 라벤더 띠·점선 외곽; 입 주변 분홍 얼룩 | 높음 | A,D |
| seoyun/seoyun_special_pose01_sad.png | 얼굴 밖이 neutral과 45px 다름 [342, 105, 617, 387]; [알려진] 오른쪽 머리에 라벤더 띠·점선 외곽 | 높음 | A,C,D |
| seoyun/seoyun_special_pose01_serious.png | [알려진] 오른쪽 머리에 라벤더 띠·점선 외곽 | 높음 | A,D |
| seoyun/seoyun_special_pose01_smile.png | 얼굴 밖이 neutral과 45px 다름 [342, 104, 617, 387]; [알려진] 오른쪽 머리에 라벤더 띠·점선 외곽 | 높음 | A,C,D |
| seoyun/seoyun_special_pose01_surprise.png | [알려진] 오른쪽 머리에 라벤더 띠·점선 외곽 | 높음 | A,D |
| seoyun/seoyun_winter_pose01_blush.png | 머리 오른쪽 점선 외곽 | 낮음 | A |
| seoyun/seoyun_winter_pose01_neutral.png | 머리 오른쪽 점선 외곽 | 낮음 | A |
| seoyun/seoyun_winter_pose01_smile.png | 얼굴 밖이 neutral과 84px 다름 [633, 296, 765, 538]; 머리 오른쪽 점선 외곽 | 중간 | A,C |
| yujin/yujin_casual_pose01_blush.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose01_neutral.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose01_sad.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose01_serious.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose01_smile.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose01_surprise.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose02_blush.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose02_neutral.png | [알려진] 눈 색이 옅은 회갈색(다른 표정은 주황 갈색) | 중간 | D |
| yujin/yujin_casual_pose02_sad.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose02_serious.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose02_smile.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_casual_pose02_surprise.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_home_pose01_blush.png | [알려진] 머리 외곽 점선·계단, 후드 외곽 점선 | 높음 | A |
| yujin/yujin_home_pose01_neutral.png | [알려진] 머리 외곽 점선·계단, 후드 외곽 점선 | 높음 | A |
| yujin/yujin_home_pose01_sad.png | [알려진] 머리 외곽 점선·계단, 후드 외곽 점선 | 높음 | A |
| yujin/yujin_home_pose01_serious.png | [알려진] 머리 외곽 점선·계단, 후드 외곽 점선 | 높음 | A |
| yujin/yujin_home_pose01_smile.png | [알려진] 머리 외곽 점선·계단, 후드 외곽 점선 | 높음 | A |
| yujin/yujin_home_pose01_surprise.png | [알려진] 머리 외곽 점선·계단, 후드 외곽 점선 | 높음 | A |
| yujin/yujin_home_pose02_blush.png | 얼굴 밖이 neutral과 34px 다름 [427, 130, 583, 263] | 중간 | C |
| yujin/yujin_home_pose02_neutral.png | 얼굴이 다른 표정과 그림이 다르고 흐림(안경테·눈)(확인 필요) | 중간 | B,D |
| yujin/yujin_home_pose02_sad.png | 얼굴 밖이 neutral과 31px 다름 [427, 130, 583, 263] | 중간 | C |
| yujin/yujin_home_pose02_serious.png | 얼굴 밖이 neutral과 31px 다름 [427, 130, 583, 263] | 중간 | C |
| yujin/yujin_home_pose02_smile.png | 얼굴 밖이 neutral과 32px 다름 [427, 130, 583, 263] | 중간 | C |
| yujin/yujin_home_pose02_surprise.png | 얼굴 밖이 neutral과 33px 다름 [427, 130, 583, 265] | 중간 | C |
| yujin/yujin_office_pose01_blush.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_office_pose01_laugh.png | [알려진] 렌즈 안 빗금 홍조, 감은 눈 속눈썹 흰 번짐 | 중간 | D |
| yujin/yujin_office_pose01_neutral.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_office_pose01_pout.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_office_pose01_sad.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_office_pose01_serious.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_office_pose01_smile.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_office_pose01_surprise.png | 이상 없음 | 정상 | 그대로 복사 |
| yujin/yujin_office_pose02_blush.png | [알려진] 머리끝 계단(오른쪽 아래 조각진 끝) | 높음 | A |
| yujin/yujin_office_pose02_laugh.png | [알려진] 머리끝 계단(오른쪽 아래 조각진 끝); [알려진] 렌즈 안 빗금 홍조, 감은 눈 속눈썹 흰 번짐 | 높음 | A,D |
| yujin/yujin_office_pose02_neutral.png | [알려진] 머리끝 계단(오른쪽 아래 조각진 끝) | 높음 | A |
| yujin/yujin_office_pose02_pout.png | [알려진] 머리끝 계단(오른쪽 아래 조각진 끝) | 높음 | A |
| yujin/yujin_office_pose02_sad.png | [알려진] 머리끝 계단(오른쪽 아래 조각진 끝) | 높음 | A |
| yujin/yujin_office_pose02_serious.png | [알려진] 머리끝 계단(오른쪽 아래 조각진 끝) | 높음 | A |
| yujin/yujin_office_pose02_smile.png | [알려진] 머리끝 계단(오른쪽 아래 조각진 끝) | 높음 | A |
| yujin/yujin_office_pose02_surprise.png | [알려진] 머리끝 계단(오른쪽 아래 조각진 끝) | 높음 | A |
| yujin/yujin_office_pose03_blush.png | [알려진] 머리끝 계단, 카디건 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_office_pose03_laugh.png | 얼굴 밖이 neutral과 80px 다름 [427, 39, 624, 227]; [알려진] 머리끝 계단, 카디건 외곽 붉은 점선; [알려진] 렌즈 안 빗금 홍조 | 높음 | A,C,D |
| yujin/yujin_office_pose03_neutral.png | [알려진] 머리끝 계단, 카디건 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_office_pose03_pout.png | [알려진] 머리끝 계단, 카디건 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_office_pose03_sad.png | 얼굴 밖이 neutral과 47px 다름 [427, 40, 533, 219]; [알려진] 머리끝 계단, 카디건 외곽 붉은 점선 | 높음 | A,C |
| yujin/yujin_office_pose03_serious.png | 얼굴 밖이 neutral과 37px 다름 [436, 41, 616, 218]; [알려진] 머리끝 계단, 카디건 외곽 붉은 점선 | 높음 | A,C |
| yujin/yujin_office_pose03_smile.png | [알려진] 머리끝 계단, 카디건 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_office_pose03_surprise.png | [알려진] 머리끝 계단, 카디건 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_special_pose01_blush.png | [알려진] 머리끝 계단, 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_special_pose01_laugh.png | 얼굴 밖이 neutral과 36px 다름 [441, 61, 621, 270]; [알려진] 머리끝 계단, 외곽 붉은 점선; [알려진] 렌즈 안 빗금 홍조 | 높음 | A,C,D |
| yujin/yujin_special_pose01_neutral.png | [알려진] 머리끝 계단, 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_special_pose01_pout.png | [알려진] 머리끝 계단, 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_special_pose01_sad.png | [알려진] 머리끝 계단, 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_special_pose01_serious.png | [알려진] 머리끝 계단, 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_special_pose01_smile.png | [알려진] 머리끝 계단, 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_special_pose01_surprise.png | [알려진] 머리끝 계단, 외곽 붉은 점선 | 높음 | A |
| yujin/yujin_winter_pose01_blush.png | [알려진] 머리 오른쪽 점선 외곽, 목도리 아래 계단 | 중간 | A |
| yujin/yujin_winter_pose01_neutral.png | [알려진] 머리 오른쪽 점선 외곽, 목도리 아래 계단 | 중간 | A |
| yujin/yujin_winter_pose01_smile.png | [알려진] 머리 오른쪽 점선 외곽, 목도리 아래 계단 | 중간 | A |
