# GUI 에셋 v2 출처·검수 기록 (`Source/game/gui/custom/v2/`)

## B 묶음 · 퀵메뉴 아이콘 13종 (2026-12-08)

- **요청:** 사용자 지시("제미나이 API로 너가 직접 B 묶음 뽑아줘"). 요청서는 `Docs/gemini-gui-assets-v001.md`의 B 묶음이에요.
- **생성:** Google Gemini API, 모델 `gemini-3-pro-image`, 1:1, imageSize 2K(받은 파일 2048×2048 JPEG).
- **외부로 보낸 것:** 아래 프롬프트 글자, 그리고 같은 세션에서 먼저 생성한 `icon_rollback`(스타일 기준용)뿐이에요. 저장소의 원본 시트·게임 에셋은 보내지 않았어요.
- **누끼·크기:** `Source/tools/gui_chroma_key.py` → 256×256 RGBA PNG.
  - 초록 우세도로 투명도를 재고, 전경색 역산과 초록 번짐 제거를 한 뒤 원을 가운데로 정사각 크롭하고 미리 곱한 알파로 축소했어요.
- **안 읽음 아이콘:** `icon_phone_unread.png`는 생성본(휴대폰 모양이 읽음 그림과 달랐음)을 쓰지 않았어요. 대신 `icon_phone_read.png`에 알림 점(분홍 #E46A7B + 차콜 테)을 1시 방향 테두리에 코드로 얹어 만들었어요. 두 상태는 점 하나만 달라요.
- **게임 연결:** `custom_gui.rpy`의 `gx()`가 `v2/` → `clean/` → 원본 순서로 찾아요. 원본 `gui/custom/icon_*.png`는 그대로 두었어요.

### 프롬프트(공통 부분, 아이콘마다 SYMBOL만 바꿈)

```text
Create ONE square icon image for a Korean visual novel's quick menu.

STYLE (strict): a white circular button with a thin gray (#3B3F48) ring and a very subtle soft inner shade near the bottom edge of the circle. Inside the circle, ONE bold, simple symbol filled with soft pink (#E46A7B) and outlined with a thin dark charcoal (#2B2F38) line, centered, occupying about 46% of the circle's diameter. Clean flat vector look, smooth anti-aliased edges, modern minimal UI kit.

FORMAT (strict):
- Square 1:1. The circle fills about 86% of the canvas, perfectly centered, with about 7% empty margin on every side. Never crop the circle.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the icon.
- No drop shadow outside the circle.
- NO text, no letters, no numbers, no labels, no watermark anywhere.
- The symbol must stay readable when shrunk to 52 pixels: thick strokes, no tiny details.

SYMBOL: {SYMBOL}
```

`icon_rollback` 다음의 아이콘에는 아래 문장을 붙이고 `icon_rollback` 생성본을 함께 보냈어요.

```text
STYLE REFERENCE: The attached image is icon #1 of the same set. Match it EXACTLY: same circle size and position, same ring thickness and color, same inner shade, same pink fill, same charcoal outline weight, same symbol size relative to the circle. Only the symbol changes.
```

### 파일별 기록

| 파일 | 기호(SYMBOL) | 생성 원본 SHA-256 (JPEG, 저장소에 넣지 않음) | 결과 SHA-256 (PNG) |
|---|---|---|---|
| icon_rollback.png | curved arrow back (undo) | e55fbce811d3571e4e9e914667cd94a791169cb625f93015e9c07e83c173e3ad | 67b97c038c1144edc8882db7f2d605a156178b27a43aef6fb80dbec4e5c5c52a |
| icon_log.png | speech bubble, three lines | 540ce033c7fdb2c284a92032fcbb01389c9eebb3dc05730af0844206034afc05 | a4ce77f6c4c6ac48d6ef730d77bb192a6f721a60b3f01457f109d36dad9f9da5 |
| icon_auto.png | play triangle in circular arrow | bc8e037b8557db3a21332168c1d8943e42c69caa176b7b69e8831df0b6504cb9 | 1509223eee22044ed19dae27f19f2f83f70a2b4b14f9f4de6d9cba3368db9921 |
| icon_skip.png | double right triangles | b39b7a08630c5ed6708ffee5647eda507e1c3cd7f3aeaeb02723947e32fda36d | b342f2773624c69a86e3bbcfe57c98cd0cbf33475505970b6f92616757fc7000 |
| icon_save.png | floppy disk | 930653eeb77677e5a1eb1b2835321205d9dbbeaa481b18bbdd968b719c9667b3 | a7c1bd5de5a8381023d2bf826ea415422e51ad69e2808ea63e6e676fa41478c7 |
| icon_load.png | open folder | 7763d287504af42b13a9d9fe076f87ddb866b73c04dcc5df27edce2b772ed686 | df1859cd6a61546ae5a41a526c47f34437401a541d8d7f6c4e1881d7e2d993c3 |
| icon_qsave.png | floppy disk + lightning | e92054bae6c8159ee99a9bd61ac469d4591c8e0b1470d159669e9288c3a7cfa1 | 430d65c93424e832daec88d18c38c14864d9b6e8790db112e7ce5f3d6609ad0f |
| icon_qload.png | open folder + lightning | 3c1c2771b1b048b2cf5eacb9baa0f8623d574f88940df56faec62de3870b53d2 | 77aaa9beb81ad6e30a0e109628567dc389a2cfabb427ee1f9e84c29609bf18d1 |
| icon_album.png | photo album with heart | 523bbf29dae9886a5dc437e190c9b73edc718b20574fe667a5a210b6422d5072 | dc875c0e25416b0217827c3217facfc1e745d4c7e9feb9bbc1db269a9bb94d2a |
| icon_config.png | gear | 3b008da738527fa216eb93d5dab043571a2caa38e8d378ff1aa828ca71911ffd | ff522659aa91b8fb6d4c49946b230d6e97287e372984d11145624753130ce5b6 |
| icon_main_menu.png | house | 661dcedb2dc5cc7792ee879f659c87dee53ac56f83e1f364363517f55ac56a5a | 5d0b82d6311c6aed9eb40cdecc8785e879676bc7da41367a97e8800005cf987e |
| icon_phone_read.png | smartphone, no dot | 33dafe8233e4132bef3d896401e37b0e9d37d0e7c47cb2ba2b5b579f3c8363cf | ec366dc7baca86bdb94e6e6bc729ee76ee87f12fce805cc994ead79c69a4b439 |
| icon_phone_unread.png | (읽음 그림 + 코드로 그린 점) | 생성본 1526e871…5207은 쓰지 않음 | 2343c9b470bdee12542a45aa429318fff53c3b42efbd869df4b9c002b8bca8ec |

### 검수

**기술 검사**
- `python3 Source/tools/check_image_assets.py Source/game/gui/custom/v2` 결과 13개 모두 `PASS_TECHNICAL`이에요.
- 256×256 RGBA이고, 파일마다 반투명 가장자리 픽셀이 2,444~2,513개 있어요.

**시각 검수(실제 화면)**
- Ren'Py 8.5.3 `custom_gui_checks`(19개 단언 통과)와 `silk_ui_checks` 화면 캡처로 확인했어요.
- 퀵메뉴 52px와 휴대폰 버튼 92px에서 기호를 알아볼 수 있어요.
- 어두운·밝은 배경 모두에서 초록 번짐이나 흰 테두리가 없어요.
- 13장 모두 원 크기, 테두리, 분홍·차콜 색이 같아요.

**결과:** 13종 모두 **Pass(기술·화면 검수)**, 사용자 최종 승인 대기예요.

**확인하지 않은 것**
- 실제 Windows 빌드에서의 표시.
- 4K처럼 더 큰 창 배율에서의 선명도. 256px 원본이라 약 2.5배까지는 여유가 있어요.
- 생성 모델 출력물의 상업적 이용 조건은 사용자 계정의 Gemini 약관을 따라요. 저장소에서 따로 확인하지 않았어요.
