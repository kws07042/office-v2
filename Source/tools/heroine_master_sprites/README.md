# 히로인 마스터 그림체 입상 도구 (서윤 업무복 v002에 사용)

로컬 ComfyUI(127.0.0.1:8188, "ComfyUI 히로인" = Anima Turbo 1.1 환경)에만 접속한다. 결과는 지정한 폴더에만 쓰고 기존 파일은 덮어쓰지 않는다(있으면 건너뜀).
ComfyUI 실행 파이썬(`VNCCS33/python/python.exe -s`)으로 돌린다. 필요: Pillow, numpy, opencv, onnxruntime(DWPose).

핵심 생각: 다른 그림을 마스터 그림체로 "바꾸지" 않고, **마스터 픽셀에서 출발해 필요한 부분만** 다시 그린다.
(제미나이 그림 전체 img2img는 denoise 0.10에서도 귀걸이가 생기고 매력점이 사라져 실패했다 — `gemini-office-1k-v001/seoyun/comfy_v002/` 기록.)

| 파일 | 하는 일 |
|---|---|
| `anima_face_inpaint.py` | 공통: ComfyUI 업로드·실행, Anima 인페인트 워크플로(LLLite inpainting + 노이즈 마스크 + 마스터 IP-Adapter 0.4) |
| `protect_face_lib.py` | DWPose(로컬 onnx) 기준점. 경로는 `DWPOSE_ONNX` 환경변수로 바꿀 수 있다 |
| `pose_swap.py` | 머리끝·발끝으로 맞춘 다른 포즈 그림의 팔·몸통만 마스터 위에 붙이고 그 영역만 다시 그림(lineart 0.85, IPA 0.5, denoise 0.40). `--protect`로 사원증 등은 붙인 픽셀 유지 |
| `expr_set.py` | 눈(꼬리까지)·입(blush는 뺨) 마스크로 표정 7종 × 시드 3개, denoise 0.85, 매력점 원본 복원 |
| `expr_custom.py` | 표정 하나를 프롬프트·denoise·마스크(눈+입 / 입만)를 바꿔 여러 안으로 |
| `unify_faces.py` | 기준 포즈(pose02) 얼굴을 다른 포즈에 복사, 손가락·펜 끝은 각 포즈 원본으로 |
| `to_game_pose.py` | 1024×1536 게임 규격(머리끝 44·발끝 1509, 마스터 상자 기준으로 모든 포즈 같은 변환), premultiplied Lanczos, 측정값·sha256 기록 |

마스크·매력점 좌표(눈 `(916,288,1032,392)`·`(1048,290,1162,392)`, 입 `(990,421,1088,486)`, 매력점 `(1130,399)`)는
서윤 마스터 2048×3072(`heroine-masters-v001/final_2048x3072/seoyun_office_pose01_neutral_v001.png`)의 머리 위치 기준이다.
DWPose 얼굴 기준점이 이 마스터에서 위로 어긋나 손으로 정했다. 다른 히로인·다른 머리 위치에는 다시 정해야 한다.
