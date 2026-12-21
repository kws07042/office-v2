# 히로인 옷 영역 자동 마스크 (부위 분할)

게임 입상(1024×1536 투명 PNG)에서 옷·구두·사원증·가방 영역을 자동으로 찾는 ComfyUI 노드.
속옷 입상 워크플로(`../../workflows_underwear/`, 생성기 `../../build_underwear_workflow.py`)에서 쓴다.

- 설치: 이 폴더(`l2d_parser/` 포함)를 `comfy-pilot/custom_nodes/ComfyUI-HeroineClothesMask/`로 복사.
- 출력: `inpaint`(다시 그릴 곳), `blend`(합성 세기, 옷 바깥 edge-8px 까지 1), `clothes`(옷만).
- 머리카락·얼굴·목·안경·머리 장식·손(맨팔 포함)은 원본 그대로 남는다. 발목 아래(신발)는 모두 다시 그린다.
- 조절값: `skin_tol`(손 피부색 범위), `hair_edge`(머리카락 경계를 색으로 다듬는 폭), `edge`(옷 바깥 새로 칠할 폭).

## 동작
1. See-through 부위 분할 모델로 19부위(머리카락·얼굴·목·상의·손/팔·하의·스타킹·신발·소품 등)를 나눈다.
   머리카락·얼굴·눈·귀·코·입·목·안경·머리 장식은 남길 것, 나머지는 옷 후보.
2. 머리카락 경계 ±4px는 바로 옆 머리색과 옷 색 중 어느 쪽에 가까운지로 다듬는다(가는 머리 가닥 보호).
3. 손: 분할 모델의 손/팔 영역 중 살색(얼굴 + 그늘진 목 색) 덩어리 ∪ 손목·손가락 점(DWPose)에 닿는 SAM 살색 조각.
   크림색 카디건·분홍 후드처럼 살색과 가까운 옷 소매는 덩어리 전체가 옷 색보다 확실히 살 쪽일 때만 손으로 본다.
4. 옷 = 몸 − 남길 것 − 손. 발목 아래는 항상 옷. 옷 속 작은 빈 조각은 옷으로 흡수한다.
5. `blend`·`inpaint`는 남길 것(머리카락 등)을 빼고 만든다 → 합성 번짐이 머리카락을 자르지 않는다.

## 시험 범위 (2026-12-21)
- 마스크: 무표정 입상 36장(4명 × 9벌·포즈) 전체를 겹쳐 보기로 확인.
- 끝까지 실행(속옷 생성·누끼): 작업 보고 참고.
- 알려진 약점
  - 주머니에 넣은 손·코트 속 손은 옷으로 보고 다시 그린다.
  - 서윤 사복2(크림색 카디건 위에 팔짱 낀 손)처럼 살색과 아주 가까운 옷 위의 손은 일부를 놓쳐 다시 그린다.
  - 반바지·맨다리는 분할 모델이 다리(스타킹 부위)로 보아 다시 그린다. 속옷 입상도 맨다리라 결과에는 큰 차이가 없다.
  - 손에 든 가방은 옷과 함께 지운다.

## 모델·코드 출처
| 항목 | 경로 | 출처 | 크기 | SHA-256 | 라이선스 |
|---|---|---|---|---|---|
| See-through 부위 분할 (l2d_sam_iter2, SAM-HQ ViT-H 미세조정) | `models/sams/l2d_sam_iter2/checkpoint-18000.pt` | https://huggingface.co/24yearsold/l2d_sam_iter2 (공식, LFS oid 일치) | 1,294,766,917 B | `dda82b916f6c340bc5a6c3a077ff1214f9906906abe3707b1076d55b508f253f` | Apache-2.0 (lkeab/hq-sam Apache-2.0 기반) |
| 부위 분할 실행 코드 | `./l2d_parser/` | https://github.com/shitagaki-lab/see-through 커밋 `fc4440db7c076518e313f378e28b1504e9886a95` 의 `common/modules` 일부 | — | — | Apache-2.0 (`l2d_parser/LICENSE`) |
| SAM ViT-B (segment-anything 1.0) | `models/sams/sam_vit_b_01ec64.pth` | https://dl.fbaipublicfiles.com/segment_anything/sam_vit_b_01ec64.pth (Meta 공식) | 375,042,383 B | `ec2df62732614e57411cdcf32a23ffdf28910380d03139ee0f4fcbe91eb8c912` | Apache-2.0 |
| DWPose 133점 | `models/pose_estimation/dw-ll_ucoco_384.onnx` | 기존 설치분 (ComfyUI-HeroineSprite와 공용) | — | — | 기존 기록 따름 |

### 받은 파일 안전 점검 (2026-12-21)
- 부위 분할 모델: 실행하지 않는 pickle 구조 검사 결과 불러오는 객체가 `collections.OrderedDict`, `torch._utils._rebuild_tensor_v2`, `torch.BFloat16Storage`뿐(텐서만 있음).
  Windows Defender 검사 "위협 없음". `torch.load(..., weights_only=True)`로만 연다. 키 불일치 0.
- 실행 코드: 실행 전에 읽어서 확인. 네트워크·파일 쓰기·외부 명령 호출 없음.
  원본에서 바꾼 점 — `torch.load`에 `weights_only=True` 추가, 유틸 함수 2개를 `_tensor_utils.py`로 옮김, 패키지 `__init__` 추가. 쓰지 않는 TinyViT 등은 복사하지 않음.
  Windows Defender 검사 "위협 없음".
- SAM ViT-B: MD5 `01ec64d29a2fca3f0661936605ae66f8`가 파일 이름 끝 `01ec64`와 일치. `weights_only=True`로만 연다.
- 모델 카드에는 학습 데이터 출처가 Live2D 모델이라는 것 외에 적혀 있지 않다.
- 옷 전용 분할 모델(SegFormer clothes 계열)은 NVlabs 비상업 라이선스라서 쓰지 않는다.
