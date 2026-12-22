# 속옷 v2 포즈 기반 특별복(R12 데이트) · 실내복(집옷) 후보 (v001 · 2026-12-22)

`underwear-poses-v002`의 개별 포즈와 그림체를 유지하면서 저장소의 현행 특별복(R12 데이트 옷 4종)·실내복(집옷 4종) 디자인을 적용한 후보본입니다.

- 형식: `1024×1536` 투명 PNG (RGBA)
- 상태: 후보(Candidate) · `Source/game/` 및 `CharacterArt/CURRENT_ASSETS.json` 미연결
- 기술 검사: `python3 Source/tools/check_image_assets.py CharacterArt/candidates/outfits-v2pose-v001` — `PASS_TECHNICAL` (`errors: 0`)

## 파일 목록 및 SHA-256

| 파일 | SHA-256 |
|---|---|
| `jihyun_home_pose01_neutral.png` | `e4f031a0e27d0bcfad7a72a497b91caa63618d1103f943afe29c8bddee72ca77` |
| `jihyun_special_pose01_neutral.png` | `ceeed4d1f1eb1c266df8f0fc6191eaaa858448cf32cb691107b656984fb19b64` |
| `ria_home_pose01_neutral.png` | `6bf4c3099f661449185a19695a5d6eb9924ef18ecf099e2ad31fcffeff1be3d2` |
| `ria_special_pose01_neutral.png` | `88cff3811336283443703e3ba782c68a02b710ab7aed9d9440fdd3d1a4291de8` |
| `seoyun_home_pose01_neutral.png` | `c40cac9c495ee11f5a44f8906ac6dc2ce867b3e17f2e354b0d5aed54085fef6b` |
| `seoyun_special_pose01_neutral.png` | `5106a73385f1e591f1ef963bd5d24c25651547235c9b9d1a555758f710d1a58a` |
| `yujin_home_pose01_neutral.png` | `4f67fe7ba5fab2c7c5ec8999256fa574d2d9d377a61c3ff7120fc963ba0fbb57` |
| `yujin_special_pose01_neutral.png` | `ab7d0adc42717734e6ba6195bddcc1660d4a332fa8e3f09e20558a1d55f66dc1` |

## 참고

- 의상 디자인 기준: `CharacterArt/candidates/*-v2-outfits-v001/final_1024/`의 각 히로인 `special`·`home` 입상.
- 포즈 기준: 각 히로인의 `underwear-poses-v002` 2개 포즈를 특별복 1종과 실내복 1종에 겹치지 않게 배정했습니다.
- 네이티브 2:3 출력(`832×1248`)을 프리멀티플라이드 알파 `Lanczos` 보간 및 내부 선화 약보정으로 `1024×1536` 투명 PNG(RGBA)로 맞췄습니다.
