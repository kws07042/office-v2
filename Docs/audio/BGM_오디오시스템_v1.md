# BGM 오디오 시스템·후처리 파이프라인 v1

작성 2026-12-07 · Ren'Py 8.5.3 · 음악 방향은 [BGM_음악디자인_v1.md](BGM_음악디자인_v1.md)

## 1. 변경 요약과 이유

| 파일 | 변경 | 이유 |
|---|---|---|
| `Source/game/silk_audio.rpy` | 곡 ID 목록, 정식 곡→임시곡 대체, 장면·장소 지정, 우선순위 계산, 환경음 채널, 반복 시작 지점, OST 감상용 MusicRoom 추가. 기존 장소 분위기 규칙·효과음·설정값은 유지 | 장면별 곡 지정과 정식 BGM 교체를 대본 수정 없이 하기 위해 |
| `Source/game/audio_tests.rpy` (새 파일) | 엔진 시험 4건 | 대체·지정·반복 지점·저장/불러오기 동작 확인. `*_tests.rpyc`는 배포에서 제외됨 |
| `Source/tools/audio_pipeline.py` (새 파일) | 검사·후처리·인코딩 도구 | 원본 보존, 무손실 중간본, 한 번만 손실 인코딩 |
| `Source/tools/make_motif_midi.py` (새 파일) | 모티프 참고 MIDI 생성 | 작곡·후보 비교 기준 |
| `Source/tests/test_audio_pipeline.py` (새 파일) | 파이프라인 순수 함수 시험 5건 | 반복 지점 탐색·크로스페이드·무음·클리핑 계산 |
| `AudioAssets/` (새 폴더) | 원본·후보·승인·프롬프트·MIDI·라이선스·매니페스트 | 게임 폴더(`Source/game`) 밖에 두어 배포물에 포함되지 않게 |

대본(.rpy의 장면 본문), 이미지, UI, 기존 임시곡·효과음 파일은 바꾸지 않았다.

**동작 변화:** 정식 곡 파일이 하나도 없는 지금은 이전과 같은 임시곡이 같은 장면에서 재생된다. 회식(`nightout`)·아침 출근(`morning`)이 새 분위기로 분리됐지만, 정식 곡이 없으면 각각 이전과 같은 `night.ogg`·원래 분위기의 임시곡을 쓴다. 관계 종료 결말도 정식 `ending_closed`가 없으면 이전처럼 `ending.ogg`다.

## 2. Ren'Py 오디오 시스템

### 2.1 폴더와 파일 이름
```
Source/game/audio/
├── bgm/
│   ├── title.ogg … ending.ogg     기존 합성 임시곡(대체곡). 정식 곡이 다 들어오면 삭제 검토
│   ├── main/      bgm_main_title.ogg
│   ├── heroines/  bgm_theme_ria.ogg, bgm_theme_jihyun.ogg, bgm_theme_yujin.ogg, bgm_theme_seoyun.ogg
│   ├── daily/     bgm_morning, bgm_office_work, bgm_lunch_cafe, bgm_after_work, bgm_night_out, bgm_late_night, bgm_home, bgm_comedy
│   ├── romance/   bgm_date, bgm_heartbeat, bgm_confession, bgm_intimate
│   ├── drama/     bgm_serious_talk, bgm_conflict, bgm_pitch_tension
│   └── ending/    bgm_christmas, bgm_epilogue, bgm_ending_closed, bgm_credits
├── ambience/      <이름>.ogg  (아직 없음)
└── sfx/           기존 효과음 8종
```
정식 곡 폴더는 아직 만들지 않았다(빈 폴더를 저장소에 두지 않기 위해). `audio_pipeline.py encode`가 필요할 때 만든다.

### 2.2 채널
| 채널 | 용도 | 음량 막대 |
|---|---|---|
| `music` | BGM (반복) | 배경 음악 |
| `ambience` (새로 등록) | 빗소리·사무실 웅성임 등 환경음(반복) | 효과음 |
| `audio` | 효과음(기존 `silk_sfx`) | 효과음 |

음성은 기존 설정대로 꺼져 있다(`config.has_voice = False`). 핵심 장면 음성이 들어오면 `voice` 채널과 함께 Ren'Py의 `config.emphasize_audio_channels`(음성 중 BGM 낮추기)를 검토한다.

### 2.3 곡이 정해지는 순서
매 상호작용 시작 때(`config.start_interact_callbacks`) 아래 순서로 첫 번째로 **재생 가능한 파일이 있는** 곡을 고른다.
1. 성인 이벤트 본장면 컷 표시 중(`event_cut_active`) → `intimate`
2. 대본의 `$ bgm("id")` → 그 곡 / `$ bgm("silence")` → 2초 페이드아웃 후 정적
3. `BGM_LOCATION_CUES[location]` (정확한 장소 문자열)
4. `BGM_SCENE_CUES` (장면 라벨에 들어갈 때 `config.label_callbacks`가 기록)
5. 엔딩 상태 → `epilogue` / `ending_closed`
6. 장소 분위기 → 정식 곡, 없으면 기존 임시곡. 메시지·연락 장면은 지금 곡 유지

