# 제미나이 앱 1K 서윤 업무복 16장 (ComfyUI 마스터 그림체 다듬기 입력)

- `green/`: 제미나이 앱 원본 848×1264, 초록 배경 (2026-11-28 사용자 업로드)
- `comfy_input/`: 초록 배경을 빼서 투명 PNG로 만들고 1.5배(1272×1896, Lanczos)로 키운 것. 파일 이름 `..._v001.png`
- 다음 단계: 사용자 PC ComfyUI에서 `Source/tools/comfy_sprite_style.py`로 돌린다.
  - 마스터 IP-Adapter, lineart ControlNet, denoise 0.35~0.4
  - 얼굴만 한 번 더 다듬기(FaceDetailer, denoise 0.3)
  - 먼저 포즈별 neutral 3장으로 시험하고, `gemini-office-2k-v001` 결과와 비교한 뒤 정한다.

## 2026-11-29 결과

- 이 1K 입력 전체를 ComfyUI(Anima)로 다듬는 방식은 실패했다. denoise 0.10~0.35 모두 귀걸이가 생기고 매력점이 사라지거나 옮겨 갔고, 0.20 이상에서는 펜이 손가락으로 바뀌었다. 기록은 로컬 `comfy_v002/`(커밋 안 함).
- 대신 마스터 픽셀에서 출발하는 방식으로 만든 [`seoyun-office-master-v002`](../../seoyun-office-master-v002/README.md)를 게임에 연결했다.
