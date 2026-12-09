# sprites-244-nb3-fix-v001 — 244장 세트 가장자리 보정 후보

- 상태: **후보(미승인)**. 게임 폴더·SPRITES.json·SPRITE_METRICS.json에는 아직 반영하지 않았다.
- 입력: 사용자 업로드 `office-v2-sprites-244-nb3-final.zip` (SHA-256 `e49df21397f71764adfd5893a8c6c931a32a27baecd1dad82f237b46fe53598e`, PNG 244장).
- 작업일: 2026-12-09. 도구: Python 3 + Pillow + NumPy + SciPy 픽셀 보정(생성 모델·외부 서비스 사용 없음).
- 이 폴더에는 보정한 72장만 있다. 나머지 172장은 zip 원본을 그대로 쓴다.

## 보정 내용

| 포즈 | 장수 | 보정 | 보존한 것 |
|---|---|---|---|
| yujin_home_pose02 / office_pose01 / casual_pose01 / casual_pose02 | 6/8/7/7 | 실루엣 가장자리(머리 영역은 14px까지)의 초록·자주 색번짐을 주변 무채색 머리색으로 교체, 밝기 유지 | 알파 전체, 내부 색 |
| jihyun_casual_pose02 | 7 | y≥700 외곽 알파 재안티앨리어싱 + 끊긴 외곽선을 1.6px 짙은 선으로 이어 그림 + 보정으로 생긴 점 제거 | 내부 색, 머리끝 |
| jihyun_home_pose02 | 6 | y 820~1405 같은 방식(털 슬리퍼 제외) | 슬리퍼, 상체 |
| seoyun_office_pose01 | 8 | x 640~645, y 545~729 머리의 붉은 수직 합성선을 좌우 픽셀 보간 | 알파 |
| jihyun_casual_pose01 / ria_office_pose03 / seoyun_office_pose03 | 7/8/8 | 3~9px 떨어진 점 삭제 | 나머지 전부 |

## 보정하지 않은 것

- seoyun_special_pose01 머리 연보라 띠: 칠해진 하이라이트라 자동 보정 시 줄무늬 얼룩이 생겨 보류. 재작업 필요.
- seoyun_office_pose02 x=369 수직선: 합성선이 아니라 팔 피부 경계여서 제외.
- 다시 그린 6포즈의 흐림, 리아·서윤 teary가 sad와 같은 문제, jihyun_office_pose03 머리 색빠짐: 재생성 필요.

## 검사 결과

- 72장 모두 1024×1536 RGBA, 디코드 정상, 실루엣 덩어리 1개, 막힌 투명 영역은 자연스러운 틈만 남음.
- 가장자리 색번짐 픽셀(초록+자주): 유진 4포즈 각각 719~922 → 1~9.
- 머리끝·발끝이 바뀐 20장의 위치 정보 제안: `SPRITE_METRICS_proposed.json`.
- 실제 Ren'Py 실행 확인은 하지 않았다.

## 파일 해시 (원본 → 보정본)

