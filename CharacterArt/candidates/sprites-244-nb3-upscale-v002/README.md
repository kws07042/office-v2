# sprites-244-nb3-upscale-v002 — 흐린 6포즈 선명화 후보

- 상태: **후보(미승인)**. 게임 폴더에는 반영하지 않았다.
- 입력: `../sprites-244-nb3-fix-v001/`의 보정본 41장(유진 생활복 pose01·02, 집옷 pose02, 업무복 pose01 / 지현 생활복 pose02, 집옷 pose02).
- 나머지 31장의 보정본은 v001, 그 밖의 172장은 업로드 zip 원본을 쓴다.
- 작업일: 2026-12-09. 로컬 실행만 했고 외부 서비스에 그림을 보내지 않았다.

## 도구와 출처

- 모델: Real-ESRGAN `RealESRGAN_x4plus_anime_6B.pth`. 출처: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth (BSD-3-Clause).
- 모델 SHA-256: `f872d837d3c90ed2e05227bed711af5671a6fd1c9f7d7e91c911a61f155e99da`. 저장소에는 넣지 않았다.
- 불러오기: `torch.load(weights_only=True)` + spandrel 0.4.2, torch 2.15.0+cu132 (CPU).
- 스크립트: `upscale_sr.py`, `upscale_batch.py` (작업 당시 사본, 경로는 작업 환경 기준).

## 방법

1. 투명 영역의 색을 가장 가까운 보이는 색으로 채운 뒤 0.75배로 줄인다.
2. 모델로 4배 확대(색과 알파를 따로)한 뒤 1024×1536으로 줄인다.
3. 몸은 포즈의 neutral 1장만 처리한다. 다른 표정은 neutral과 달라진 얼굴 영역(+48px)만 같은 방법으로 처리해 16px 경계를 부드럽게 섞어 붙인다. 그래서 표정끼리 몸 픽셀이 같다.

## 개별 수정

- `yujin_office_pose01_laugh`: 업로드 원본부터 오른쪽 눈에 눈동자가 반쯤 남아 있었다(다른 유진 laugh는 두 눈 모두 감은 곡선). 같은 얼굴 배치의 `yujin_office_pose03_laugh` 오른쪽 감은 눈(x 525~600, y 145~210 안의 변화 영역)을 옮기고, 두 neutral의 저주파 색 차이를 더해 피부색을 맞춘 뒤 얼굴 영역만 다시 업스케일해 합성했다.

## 검사

- 41장 모두 1024×1536 RGBA, 실루엣 덩어리 1개, 초록 번짐 0.
- 선명도 지표(2배 축소·확대 오차, 기존 선명한 입상 약 6~6.5): 포즈별 3.45~5.25 → 4.78~8.15.
- 머리끝·발끝 위치 변화 1px 이하. 위치 정보 제안은 v001의 `SPRITE_METRICS_proposed.json` 그대로 유효.
- 얼굴·손·코트 외곽 확대 대조와 표정 시트로 이음새 없음을 확인. 니트 골지 같은 잔무늬는 다소 단순해졌다.
- 실제 Ren'Py 실행 확인은 하지 않았다.

## 파일 해시 (v001 → v002)

