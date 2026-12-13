# UI 디자인 병합본 회귀 결과 (2026-12-13)

## 대상
- 브랜치 `claude/loving-pascal-6z59es`. 병합 커밋 607b7be에서 `claude/ui-mockup-redesign`을 병합했다.
- 실행 사본: `git archive HEAD Source`로 꺼낸 깨끗한 사본이다(.rpyc·세이브·키 없음).
- 엔진: 공식 Ren'Py SDK 8.5.3. zip 해시는 Docs/security 기록과 일치한다.
- 세이브: RENPY_PATH_TO_SAVES를 임시 폴더로 돌렸다. 개인 세이브는 건드리지 않았다.

## 정적 검사
- `renpy.py lint`: 오류·경고 없음.
  - 대사 5,494블록, 메뉴 223개, 화면 77개.
- `check_image_assets.py`(-X utf8): 오류 0.
- 입상 238장 SPRITES.json 해시 불일치: 0. 병합이 입상 파일을 건드리지 않았다.

## 테스트 묶음 47개, 하나씩 따로 실행
- **통과 41 / 실패 6.**
- 실패 묶음과 첫 원인:

| 묶음 | 실패 테스트 | 첫 원인 |
|---|---|---|
| clear_compat_checks | 2 | 테스트 15초 시간 초과(compat_tests.rpy 2행). 예전 세이브 사본이 필요한 테스트로 보인다. 병합 전에도 같은 실패였다. |
| integrated_story_checks | 8 | `until` 15초 시간 초과(integrated_story_tests.rpy) |
| jihyun_final_checks | 15 | 호감도 기대값 불일치: `affinity["jihyun"] == 69 + …`(jihyun_final_tests.rpy:1776) |
| ria16_flow | 8 | `until` 15초 시간 초과(ria16_tests.rpy:524) |
| seoyun_checks | 22 | 호감도 기대값 불일치: `affinity["seoyun"]==69+…`(seoyun_tests.rpy:3091) |
| yujin08_checks | 12 | `until` 15초 시간 초과(yujin08_tests.rpy:17) |

- 해석(아직 확인 안 됨)
  - 시간 초과 묶음: 새 UI 화면 흐름에서 테스트가 기다리는 화면이나 버튼이 달라졌을 가능성이 있다.
  - 호감도 묶음: 병합된 대본·진행 규칙 변경으로 점수 기대값이 달라졌을 가능성이 있다.
  - 게임 버그인지 테스트가 낡은 것인지는 아직 가리지 않았다.
- audio_checks는 결과 출력 뒤 프로세스가 끝나지 않는다. 실행기가 "Status:" 출력 10초 뒤 종료시켰고, 결과는 통과다.

## 하지 않은 것
- 실패 6묶음의 원인 수정.
- 병합본으로 Windows 실행판 재빌드와 실제 화면 확인. `Windows/`는 아직 병합 전(ed24d6e) 빌드다.
- 다른 대본 브랜치 병합(`codex/test11-player-polish`, `codex/dialogue-review-patches-20261124`, `claude/bold-lamport-9a9t9b`).
  - 현재 대본과 19개 파일, README, Docs 폴더 경로에서 충돌이 난다.
