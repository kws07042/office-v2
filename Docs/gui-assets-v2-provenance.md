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

## A 묶음 · 대화창·선택지·HUD·호감도·알림·CG 미니바·도장 10종 (2026-12-08)

- **요청:** 사용자 지시("A 묶음도 제미나이로 뽑아줘"). 요청서는 `Docs/gemini-gui-assets-v001.md`의 A 묶음이에요.
- **생성:** Google Gemini API, 모델 `gemini-3-pro-image`, imageSize 2K(받은 파일 JPEG). 대부분 21:9(3168×1344), 미니바 16:9, 도장 1:1이에요.
- **외부로 보낸 것:** 아래 프롬프트 글자, 그리고 같은 세션에서 먼저 생성한 `gui_dialogue_box`(선택지 hover·intimate는 `gui_choice_idle`)를 스타일 기준으로 보냈어요. 저장소의 원본 시트·게임 에셋·대본은 보내지 않았어요.
- **요청서와 다른 점:** 이름표 홈이 있는 대화창·지문용 대화창 두 장 대신, 홈 없는 대화창 한 장을 함께 써요. 이름표는 코드가 그리고 판 위에 겹쳐요. 그래서 11장이 아니라 10장이에요.
- **다시 뽑은 것:** 첫 생성에서 아래 5장을 버렸어요. 버린 생성본은 저장소에 넣지 않았어요.
  - 선택지 hover·intimate: idle과 모양이 달랐어요. idle을 기준으로 보내 다시 뽑았어요.
  - HUD: 윗부분이 번진 줄무늬였어요.
  - 호감도 막대: 하트가 없고 아래에 초록 얼룩이 있었어요.
  - 채움: 흰 판이 섞였어요. 두 번 실패해서 마지막엔 기준 그림 없이 뽑았어요.
- **누끼·크기:** `Source/tools/gui_chroma_key.py --fit 이름=0xH`. 정사각이 아닌 조각용으로 이번에 추가한 모드예요.
  - 초록 키와 번짐 제거는 B 묶음과 같아요.
  - 생성본 가장자리 24px의 압축 잡티를 지워요.
  - 요소에 딱 맞게 자르고, 화면에서 쓸 높이로 미리 곱한 알파 축소를 한 뒤 둘레에 투명 2px을 둬요.
  - 도장은 정사각 모드(200px)를 쓰고 `approval_stamp.png`라는 이름으로 넣어서 `gx()`가 바로 찾아요.
- **게임 연결:**
  - `custom_gui.rpy`: 대화창·선택지·토스트는 9조각 `Frame`이에요. 미니바는 버튼 위치를 새 그림의 아이콘 중심(36·78·119)에 맞췄어요.
  - 대화창 조작 버튼 5개는 `silk_ui.rpy` `SILK_ICONS`의 SVG로 그려요. `hide`(눈 가림)를 추가했어요.
  - 원본 `gui/custom/*.png`는 그대로 두었어요.

### 프롬프트(공통 부분, ELEMENT만 바꿈)

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: {ELEMENT}
```

기준 그림을 함께 보낸 생성에는 아래 문장을 붙였어요.

```text
STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

### 파일별 기록