| 파일 | v001 SHA-256 | v002 SHA-256 |
|---|---|---|
| jihyun/jihyun_casual_pose02_blush.png | `71994e0e79d9c64ce29caf929a372dbf8c767777f2b6447affc463ee1012a11f` | `24a2caeb2c4397a72f0adb7295af201f48405b66b4ba17155bc256c6a3915a12` |
| jihyun/jihyun_casual_pose02_neutral.png | `984ebcdfd901f3bb981bbcd77f64fea274985bb6c5628b70c7c1fd19bf6f95b7` | `fae1c04791b686f99d612196fb1ab2d47ccbb6d45f4759d649d2745c62af5234` |
| jihyun/jihyun_casual_pose02_sad.png | `a6a043959cc4fc950cd27e0d34fa4d893f8118fbcc61524e06de98f43e5b1b3b` | `bd6963f280c2f2c7d20ff47f82673bc5b4765c2c72e35cde2838e60a07b59cfb` |
| jihyun/jihyun_casual_pose02_serious.png | `a10c64fc5cedf9b599480e8ec9cfaa88847e39bb2e45b91c5b5ee9687b8df6bd` | `3a14fe1b567d239bb6fab43a9fcdd16c0fc490626e2a1238c098eb18c518dccc` |
| jihyun/jihyun_casual_pose02_smile.png | `9670059f867328245c9dd07e970787b3a5851d6811e20616cea0ce016da04bab` | `0f9425339dd6954a2237026b2d4a77a53f08814a37f47c0c8aa50b982a1796f0` |
| jihyun/jihyun_casual_pose02_surprise.png | `5e050a1deec63816d58a79a6882a3f9f04d59fe5e7324dbb89f2a7884b64a403` | `d4b432c3d15f78f8e714e456fdfd925376cd56f17623ac16fc99106c2f3c620b` |
| jihyun/jihyun_casual_pose02_teary.png | `ac6d87127141a49d97624b00309006838a9064dfb8de9e3efa7f873191ac5b5f` | `a834f049ecdd89a2c4246694984357b23f178d577119849c517a102c8ae02820` |
| jihyun/jihyun_home_pose02_blush.png | `4828140fc69c3e315494d9dd2c39932bf0f22e91855639139666e8da94eb2389` | `c418a24c0b29bab5d69d1ce889d7c67c578fcf6f41d1214fed40b4b9f87be6bd` |
| jihyun/jihyun_home_pose02_neutral.png | `65d00ed994e2641fdddb56eab1e4379d9581619ce143e8ae345c14e0a0a3d45d` | `5052a2a64f404ea07691352e8960948ffd6d03a1dd3a67a3f4ea72394973350e` |
| jihyun/jihyun_home_pose02_sad.png | `0d34134fdf988a30688db0d3c2ceb7d0e3791a128eef2bd9d63b78b2dddec30a` | `c24c4088e1225f80358bc2e925f63fd0b343b1eb16945637f321a8746964ead2` |
| jihyun/jihyun_home_pose02_serious.png | `56adc898d1ae03c23f27f0f7094f13756d22009fe31695436a6b8b64787e5d75` | `9e1c7d29a421979893ff3e3cd92147ff63f8ad1620eee99f4fe7dd0854e066b3` |
| jihyun/jihyun_home_pose02_smile.png | `1aca2064e9ba80ea4496e723173e4c0606ecbb4208914b9e37a53dd820b43258` | `faf1c0444946b95ec9ac1c7bfd8ada908110aea81b87d8be12f70f55959c4276` |
| jihyun/jihyun_home_pose02_surprise.png | `72ac6571a7d3a7d58df969d74ab8c4b704dfda87785366e59db359d88d134a5f` | `656143ac62dd792bcb6e53e56e859f757148f8b69b037ebc2ca1424a8a95a49f` |
| yujin/yujin_casual_pose01_blush.png | `2988fe1218db49cceef3dc95d86ba76c7a861561ea5f432a8a8503d3c3bb4e85` | `8f4e1fb61eb7e97e4368b37da4e56bce290f2502a9e92f4d551864f73ff80c62` |
| yujin/yujin_casual_pose01_neutral.png | `35754c08ed62a95965843c92b9de0b362980eddd4b69caf4c041418fab1420c4` | `bc39fcca3f336664589e890c27c1b6b0beca84a6b687012ab9c1dc49e1c22515` |
| yujin/yujin_casual_pose01_sad.png | `671bda1b6674e3c8ac795b21d6ba3dfabf014c8adc563a24fe3d840b30b9443a` | `9ad4aa107871d6ee0758f6a0b5180c166d4bd6513fd8be1a3b53dd5eaf5a8942` |
| yujin/yujin_casual_pose01_serious.png | `b6664decf78f0feac6708ac14f04f28c4a489a2bda13d2b6b6f85aac5900ce7f` | `a178d641f74283b9be9b7d6d2060f8de83d943ac28aefc5ff3faba2ddd9f3e93` |
| yujin/yujin_casual_pose01_smile.png | `e61d0b761f820975845e620b041d8d3254ecbe8c9d8fc7b01d497cc754163feb` | `571858f3683b55b824335b235fc8cbf2c75acd81a064f229a3587178cf6c4c97` |
| yujin/yujin_casual_pose01_surprise.png | `b4473c02f3e8560536784daaca29ddc3d40b64d551ceb58a1e1da3e59f75587a` | `aa5cd6bc1d23bacf1b355591d70b0abbca8e2a94f628a5ae47092532964b67a6` |
| yujin/yujin_casual_pose01_teary.png | `5e759b3da8444b7e5b2ab126ae2f6d6557ac4909d6bb19b6d20019448730325c` | `af28fa6e7fff95f9293f28239261a8388462263c2a8dd17c04e7ad9a4f6cb26e` |
| yujin/yujin_casual_pose02_blush.png | `cfc0b461a76bc39ed33a8933140378233db6093b0af55ec2343a57228bb830d0` | `1a9d5e13693164ba9c6bf96a47e25c4a2af50bf6b7dc36f63eb2f1c9ec91ffdd` |
| yujin/yujin_casual_pose02_neutral.png | `7c597693d2fbe76fa0f74ba17f77562e13b990237bb20ddbfb6c0b874147a3eb` | `4cd7d21d1d704829bf77d42561d7f4e168e0454755c3ec36ddbe5fe13cca49a5` |
| yujin/yujin_casual_pose02_sad.png | `eae44bf69b53992cc6dcc05f123c0abb63e4cd340222079efef64667f9384ad7` | `870dee2f3372cc4523cc8d81c84df8f023f957cc50f96a13f98c3cfd3e3e4ece` |
| yujin/yujin_casual_pose02_serious.png | `5619ba054c2b659fc75901853d4381e7e9d61d2117743a72a1feaf7cfd4befac` | `51761e2c8bd7742e1168a18245b159e1f81088b0b97cc71f1869db86fd017814` |
| yujin/yujin_casual_pose02_smile.png | `1536689a7b52b33731ed01dc3f60c1f320404d5036a86c1ef0f363ca6320a581` | `82a1b37687905b2840bba7c31faec34fb13f848e9ce3f44cdafa573d66ffd3f4` |
| yujin/yujin_casual_pose02_surprise.png | `e1be915f10293adbcf76bf229db750983497dd52726b1469c0fb215c836e3388` | `57893c7a67dcb3d117885a97b577dd782d5d773a6cf60d5bb75095521193be4a` |
| yujin/yujin_casual_pose02_teary.png | `da92e4d8bbb463fdd03009c01c2bc397ba3f3300295216558b800535e893032b` | `ac8abf97abbe8c40fbe65df46a720d2f2548f51edf995f5bbcb1c8723ef3c947` |
| yujin/yujin_home_pose02_blush.png | `874b425f444571ef0af553dfe6393e6d940f762edba32972cee48330f6680845` | `8274632aa5a5d8355c1f676902f799082fb87249177163c1491d8093bd8a2d80` |
| yujin/yujin_home_pose02_neutral.png | `644b31df998c696c49701da01b1c1c1e778bddd167379a08cde03d26e26be78a` | `5a9a1ed6ac45b84f769eeef5b87ed05a4bd873cafba9e6cb00197867466eb7ec` |
| yujin/yujin_home_pose02_sad.png | `d7305c0d9fd42f85ce263ded5ccb641e85acda54b5a77133890123f7f5773ef2` | `617d1b2e8abe5db3a2bb7162aaa4967c7ad0fe30857269313e4ba23a91bbc34e` |
| yujin/yujin_home_pose02_serious.png | `223c7a98cd6c64751dc8c0f45d7b71b2890b24c50b45554f28c38806da4b1da8` | `21a93c020b23befa15c4bc7b53b7274c376ced736f28bfeba53d1458c214eee1` |
| yujin/yujin_home_pose02_smile.png | `2599eda5c7c4de47b67c3dd880d392273aea0bfa3b95be89da7756c83257a5eb` | `5eb55b928b6b747d1db8542e174cc51b4d7f14a6c9d815e6f06bb7616fddd473` |
| yujin/yujin_home_pose02_surprise.png | `246f71fab3ebf5b43c816f96fc6bfc2db3886b02fd08886c3ec74249af3a3a8b` | `be21bd489fbaa445a5b0083d3b9f8e08615d87a2111f4e93c701a52bb98a48cf` |
| yujin/yujin_office_pose01_blush.png | `6c26dbba5a3e30950760007cc7eb03b5581e2001295d9535f31db3616fd64258` | `7f60ca238eeae6e5d0cd343780d73c6698958673bec86eabfaabb5b4e3dd32ee` |
| yujin/yujin_office_pose01_laugh.png | `db5ff0a1068d2644d32b9dbf3e662317882e506c56c9eabffd90b9221b034cab` | `7cc86e8b1b60b4c6edb01e05eb21d53500ed7c8123225770efc95c90ee927a59` |
| yujin/yujin_office_pose01_neutral.png | `03b7a1dfebdb12a87daddf5458dd3c202917c2633d5789d1f3f5949917a5974f` | `904a0a2b9f5430783d09cd0914f339555ef538a62a6e60d5ea1e198bf6e6fc56` |
| yujin/yujin_office_pose01_pout.png | `b3dbe76fcc769caacf3f24347d079cc8110507326ef51e72016a499047e12e99` | `a2959ba314fa9a11663dd79c0d2803f7fe82d49af772ed89ce68964e67ee8b00` |
| yujin/yujin_office_pose01_sad.png | `8251ed1a0f3868e75bfea75c893a97a94a639e78eff4980e0f401e4704c0892f` | `07cfed544407f2ca67e05c078d6e9f2a87333634378ca50720e726367d34a1e5` |
| yujin/yujin_office_pose01_serious.png | `0206071b99cc5514697e4af9054211dced022fb6eb9045967cafde47b6371db5` | `2f2de4c4abdd1d1628c1d88a2d6640ad957a7a1d77740d7e5869e180228d7a6f` |
| yujin/yujin_office_pose01_smile.png | `e092423b7dc6e90f06ccb2970e4a31972ad71ea40d0b170e640db460eacb1400` | `71fb4c37856bf29b6ee8e2cf3d9bf6357f539be6aa5951133cbc81e2eb509654` |
| yujin/yujin_office_pose01_surprise.png | `ddeba44b834af2df9f26b77ccf78fb86b6f87c48caac6d879f4c0cec45855672` | `c6070ba2cf16fd277ced85b3338bbff28056331687fe45510c053738f858b70c` |
