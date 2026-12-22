# 속옷 입상 개별 포즈 + 손·발 교정 후보 (v002 · 2026-12-22)

사용자 업로드 속옷 입상 8종에서 옷 잔흔·잔머리 파편을 제거한 뒤, 8종 전부 겹치지 않는 개별 포즈와 5손가락·5발가락 해부학으로 정리한 후보본입니다.

- 형식: `1024×1536` 투명 PNG (RGBA)
- 상태: 후보(Candidate) · `Source/game/` 및 `CharacterArt/CURRENT_ASSETS.json` 미연결
- 기술 검사: `python3 Source/tools/check_image_assets.py CharacterArt/candidates/underwear-poses-v002` — `PASS_TECHNICAL` (`errors: 0`)

## 파일 목록 및 SHA-256

| 파일 | SHA-256 |
|---|---|
| `jihyun_office_pose01_everyday.png` | `32fbd2d80a2bbb4840127c361713e461a9ab0f00189bfc0be6454ea496dc7928` |
| `jihyun_winter_pose01_everyday.png` | `7eba93fd69e03838c6a30b980e8483c0a65bdcfc8e8b9efac5fb94f51cde91bf` |
| `ria_casual_pose01_everyday.png` | `73a34d2ba6e296cb71d4127e1dbbecbb2bf8e522c0dadee2624625865304d318` |
| `ria_office_pose01_everyday.png` | `7b6b7bdf6458e87ebcaac48c5a26423c4988a1ff3c269463101d9d059e9a3995` |
| `seoyun_office_pose01_everyday.png` | `7334205e2e7efdbaa91651412c5e926a442beb0c98888b4fdb0b6794d45f1f69` |
| `seoyun_special_pose01_everyday.png` | `99d3aad59aac4f498c22b8299de95eb5df8cdcfaccd0e440c2ff6df479425f7b` |
| `yujin_office_pose01_everyday.png` | `7404f254141dc1cf69c98e6281baea934174d073fc9dac84c3031105d800525f` |
| `yujin_winter_pose01_everyday.png` | `fa2e874283e33bd33d95295bca4633a7618e37ebc26d563ca3a252540885a0bf` |

## 참고

- 네이티브 2:3 출력(`832×1248`)을 프리멀티플라이드 알파 `Lanczos` 보간 및 내부 선화 약보정으로 `1024×1536` 투명 PNG(RGBA)로 맞췄습니다.
- 최종 배포용 고해상도 마스터가 필요할 경우 로컬 ComfyUI 애니메이션 전용 업스케일러로 2K 보강 후 축소하는 것을 권장합니다.
- 한서윤 2종 발등 스타킹의 V자 명암 대비는 원본 기준 음영을 일부 유지한 상태입니다.