이미 같은 곡이 재생 중이면 다시 시작하지 않는다. 다른 곡으로 바뀔 때는 1.5초 페이드아웃·2.0초 페이드인(기존 값 유지).

### 2.4 대본에서 쓰는 법
```renpy
$ bgm("comedy")        # 이 장면이 끝날 때(다음 장면 라벨)까지 코믹 곡
$ bgm("silence")       # 배경음을 멈춤
$ bgm_auto()           # 지정 해제 → 장소 분위기로
$ amb("rain_cafe")     # 환경음 audio/ambience/rain_cafe.ogg (없으면 무시)
$ amb(None)            # 환경음 끄기
```
- 개발 모드(`config.developer`)에서 없는 ID를 쓰면 오류를 내서 오타를 바로 잡는다. 배포판에서는 무시한다.
- 장면 경계: `ria_r13`, `c05`, `jihyun_o02`처럼 `BGM_SCENE_RE`에 맞는 라벨에 들어가면 대본 지정·장면 지정이 새 장면 값으로 바뀐다.

### 2.5 반복 시작 지점(인트로를 반복에서 빼기)
`BGM_TRACKS`의 마지막 값에 초를 넣으면 `<loop 12.345>audio/bgm/...ogg` 형태로 재생되어, 처음에는 인트로부터, 반복 때는 그 지점부터 재생된다. 값은 `audio_pipeline.py prepare --loop`가 돌려준 `loop_start_s`를 청취 확인 후 옮겨 적는다(매니페스트 `loop_start_s` 열과 같은 값).

### 2.6 메인 메뉴·크레딧
- `config.main_menu_music`는 정식 `main_title`이 있으면 그것, 없으면 기존 `title.ogg`.
- 크레딧 곡(`credits`)은 목록에만 있다. 현재 크레딧 화면은 타이틀 메뉴에서 27.5초 동안 열리는 메뉴 화면이라, 곡을 연결하면 메뉴를 닫을 때 타이틀 곡 복귀 처리를 따로 검증해야 한다. 정식 곡이 생긴 뒤 연결한다(미구현).

### 2.7 저장·불러오기·되돌리기
- 지정 상태는 `bgm_cue`, `bgm_cue_manual`, `bgm_ambience` 저장 변수에 있다(기존 세이브에는 `default`로 None이 채워짐).
- 곡은 매 상호작용마다 다시 계산하므로 불러오기·되돌리기 뒤에도 그 시점의 곡으로 맞춰진다. 엔진 시험에서 저장 → 메인 메뉴 → 불러오기 뒤 지정 곡이 다시 재생되는 것을 확인했다(2.9).