| 결과 파일 (`gui/custom/v2/`) | 비율 | 기준 그림 | 생성 횟수 | 생성 원본 SHA-256 (JPEG, 저장소에 넣지 않음) | 결과 SHA-256 (PNG) |
|---|---|---|---|---|---|
| gui_dialogue_box.png (450×154) | 21:9 | 없음 | 1회 | 4e9568593229bd56b3a40bd819b5ecfeee4d3fb58cd48514e79b4dd285e7b181 | ef4f0672ee895d5e6bbabbc942c2572996687f0e2534fa5d8ce60eaf5ff5be1b |
| gui_choice_idle.png (260×90) | 21:9 | gui_dialogue_box | 1회 | 1073623e599a5f2ac373fe426660380270ec0a4e873caab89f2e8f2458f684d1 | 046d8ee2542e631436124a26b39e061bda5cddfe1333a6d713cf4669d398fc19 |
| gui_choice_hover.png (261×90) | 21:9 | gui_choice_idle | 2회 | ffe6fd808962973269498ad1e01dc2c4e7d5980fec34bb9b03a40f3bcc4b5bf9 | e83bc71d8655473589ec5051f74228f1e6d561cd1fb14fed260529b1ed7489e4 |
| gui_choice_intimate.png (260×90) | 21:9 | gui_choice_idle | 2회 | 283c2bceb364b7efe3a3d23a2cb1b4f55dd1250ccfbdcf2aaf6750004d7e4231 | a1a0976275c50c2002b329669b2c8b85325eeca667e442e69a5be4321d7a796c |
| gui_hud_bar.png (327×58) | 21:9 | gui_dialogue_box | 2회 | 389dba19c0ad4f0aa4f866898c69f888c7510a82b8e557d44dbfe41b03a115d2 | 0f7864fd3f76e2f28e4bb2532126ed492a90f8bd47483adc0370f17e3a12cef1 |
| gui_affinity_bar.png (170×50) | 21:9 | gui_dialogue_box | 2회 | 5c651dd96b0c8a640e74d0c6703aacb64809fe65e3980f2e3a252ab9891dba9e | d7fe39e259b731b1fe2a96132deec45fb737c5eb665aa957f900ce52b49fd342 |
| gui_affinity_fill.png (95×26) | 21:9 | 없음 | 3회 | e1bd4daf37b15432c01e55a1897e350b9f91e05157d8e6bf47f5dee349ad535b | b8668d5a3c14c529b145b006dca4fdbfc66cda9a147b08fcb7b022bacf03bddf |
| gui_affinity_toast.png (183×64) | 21:9 | gui_dialogue_box | 1회 | da4eda3d90a7a5cb7a21235a8ef12bdadc8ef4ebb0c5f37f4c2debf3dc157490 | f1135998cd389f3f67f38629d09f18340c64f4ab32ba421525d31c119cdffc34 |
| gui_cg_minibar.png (156×76) | 16:9 | gui_dialogue_box | 1회 | 38156c75c77d57f59a38338c1b56fdd1f54818297b6c413b11719a67ac98a96f | 6c8fc25ab73fba3b098fafaad1e69b74f9479892f0521ffbcbfde82c25d0ae5a |
| approval_stamp.png (200×200) | 1:1 | gui_dialogue_box | 1회 | 865876dc84e4286db7c7e585210580a69e0ed6b79ea45c02450966aab0db829f | e0bcb3968583494c9243ca2297c361b37d4ed9bfba0f8718572507271837726e |

### ELEMENT 문장(채택본)