| 파일 | 원본 SHA-256 | 보정본 SHA-256 |
|---|---|---|
| yujin/yujin_home_pose02_blush.png | `614197f81ebf193325a6b5a0df3aa55ece2c2198f6912766dc48c0f533af0e92` | `874b425f444571ef0af553dfe6393e6d940f762edba32972cee48330f6680845` |
| yujin/yujin_home_pose02_neutral.png | `c806c57351a48cc339b5599a544c36b562bffb81fe783bece50d15189caec36e` | `644b31df998c696c49701da01b1c1c1e778bddd167379a08cde03d26e26be78a` |
| yujin/yujin_home_pose02_sad.png | `45bf803e41d6b1c79e22c44c75fba047168ba0dd91d011163c749683342d12f1` | `d7305c0d9fd42f85ce263ded5ccb641e85acda54b5a77133890123f7f5773ef2` |
| yujin/yujin_home_pose02_serious.png | `db781b5a3620b2d70b478a7cf27d514e414e34a6cae4c6c1c126365dd11064df` | `223c7a98cd6c64751dc8c0f45d7b71b2890b24c50b45554f28c38806da4b1da8` |
| yujin/yujin_home_pose02_smile.png | `fc6b1e03d0be5555ca000adf1692e0989c8eab7a86f5151df272ae7ff241d316` | `2599eda5c7c4de47b67c3dd880d392273aea0bfa3b95be89da7756c83257a5eb` |
| yujin/yujin_home_pose02_surprise.png | `61c480d438eddc8c76a5c1152f58c44b7a21a3d5222175c96222a35f35d05cff` | `246f71fab3ebf5b43c816f96fc6bfc2db3886b02fd08886c3ec74249af3a3a8b` |
| yujin/yujin_office_pose01_blush.png | `7bf04d0a735603e596976638f8e8897ed8dbc4056624a017558a8d1659e7fcee` | `6c26dbba5a3e30950760007cc7eb03b5581e2001295d9535f31db3616fd64258` |
| yujin/yujin_office_pose01_laugh.png | `067042aea46c9acbc77549e03ef7e6206283285fde747093199301a8e2516192` | `db5ff0a1068d2644d32b9dbf3e662317882e506c56c9eabffd90b9221b034cab` |
| yujin/yujin_office_pose01_neutral.png | `209af6af9bd0dab978101a5c3ee38b9c92623407827c4924b1497e343729d12a` | `03b7a1dfebdb12a87daddf5458dd3c202917c2633d5789d1f3f5949917a5974f` |
| yujin/yujin_office_pose01_pout.png | `366bb9cf6031b457cdffb440c667e00a5e22d5681d9058d2dfb32f6f4879398d` | `b3dbe76fcc769caacf3f24347d079cc8110507326ef51e72016a499047e12e99` |
| yujin/yujin_office_pose01_sad.png | `0279ca0c74120fab8eb0cc49ee0e6159eecd6dba83713a1a1bef659edd98a470` | `8251ed1a0f3868e75bfea75c893a97a94a639e78eff4980e0f401e4704c0892f` |
| yujin/yujin_office_pose01_serious.png | `7b2739b03b09694df823f755e7c81b1dd39681b89ebeb5e74bf42e91604ad90b` | `0206071b99cc5514697e4af9054211dced022fb6eb9045967cafde47b6371db5` |
| yujin/yujin_office_pose01_smile.png | `182d362d3dc3ee94f81c2e8d0779deaffcb1cb8bc663443228650ba9f7825012` | `e092423b7dc6e90f06ccb2970e4a31972ad71ea40d0b170e640db460eacb1400` |
| yujin/yujin_office_pose01_surprise.png | `84ecef903859ada8b1b384433c1b9bcd76816929556ac5e9f5b7bbfe18fabf2a` | `ddeba44b834af2df9f26b77ccf78fb86b6f87c48caac6d879f4c0cec45855672` |
| yujin/yujin_casual_pose01_blush.png | `19627adc855023aff006ddf401eca3c45aba39d496c9cafb55cd057664733fdd` | `2988fe1218db49cceef3dc95d86ba76c7a861561ea5f432a8a8503d3c3bb4e85` |
| yujin/yujin_casual_pose01_neutral.png | `c3dbe8e7f470a27bd181bde3e8249e16159d38741afc0993751b85d3e9d3dc19` | `35754c08ed62a95965843c92b9de0b362980eddd4b69caf4c041418fab1420c4` |
| yujin/yujin_casual_pose01_sad.png | `54b93dbaf3fa47b264e6c9ab01dae6f445206f5c8a9e2ecaba0ee4662163e31c` | `671bda1b6674e3c8ac795b21d6ba3dfabf014c8adc563a24fe3d840b30b9443a` |
| yujin/yujin_casual_pose01_serious.png | `8e5b576bdb979cc87959a0c831e9ef57c5f6f2c5a1fcd10904c54e327ad3fcc0` | `b6664decf78f0feac6708ac14f04f28c4a489a2bda13d2b6b6f85aac5900ce7f` |
| yujin/yujin_casual_pose01_smile.png | `f960f7e2121e158e1ec7c85260d006e15d6751f40f55efbc688686bb9b96d7da` | `e61d0b761f820975845e620b041d8d3254ecbe8c9d8fc7b01d497cc754163feb` |
| yujin/yujin_casual_pose01_surprise.png | `fa309651f1ea52400e8684810c5e244fb72f67d219c2a6c15083980badd6f418` | `b4473c02f3e8560536784daaca29ddc3d40b64d551ceb58a1e1da3e59f75587a` |
| yujin/yujin_casual_pose01_teary.png | `9935a000cfee94a76e13d40f8b037719609639677182c1f37cff51905c798574` | `5e759b3da8444b7e5b2ab126ae2f6d6557ac4909d6bb19b6d20019448730325c` |
| yujin/yujin_casual_pose02_blush.png | `dfe833062ddd8765bc2131ab235740da357ebc784753332dd498b2dff5402a75` | `cfc0b461a76bc39ed33a8933140378233db6093b0af55ec2343a57228bb830d0` |
| yujin/yujin_casual_pose02_neutral.png | `d9481877419d17c01576930d10e3594025ffa28b0c6952e86fcb48371b4aa5d0` | `7c597693d2fbe76fa0f74ba17f77562e13b990237bb20ddbfb6c0b874147a3eb` |
| yujin/yujin_casual_pose02_sad.png | `20004a94e57685a7c707443f406ea9a429d912e81cfbbf5dbe4f7b449feeb082` | `eae44bf69b53992cc6dcc05f123c0abb63e4cd340222079efef64667f9384ad7` |
| yujin/yujin_casual_pose02_serious.png | `ee8a25c0ec02a00728954bbdaaf2e3ddd2ed1977d89c0ab194155fda9e4e69ca` | `5619ba054c2b659fc75901853d4381e7e9d61d2117743a72a1feaf7cfd4befac` |
| yujin/yujin_casual_pose02_smile.png | `a841ea54e14fce3d120ea82b4ca87082a77e87287ea3b613b9efb26cebaaac37` | `1536689a7b52b33731ed01dc3f60c1f320404d5036a86c1ef0f363ca6320a581` |
| yujin/yujin_casual_pose02_surprise.png | `b2c090d367a532f022fec8682d4731854f95250bb0aba1a58c51f318a300d3ef` | `e1be915f10293adbcf76bf229db750983497dd52726b1469c0fb215c836e3388` |
| yujin/yujin_casual_pose02_teary.png | `528a6d93226531237837b87b3eafc8bf9e04b24a75cd2f453d29d261f36cbfb7` | `da92e4d8bbb463fdd03009c01c2bc397ba3f3300295216558b800535e893032b` |
| jihyun/jihyun_casual_pose02_blush.png | `ed0c031d7c16c1f93a57edbee6164ba9b57dc21e2cd2da7050c4cb1b99cd782d` | `71994e0e79d9c64ce29caf929a372dbf8c767777f2b6447affc463ee1012a11f` |
| jihyun/jihyun_casual_pose02_neutral.png | `f8ac3165db0a512eff0bc56ccede73179b3bdc19383d5e94974f10d48cbecae5` | `984ebcdfd901f3bb981bbcd77f64fea274985bb6c5628b70c7c1fd19bf6f95b7` |
| jihyun/jihyun_casual_pose02_sad.png | `7f93c313e90adea9bb577310b423e045e3f0f241b4994f4d708d1f66eb33ef42` | `a6a043959cc4fc950cd27e0d34fa4d893f8118fbcc61524e06de98f43e5b1b3b` |
| jihyun/jihyun_casual_pose02_serious.png | `282fe8a8ea89181737f06d1fb828bd6248d9c106f0db059f151d7b7ba53b8044` | `a10c64fc5cedf9b599480e8ec9cfaa88847e39bb2e45b91c5b5ee9687b8df6bd` |
| jihyun/jihyun_casual_pose02_smile.png | `066b8d34c92a3b6c0abe6a7cc44aefa1be9f0a064debf28c125e9322c6e23e75` | `9670059f867328245c9dd07e970787b3a5851d6811e20616cea0ce016da04bab` |
| jihyun/jihyun_casual_pose02_surprise.png | `7373cfa505c5cbd892814f65dcd518c9b7848a7c007211dc65459cea579b74f4` | `5e050a1deec63816d58a79a6882a3f9f04d59fe5e7324dbb89f2a7884b64a403` |
| jihyun/jihyun_casual_pose02_teary.png | `d145429881ff8d53485265e24b5749984684859c707df089fd045c61972fe7ea` | `ac6d87127141a49d97624b00309006838a9064dfb8de9e3efa7f873191ac5b5f` |
| jihyun/jihyun_home_pose02_blush.png | `992702903f094dfa958d1782d75ec581eba78cb0e161ae3a08147cbd3c1bf8dd` | `4828140fc69c3e315494d9dd2c39932bf0f22e91855639139666e8da94eb2389` |
| jihyun/jihyun_home_pose02_neutral.png | `01ae3bd4668d90e9a6558d13693ba818fc27a005c4e834ebb327d9a4d51c7f30` | `65d00ed994e2641fdddb56eab1e4379d9581619ce143e8ae345c14e0a0a3d45d` |
| jihyun/jihyun_home_pose02_sad.png | `ba8e0df9e61ca5a03a2db2dcb4deefa74f14f1679a397763676fa6135b2783ef` | `0d34134fdf988a30688db0d3c2ceb7d0e3791a128eef2bd9d63b78b2dddec30a` |
| jihyun/jihyun_home_pose02_serious.png | `8ec2e32d2e578bbb41b00eff90b411c51d32eb645839d00024dcdf816afe2bdd` | `56adc898d1ae03c23f27f0f7094f13756d22009fe31695436a6b8b64787e5d75` |
| jihyun/jihyun_home_pose02_smile.png | `75028005dfd31d40a9f6d7678fcd815915b080e8bce770379c573d6d893f883f` | `1aca2064e9ba80ea4496e723173e4c0606ecbb4208914b9e37a53dd820b43258` |
| jihyun/jihyun_home_pose02_surprise.png | `26fd9cdb48972731d29559940a22b16e26d5d8e9c392a4a676f5c9372620deda` | `72ac6571a7d3a7d58df969d74ab8c4b704dfda87785366e59db359d88d134a5f` |
| seoyun/seoyun_office_pose01_blush.png | `aea4a802ed43eb1273e3f345599026a9dcc31c0a29138528c5922e00d4f0d98a` | `56ce1af309f5f18b996c191744a5e0e475115e5c32c6492c74a2e0b52458d345` |
| seoyun/seoyun_office_pose01_laugh.png | `a7983d4ac1165a743650824bf99aa40d1433bb0db3f04de3c82024ee30955df2` | `b5fae593bc771c5138372e7475ed55ddbf06957e77f8a7b5b8ccb7b21c57b9e8` |
| seoyun/seoyun_office_pose01_neutral.png | `979588301cd0a82f53cbfde0605d7555fbd22ffb414f01772c0ebc489be7e802` | `a6540956a208f473891ec6c8fe6e22e4a57f31aa421695466a3731e672724d23` |
| seoyun/seoyun_office_pose01_pout.png | `cff9da094c9006d0c79eadaa1c597cab3beb5b36a220187872bbd73c2fffa3c3` | `b340d8031d42b673ad148c75c9a5db4c9db07e55c163698e8a1d0a8ca21e7486` |
| seoyun/seoyun_office_pose01_sad.png | `50340bd15ef5c8d6063facfc90a1aa9f9ebd04418e9356ff829153b62295ace8` | `02e2ab007c96e802900916c401b13ec5ff0c336b6b0b43152c1cc5df9dceb90a` |
| seoyun/seoyun_office_pose01_serious.png | `d9de9a504c9c9a5f9d3aea1d139db0ed6817d258c3e434b4dab6fe50154fe838` | `c268f5e8e7a309cb9a02f04dac2640f078823eef7319dc29a8742868c63474c9` |
| seoyun/seoyun_office_pose01_smile.png | `a027747966e7511cdf288e1f233e954edd313913eed1db6a98b6864a48fa3488` | `02b20432b29300721b32dc235fa0f0e3a7613c7584b8b971905febc95271a4f6` |
| seoyun/seoyun_office_pose01_surprise.png | `bf78c778b34a9d695d112a7d58a50dc8c12993f851f01077a1bd3a5d22cf31c0` | `24f24a597a44f6dfec424cfcf37d0a12578ae536cf4e402731bd8dbbe12b0f93` |
| jihyun/jihyun_casual_pose01_blush.png | `c17a9adfe76f25463130aaf6bd10435498748efafdd69c35344439f0470b0ab5` | `7071182fc9273080f2308a3c7fe11b5a1cc2a3bc6e80bb03a7e7f29e73f0d7fc` |
| jihyun/jihyun_casual_pose01_neutral.png | `229d121dbe86286fe3dd6303b322a84797620b8eb5ceb132e9130be7cecbd3bb` | `af2b7452c377d312ff8b45172e2cfc8a9dd332f1c1cff17b15b055c42f5f950f` |
| jihyun/jihyun_casual_pose01_sad.png | `964c755d9598ddc2337f602b970f776c4963a57c3e3d7ed40669dc9ad071e1f5` | `52fc4e51648da53a61b900df777ebb9a3ca28a225f3b5add69e21eef6921df3b` |
| jihyun/jihyun_casual_pose01_serious.png | `f9688e39ca41718f7957edd620e316c515e97081bab56ad9ae05c2d311b3604d` | `f67dfc9c9d5d53da3ff8d594c272d5c0d1902cc3eccf06b6007156ddadbfd594` |
| jihyun/jihyun_casual_pose01_smile.png | `986da839e572a4811ccc540137003ed771063fd201302fa565a85295251f96a5` | `04aeb82137b6bc4d85935925bf637282746446bc3efd7da995b5752623fcfba2` |
| jihyun/jihyun_casual_pose01_surprise.png | `ef911eaceed386b18eb40bb03a8bf71e2c58437ea34d36fe309f4e49a7a448b4` | `d259ca11d25c7efa27202b63cb932fe4e76d22e2b98806b6a9e1d309402b816b` |
| jihyun/jihyun_casual_pose01_teary.png | `d519fb961b000f51cee884fe80775d3d4793f518822e7932a2dda8c8ba5bd756` | `f2f9bb5865140d58e9ec3141213a5993ba9ae4503b40e1bf9df34d396a06cecb` |
| ria/ria_office_pose03_blush.png | `60dfa7f0636247c0d8e8a2ca999c6c36b259f2579a7a5dfd8ccc1b04f361debf` | `5c7655cad12b8e3a791678d1ddaedd061a6af0b46bf23503436069cdb892ee6c` |
| ria/ria_office_pose03_laugh.png | `129930064726c079b8abacd02169d6fa7e7aa7f5a8a985dee13a27d0bce73344` | `5be339855b98da4e76ce0b208c3531222d10d0c9cd78f41f0931db3d82b49a25` |
| ria/ria_office_pose03_neutral.png | `f541d48a4b2b0d7b89708f09bfeb9aa305cf8b1253ca4c5ba72730c896cff35f` | `95c0431b5c803dec8dfb2702e5354d0fc08272dd9affefa681d14815f71c3f44` |
| ria/ria_office_pose03_pout.png | `af6f9b3eeef7a6555271c0067dbf1e5d69e2cd35cfee03b16c3110f1164ade66` | `ba7ac552c8ce280ca0a8057659a64096bf1392465b405258b09e0e4638f4794a` |
| ria/ria_office_pose03_sad.png | `b8c4ef6003dc46b99afe56e427bbe37a0cac7aea55a21bdafedddf81d47e7a2a` | `3fc2fe0d1c20ea09bbec674d6cc8b4585e5fa9111a8cb869fd967921d7e88c21` |
| ria/ria_office_pose03_serious.png | `d2ad6f9f464080dd9b3dcefa89ed754543f8ff0cd853150535b6f67b240ca3a2` | `638231af4343760fbe3084bf157ebd2ea04c11b16fcfa3156f8857d149bafeeb` |
| ria/ria_office_pose03_smile.png | `2710caf11f8ee42b7656acb3db316803ec31bd95642956aa9e7a768ab76ef344` | `403313eacedd19c28869a259b96571ee505d912e97dd0913b9b36843cff392a4` |
| ria/ria_office_pose03_surprise.png | `3d4122e6f10df90d57d90b66f880eb5b3de81ea07dd7f615237ade31b934375c` | `4bef2cb480cf72d9889d624bd3704c3805d115f2d4bd6ebf39c1ac048a4ebd71` |
| seoyun/seoyun_office_pose03_blush.png | `2766a587ef27fb853f0cd2844bcce8f8bd571134eac2e3d08887ca28e984f2cb` | `b19019182910fe476337815f2e2cc29d38ff2084950b398b289770c659d361d2` |
| seoyun/seoyun_office_pose03_laugh.png | `134856fb5125d7f685883984cef42325df4fd92ab9e41dba4f5787999dc9bda3` | `7af343ee963ef9048cadd4b6a78bebf2b45b077693f25de782356f6179ecc985` |
| seoyun/seoyun_office_pose03_neutral.png | `d406242916ae098b623513fa9c829d804e744a3fb90d498ae9adef6c9416518b` | `d23e536a0137fb2d69b58974fa0f22e97ce270fdeb63982fb79cd8601148db65` |
| seoyun/seoyun_office_pose03_pout.png | `e9200c0e20fbe9013e226d82fd885b8c0a85923ef382dcae9bb92f20d300ba75` | `06fd0d87a6f351e77bd61bcb94335d6d9e5a075459fe859f2ea56a23eed53cbc` |
| seoyun/seoyun_office_pose03_sad.png | `093c7332020bfcb377ac59e4077e55e04f3016a772d8590a461a261a29d41178` | `56d95b083c139853a2344afb13907d41c37035d3270f3931e9b227f5b482620c` |
| seoyun/seoyun_office_pose03_serious.png | `2858332c30110f358d1005ce6c6e971d1cda51d3bf7ce3b4be0782a4f1710e4f` | `20f1cbc5160336f926a0706360618ff3185ea75289c9476b0125aa07abeba389` |
| seoyun/seoyun_office_pose03_smile.png | `7ed7aad6814b77e3dbfb9789dec36f3aaed079fce6cbdce6a3da97b544b30ce7` | `8f926bb86eade53b7e10c07e41356b291452b096fd963213604ecc9bb1857909` |
| seoyun/seoyun_office_pose03_surprise.png | `24a548d79409ac3e2d160b0f017ffe41a581a323209795e34b42e6061b0ded41` | `c8083f0a9361a2ee378e486405567b0dcf2fd53d2a1910164d23e87c74704f68` |
