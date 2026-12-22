# 실내복·특별복 실시간 리그 후보 v001 (2026-12-22)

상태: 후보. 실제 게임에는 연결하지 않았다. 속옷 입상은 리깅 대상에서 뺐다.

| 리그 | 입상 (`sprites-rigface-v006/rig_1040x1560`) | 움직임을 가져온 기존 리그 |
|---|---|---|
| ria/home_pose01 | ria_home | casual_pose01 (`swap_body.py`, `ria-home-rig-v002`와 같은 그림) |
| ria/special_pose01 | ria_special | office_pose03 |
| jihyun/home_pose01 | jihyun_home | office_pose01 (입술에 댄 손가락 층은 뺌) |
| jihyun/special_pose01 | jihyun_special | casual_pose01 |
| yujin/home_pose01 | yujin_home | office_pose01 |
| yujin/special_pose01 | yujin_special | office_pose02 (안경 잡은 손은 맨 위 층) |
| seoyun/home_pose01 | seoyun_home | office_pose01 |
| seoyun/special_pose01 | seoyun_special | office_pose01 (선글라스는 앞머리보다 앞) |

- 얼굴·눈·입·앞머리·안경 그림은 기존 리그 파일을 그대로 쓰고, 격자만 새 머리 위치로 옮겼다(맞춤 오차 0.2~0.3px). 표정 상태는 업무복과 같은 43개다.
- 도구: `Source/tools/live_rig/fit_outfit.py`, 설정: `jobs.json`. `part`는 부위 분할 모델로 만든 지도(npy)의 경로로 바꿔 쓴다. 외부 파일은 새로 받지 않았다.
- 유진은 기존 리그와 달리 머리와 몸이 한 장이다(목 옆이 비지 않게).

## 확인한 것
- Ren'Py 8.5.3 임시 복사본에서 여덟 벌을 함께 실행: 표정 8종, 양쪽 끝 자세, 13초 동안 깜빡임 3회 이상, 머리카락 흔들림. 통과.
- 기존 시험 `rig_face_checks`의 `rig_face`, `rig_blink_and_live` 통과.
- 같은 자리의 이동량을 기존 리그와 비교: 유진 두 벌과 지현 실내복은 잰 6곳 모두 0.4px 안. 나머지는 몸·앞머리 최대 이동량이 0.3px 안.
- `check_image_assets.py`: 파일 오류 0.

## 확인하지 않은 것
- 실제 게임 장면·대사·립싱크 연결, 저장/불러오기, 웹·모바일. `live_rig_all_poses`는 리그 수를 20개로 고정해 두어서, 게임에 연결할 때 함께 고쳐야 한다.
