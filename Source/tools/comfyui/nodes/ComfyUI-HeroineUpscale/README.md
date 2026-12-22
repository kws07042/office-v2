# 히로인 입상 선명하게 맞추기

늘려서 흐려진 투명 입상을 다시 그리지 않고 또렷하게 만드는 ComfyUI 노드 4개
(흰 바탕에 올리기 · 누끼 고치기 · 준비 · 마무리).

- 설치: 이 폴더를 `comfy-pilot/custom_nodes/ComfyUI-HeroineUpscale/`로 복사.
- 화면용: `../../workflows_sprite_upscale/입상 선명하게 맞추기.json` (생성기 `../../build_sprite_upscale_workflow.py`)
- 여러 장: `../../upscale_sprites.py` (127.0.0.1:8188의 로컬 ComfyUI에만 접속)
- 쓰는 모델(이미 설치돼 있던 것, 새로 받은 것 없음):
  - `RealESRGAN_x4plus_anime_6B.pth` SHA-256 `f872d837d3c90ed2e05227bed711af5671a6fd1c9f7d7e91c911a61f155e99da`
  - `toonout_anime.safetensors` (누끼)
- 네트워크 접속·파일 쓰기 없음.
