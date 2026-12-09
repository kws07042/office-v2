# sprites-244-nb3-gemini-v003 — Gemini 재생성 얼굴 후보

- 상태: **후보(미승인)**. 게임 폴더에는 반영하지 않았다.
- 작업일: 2026-12-09. 사용자가 Gemini API 결제를 직접 연결한 뒤 재생성을 지시했다.
- 외부 전송: Google Gemini API(`gemini-3-pro-image`, Nano Banana Pro)에 입력 사진 17장과 참고 얼굴 크롭 5장을 보냈다. 대본·코드·다른 파일은 보내지 않았다.
- 우선순위: v003 > v002(`../sprites-244-nb3-upscale-v002/`) > v001(`../sprites-244-nb3-fix-v001/`) > 업로드 zip 원본.

## 고친 것 (15장)

| 파일 | 문제 | 수정 |
|---|---|---|
| yujin/yujin_office_pose01·02·03_laugh, yujin_special_pose01_laugh | 감은 눈 사이로 눈동자·흰자가 보임 | 두 눈을 감은 곡선으로. 입은 Gemini가 크게 웃는 열린 입으로 바꿈 |
| jihyun/jihyun_home_pose02_smile | 윙크 눈 바깥에 회색·흰 덩어리 | 두 눈 모두 감은 곡선 |
| jihyun/jihyun_home_pose02_surprise | 미소 입 위에 입이 겹침 | 작은 'o' 놀란 입 |
| jihyun/jihyun_casual_pose01_teary | 눈물이 점 노이즈 | 같은 포즈 sad에 깨끗한 눈물을 새로 그림 |
| yujin/yujin_casual_pose02_neutral | 오른쪽 눈만 붉은색 | 두 눈 모두 갈색 |
| jihyun_casual_pose02, ria_casual_pose01·02, seoyun_casual_pose01·02, yujin_casual_pose01·02 의 teary | 눈물이 없거나 약함 | 같은 포즈 sad에 눈물 추가 |

## 방법

1. 원본 RGBA를 단색 배경(파랑 #0047FF, 리아 초록 #00B140, 서윤 회색 #B8B8B8)에 합성해 Gemini에 보냈다. 프롬프트는 고칠 항목 하나만 지정하고 나머지는 그대로 두라고 했다(`tools/gemini_edit.py`).
2. 항목마다 후보 2장을 받아 SIFT 특징점 + RANSAC 닮음변환으로 원본 1024×1536 좌표에 맞췄다(`tools/align.py`).
3. 얼굴 타원 영역만 원본 위에 덮었다(`tools/composite.py`): 가우스 6px 경계, 외곽선에서 6px 안쪽만, Gemini 배경색에 가까운 픽셀 제외, 주변 링으로 색 차이 보정. **알파와 얼굴 밖 픽셀은 원본과 같다.**
4. `seoyun_casual_pose02_teary`는 Gemini가 서윤의 왼쪽 눈 아래 매력점(APPEARANCE_CURRENT 명세)을 지워서 원본 점을 다시 얹었다.
5. 스크립트 경로는 작업 환경 기준이다. API 키는 환경 프록시가 넣으며 파일에 없다.

## 고르지 않은 것

- 16 `seoyun_special_pose01` 머리 띠, 17 `jihyun_office_pose03` 머리색: Gemini가 머리 윤곽 자체를 다시 그려 원본 알파에 맞출 수 없었다. 17은 두 후보 모두 지현에게 안경을 추가했다. 반영하지 않음.

## 검사

- 15장 모두 1024×1536 RGBA, 알파가 기준 파일과 완전히 같음, 변경 범위는 얼굴 상자 안(약 x 451~618, y 129~308).
- 3배 확대 전후 비교로 눈·입·눈물·경계 이음새 확인. 리아 턱선 초록 번짐은 배경색 제외 처리 뒤 사라짐.
- 남은 차이: 유진은 렌즈 안쪽 안경테가 Gemini 쪽으로 조금 가늘고 분홍빛이다. 유진 laugh 4장은 이를 드러낸 미소에서 열린 웃음 입으로 바뀌었다. 리아 teary는 원래 sad보다 눈썹·입이 더 슬픈 표정이다.
- 실제 Ren'Py 실행 확인은 하지 않았다.

## 파일 해시

| 파일 | SHA-256 |
|---|---|
| jihyun/jihyun_casual_pose01_teary.png | `f197ad21a14230f85952d656fff6eb5b8bbb4fd8ccbff54ea9e04eb1c632c9b5` |
| jihyun/jihyun_casual_pose02_teary.png | `823f0bfdfba39d437763ca2a1e27cb5f22664a752cfc4cabd9a7e674e1a11cbd` |
| jihyun/jihyun_home_pose02_smile.png | `ac547ff90156825cc821b43b12526563e414818a8d0234c60fb9f940bc977986` |
| jihyun/jihyun_home_pose02_surprise.png | `d5b42d2813ceac2433527938fd2f077471f07f04fe24335d4bef8caa492cbfdd` |
| ria/ria_casual_pose01_teary.png | `2c79685a8896672415c5ea1b78687b52d7a0ade7ac3a2a323551e5644e546222` |
| ria/ria_casual_pose02_teary.png | `2601af6b8f31d6c971200c1ac48e74497f7c2026d65e310b7c2fee1e461a65e6` |
| seoyun/seoyun_casual_pose01_teary.png | `9576deb75374422eeb4243df3fab7f754b5d0dbc3a97a2e08da92a22bea26408` |
| seoyun/seoyun_casual_pose02_teary.png | `4999fdd690d5a8c57dbfb07f8d8503e76f6026e625b7ad0bd74ef65f95b6cc4f` |
| yujin/yujin_casual_pose01_teary.png | `8d94eb219ff2fa1f2150d1a34b8878b207cc8892f3a7f4e3a630b743e4605c67` |
| yujin/yujin_casual_pose02_neutral.png | `a8bd00815fe42952990e12026ee507bc95d0bc11784d7323474bfbf27f4ffc22` |
| yujin/yujin_casual_pose02_teary.png | `6def80ba514e5e8e314084e0495d61fdda41ea12fb53737cc12ffc85aa9ab2f3` |
| yujin/yujin_office_pose01_laugh.png | `4cb4570eb4026cfdd56e237b56609ee02ee7f658487d485617f76b7ae4081d24` |
| yujin/yujin_office_pose02_laugh.png | `eaebdd228388d61e36757a02e87235cba4dc3bee35d52a08a5d90f2fa7824f6c` |
| yujin/yujin_office_pose03_laugh.png | `718439b98cba3ca8f0f0ce06e9aee8225d86587bec650fed712d8aa0b799d025` |
| yujin/yujin_special_pose01_laugh.png | `bbd06376a9a39f515f0f6db07a1da0526777ab72e9594f54f6c06836e516a2f0` |