- `gui_dialogue_box`: A wide dialogue window, about 6.4 times wider than tall. A white rounded rectangle with a thin charcoal-gray (#3B3F48) outline and ONE thin light-gray inner border line slightly inset from the edge. Corner radius small (about 12% of its height). The inside must be perfectly uniform flat white so it can be stretched as a 9-slice frame. No tab, no notch, no icons, no decorations.
- `gui_choice_idle`: A very wide choice button, about 12 times wider than tall: a fully rounded white pill with a thin gray (#3B3F48) outline. Perfectly uniform along its whole length so it can be stretched horizontally. No marks inside.
- `gui_choice_hover`: EXACTLY the same fully rounded pill shape as the attached reference button (same proportions, same semicircular ends, same size on the canvas), only recolored for its hover state: very light pink fill (#FFF1F4) and a pink (#E46A7B) outline of the same thickness. Perfectly uniform along its length. No marks inside.
- `gui_choice_intimate`: EXACTLY the same fully rounded pill shape as the attached reference button (same proportions, both ends perfectly semicircular and identical, same size on the canvas), recolored for a special romantic state: medium pink fill (#E98A9C) with a slightly darker pink outline (#C2416A) of the same thickness, and ONE small solid white heart inside the pill close to its LEFT end (within the first 6% of the length, vertically centered). The rest of the pill is perfectly uniform.
- `gui_hud_bar`: A slim flat status bar, about 10 times wider than tall: ONE fully rounded capsule filled with a single flat solid dark charcoal color (#2B2F38) from top to bottom, with a thin lighter gray (#5A5F6A) outline. No gradient, no glossy highlight, no blur, no stripes. Inside the capsule at its LEFT end sits a smaller flat solid pink (#E46A7B) capsule that spans about 18% of the bar's length and almost the full inner height, with an even small gap to the outer edge. The rest of the bar is perfectly uniform flat charcoal and empty (no icons).
- `gui_affinity_bar`: An affinity meter, about 5 times wider than tall, made of exactly two parts on the green background: (1) on the LEFT a clearly visible solid pink (#E46A7B) heart, as tall as the whole element, with a thin charcoal (#2B2F38) outline; (2) to its right, separated by a small gap, a slim horizontal capsule track about one third of the heart's height, vertically centered on the heart: flat light gray (#E9EBEF) inside with a thin charcoal (#3B3F48) outline. The track is EMPTY. No plate, card or box behind the two parts: the green background shows around and between them.
- `gui_affinity_fill`: Only the fill piece of a progress bar: ONE capsule shape, about 8 times wider than tall, filled entirely with flat solid pink (#E46A7B), with a very subtle lighter pink highlight along its top edge. Nothing white, no track, no frame, no outline around it. Perfectly uniform along its length.
- `gui_affinity_toast`: A notification toast about 8 times wider than tall: a fully rounded white pill with a thin gray (#3B3F48) outline and a small solid pink (#E46A7B) heart inside near its LEFT end (within the first 8% of the length, vertically centered). The rest of the pill is perfectly uniform and empty.
- `gui_cg_minibar`: A small solid dark charcoal (#2B2F38) fully rounded pill, about 3 times wider than tall, with a thin lighter gray outline, holding three simple white line icons evenly spaced in one row: a camera, an eye with a diagonal slash, and a 2x2 grid of squares. Icons have the same size and stroke weight.
- `gui_approval_stamp`: A round pink (#E46A7B) rubber stamp seal: a double circle border, and in the middle a simple necktie with a small heart, with a slightly worn, imperfect ink texture. No letters or words at all. The stamp fills about 80% of the canvas.

### 검수

**기술 검사**
- `python3 -I Source/tools/check_image_assets.py Source/game/gui/custom/v2`: A 묶음 10개 모두 `PASS_TECHNICAL`이에요(RGBA, 투명 여백·반투명 가장자리 있음).

**시각 검수(실제 화면)**
- Ren'Py 8.5.3 `custom_gui_checks`(22개 단언 통과)와 `silk_ui_checks` 캡처로 확인했어요. 본 장면은 대화(화자·지문), 친밀 선택지, CG 모드, 토스트, 결과 카드·도장이에요.
- 테두리 두께가 대화창 3px, 선택지 2px로 고르고, 가운데를 늘려도 모서리가 찌그러지지 않아요.
- 밝은 배경에서 초록 번짐이나 흰 테두리가 보이지 않아요.
- 대화창 조작 아이콘 5개와 미니바 버튼 칸이 그림의 아이콘 위치와 맞아요.
- 알려진 약점: 토스트 하트가 10px로 작아요. HUD 알약의 왼쪽 위 가장자리가 생성본에서 조금 흐려요(58px 높이에서는 거의 안 보여요).

**결과:** 10종 모두 **Pass(기술·화면 검수)**였어요. 사용자 최종 승인은 아직이에요.

**사용자 의견 반영(2026-12-08):** 사용자가 "하트 게이지나 이름표(왼쪽 위 HUD)는 전 게 더 어울린다"고 해서 `gui_hud_bar`·`gui_affinity_bar`·`gui_affinity_fill`은 게임에서 빼고 이전 그림(정리본)으로 되돌렸어요. 세 파일은 저장소에서 지웠고, 위 표의 해시는 기록용으로 남겨 둬요. 지금 게임에서 쓰는 A 묶음은 7종이에요.

**확인하지 않은 것**
- 실제 Windows 빌드에서의 표시.
- 화면 배율을 키웠을 때의 선명도. 화면 크기 그대로 줄여 넣었기 때문에 1920×1080보다 크게 키우면 흐려질 수 있어요.
- 생성 모델 출력물의 상업적 이용 조건(사용자 계정의 Gemini 약관을 따름).