### 2.8 OST 감상 모드(확장 준비)
`bgm_room`(Ren'Py `MusicRoom`)에 정식 곡 파일이 있는 곡만 `BGM_TRACKS` 순서로 등록한다. 게임에서 한 번 재생된 곡만 열린다(`renpy.seen_audio`, 반복 지점 접두어와 무관). 감상 화면은 아직 없다. 기획서 14절에 따라 곡명·관련 인물·확인한 장면만 보여 주는 화면을 갤러리 옆에 만들면 된다.

### 2.9 검증 기록 (2026-12-07, 이 작업에서 실제 실행)
- SDK: 공식 `https://www.renpy.org/dl/8.5.3/renpy-8.5.3-sdk.tar.bz2`, SHA-256 `eb0a9be7…a4b45` — 저장소 기록값과 일치. Linux 컨테이너, `xvfb-run`, 임시 저장 폴더.
- `renpy.sh Source lint --error-code` → 종료 코드 0, 오류 보고 없음.
- `SDL_AUDIODRIVER=dummy renpy.sh Source test audio_checks` → 4건 통과, 단언 29개 통과.
  - `mood_rules`: 분위기 규칙, ID 표 무결성, 장면/장소 지정 ID 유효성, 메인 메뉴 곡.
  - `legacy_fallback_without_new_files`: 사무실→카페→메시지(유지)→아침 출근(임시곡은 evening 유지)→회식(night) 실제 재생 파일.
  - `new_files_cues_and_loop_points`: 정식 곡이 있는 상황을 `BgmProbe.files`로 흉내 내어 정식 곡 우선, 아침 출근 곡, `<loop>` 재생 이름, 장면 지정, `bgm("silence")` 정지, `bgm_auto()` 복귀 확인.
  - `save_load_resync`: 지정 곡 재생 중 저장 → 메인 메뉴 → 불러오기 → 같은 곡.
- 기존 `silk_ui_checks` → 7건 통과, 단언 12개 통과(설정 화면 등 UI 회귀).
- 처음 실행에서는 컨테이너에 오디오 장치가 없어 재생 자체가 되지 않아 3건이 실패했다. `SDL_AUDIODRIVER=dummy`로 다시 실행했고, 이어서 페이드 시간보다 짧은 대기(0.3초) 때문에 2건이 실패해 대기를 2초로 늘렸다. 시스템 코드는 그 사이 바꾸지 않았다.
- 테스트 명령은 결과 요약을 출력한 뒤에도 엔진 프로세스가 바로 끝나지 않아 `timeout`으로 종료됐다(종료 코드 124). 결과 요약은 그 전에 기록됐다.
- **실행하지 않은 것:** 다른 기존 시험 묶음(루트 전체 흐름 등), Windows 실행, 실제 스피커 청취, 실제 Lyria 음원, 새 배포 빌드. 정식 곡은 기존 임시곡 파일로 흉내만 냈다.

## 3. 후처리 파이프라인

### 3.1 흐름
```
Gemini/Lyria 결과 ──저장──▶ AudioAssets/originals/<id>_<날짜>_<번호>_<원래이름>   (읽기 전용 취급)
                              │ inspect (기술 검사·반복 지점 후보)
                              ▼
                 prepare ──▶ AudioAssets/candidates/<id>_cand.wav + .json 처리 기록   (무손실)
                              │ 사람이 듣고 승인
                              ▼
                 복사   ──▶ AudioAssets/approved/<id>.wav
                              │ encode (선형 이득 1회 + Vorbis 1회)
                              ▼
                 Source/game/audio/bgm/<분류>/bgm_<id>.ogg
```
- `candidates/*.wav`는 다시 만들 수 있어 저장소에 넣지 않는다(`AudioAssets/.gitignore`). 처리 기록 JSON은 남긴다.
- 원본이 이미 MP3여도 그대로 보관하고, 중간 단계는 WAV로만 다룬다. 게임 OGG는 승인 WAV에서 한 번만 만든다.

### 3.2 명령 (저장소 루트에서)
```bash
python3 -I Source/tools/audio_pipeline.py inspect AudioAssets/originals/main_title_20261208_01_xxx.wav
```
길이·형식·통합 LUFS·LRA·트루피크·RMS·앞뒤 무음·클리핑 표본·DC 오프셋·반복 지점 후보 5개(시작, 끝, 유사도)를 JSON으로 출력한다.

```bash
python3 -I Source/tools/audio_pipeline.py prepare main_title AudioAssets/originals/main_title_20261208_01_xxx.wav --trim --loop 8.21 128.40 --xfade 1.5
```
원본 위치가 `AudioAssets/originals/` 밖이면 거부한다. 반복 구간 끝 뒤의 소리를 구간 시작에 등전력 크로스페이드로 겹쳐, 끝→시작 이음매에서 원래 이어지던 소리가 들리게 한다. 반복하지 않는 곡은 `--fade-out 4`.

```bash
python3 -I Source/tools/audio_pipeline.py encode main_title
```
`approved/main_title.wav`를 매니페스트의 `target_lufs`로 선형 이득 보정(트루피크 −1 dBTP 초과 시 이득을 낮춤)하고 OGG q5로 게임 경로에 쓴다. 라이선스가 `cleared`가 아니면 경고한다.

```bash
python3 -I Source/tools/audio_pipeline.py report
```
24곡의 원본/후보/승인/게임 파일 유무와 라이선스 상태 표.

### 3.3 검증 기록
- `python3 -I -m unittest discover -s Source/tests -p 'test_audio_pipeline.py' -v` → 5건 통과(합성 신호: 무음·트림, 클리핑 구간, 8초 반복 악구의 반복 길이 탐색, 크로스페이드 경계 연속성, 페이드아웃).
- `inspect`를 기존 임시곡 `title.ogg`에 실행해 동작 확인(−20.8 LUFS, 트루피크 −9.9 dBTP, 클리핑 0). 기존 임시곡 8개 측정값: −20.1~−20.9 LUFS.
- `prepare`→`encode` 연결 확인: 기존 임시곡 `title.ogg`를 임시로 `originals/`에 복사해 `prepare --trim --loop 4.087 34.087 --xfade 1.0` → `approved/` 복사 → `encode`를 실행했다. 결과 OGG는 34.09초, −20.8 → −19.0 LUFS(+1.8 dB), 트루피크 −8.2 dBTP, 클리핑 0, 362 KB였고 라이선스 미확인 경고가 출력됐다. 확인 뒤 이때 만든 파일(원본 복사본·후보·승인본·게임 OGG)은 모두 지웠다. `report`도 실행했다.
- 실제 Lyria 음원(길이·형식·인트로 구조가 다른 파일)으로는 아직 실행하지 않았다.
- 반복 지점 후보는 크로마(12음 에너지)+음량 유사도로 계산한 값이다. 실제 음악에서의 정확도는 미검증이며 반드시 귀로 확인한다.

## 4. 배포 관련
- `AudioAssets/`는 `Source/` 밖이라 Ren'Py 빌드에 들어가지 않는다. `Source/tools/**`, `*_tests.rpyc`도 기존 `options.rpy` 규칙으로 제외된다.
- 기존 임시곡 8개는 계속 배포물에 들어간다. 정식 곡이 모두 들어오면 대체 경로(`SILK_BGM`)와 함께 삭제를 검토한다.
- 새 Windows 빌드는 만들지 않았다.

## 추가 기록 — 1차 생성본 임시 연결 (2026-12-07)

**입수:** 사용자가 Gemini 앱으로 생성한 23곡 + 이전 버전 4개(AAC m4a). 원본은 GitHub 비공개 초안 릴리스 `bgm-raw-01`에 보관하고 저장소에는 넣지 않는다(`AudioAssets/.gitignore`). 파일별 sha256·처리 내용은 `AudioAssets/licenses/generation_log.csv`.
- 버전이 둘인 곡(main_title, theme_jihyun, theme_yujin, late_night)은 사용자 지시대로 개선판(`_02`)을 썼다.
- `intimate`는 생성본이 없다. 그 장면에서는 이전 곡이 이어진다.

**처리:** `audio_pipeline.py prepare --trim --loop START END --xfade 1.5` → `approved/` → `encode`(곡별 목표 LUFS, vorbis q5). credits는 반복 없이 앞 무음만 잘랐다.
- 원본이 모두 약 −11~−13 LUFS·피크 0 dBTP 근처로 크게 마스터링돼 있어 −5.8~−11.0 dB 낮췄다. 결과는 목표치(−18~−22 LUFS)와 같고 트루피크는 −4 dBTP 이하.
- 반복 구간은 자동 후보 가운데 점수 차 0.06 이내에서 가장 긴 것을 골랐다. **귀로 확인하지 않았다.** 짧게 잡힌 곡(night_out 37초, theme_jihyun 34초 등)은 원곡 뒷부분이 반복에서 빠진다.
- 원본이 이미 손실 압축(AAC)이라 OGG 변환은 두 번째 손실 압축이다.
- `BGM_TRACKS`의 반복 시작 값과 매니페스트 `loop_start_s`를 처리 결과로 채웠고, 매니페스트 상태는 `provisional`이다. 라이선스는 여전히 `unverified`라 출시 승인 상태가 아니다.

**발견·수정한 버그:** 불러오기 직후 메인 메뉴 곡이 장면 곡을 덮는 문제. 메뉴로 나갈 때 장면 곡이 페이드아웃되는 동안 메인 메뉴 곡이 대기열에 들어가는데, 불러오기 직후 `get_playing()`이 아직 페이드아웃 중인 장면 곡을 돌려줘 "이미 재생 중"으로 판단했다. `silk_audio_check()`가 `renpy.music.get_loop()`(대기 중인 반복 곡)도 확인해, 대기열이 다른 곡이면 다시 재생하도록 고쳤다. 예전에는 메인 메뉴 곡과 검사용 곡이 같은 파일(title.ogg)이어서 드러나지 않았다.

**검사 변경:** `audio_tests.rpy`
- 임시곡 대체 검사는 `BgmProbe.files = {}`로 "정식 곡 없음"을 흉내 낸다.
- 반복 지점이 붙은 곡은 접두어를 뗀 경로(`audio_file()`)로 비교한다.
- 불러오기 뒤 대기를 2.5초로 늘렸다.
- `after testcase`에서 흉내 표·반복 지점 표를 원래대로 돌린다.
- 실제 파일 검사 2건을 추가했다: `real_files_present`, `real_files_scene_flow`.

**실행 결과(공식 SDK 8.5.3, Linux, xvfb, SDL_AUDIODRIVER=dummy):**
- lint: 종료 코드 0.
- `audio_checks`: 6건·단언 37개 통과. 수정 전에는 불러오기 검사가 실패했다.
- `silk_ui_checks`: 스크린샷 6건 불일치. 곡 파일을 치운 상태에서도 같은 6건이 불일치했으므로 이번 변경과는 무관하다. 기준 이미지는 저장소에 없는 로컬 파일로, 같은 날 앞선 실행이 시각 표시까지 포함해 만든 것이다. 이 검사의 화면 회귀 여부는 확인하지 못했다.
- 실행하지 않은 것: 실제 청취, 루프 이음매 청취, Windows 실행, 배포 빌드.
