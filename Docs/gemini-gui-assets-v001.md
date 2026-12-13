# 제미나이 GUI 에셋 태스크 v001 · 고해상도 다시 그리기 (누끼는 Claude가 따요)

지금 GUI 에셋 팩(`Source/game/gui/custom/`)은 시안 시트 한 장에서 잘라 낸 작은 조각이라 두 가지 문제가 있어요.

1. **해상도가 낮아요.** 게임에서는 1.3~4배로 키워 써서 흐리게 보여요.
2. **누끼가 거칠어요.** 흰 배경을 단순하게 잘라서 가장자리가 톱니 모양이고 흰 찌꺼기가 남아 있어요. 반투명 가장자리가 0%이고, 흰 테두리는 많게는 95%예요.

그래서 이번에는 **한 장에 요소 하나씩, 크게, 초록 단색 배경에** 다시 그려 받아요. 배경 빼기(반투명 가장자리 살리기), 크기 맞추기, 게임 연결, 화면 검수는 Claude가 해요.

> 지금 게임에는 임시 조치가 들어가 있어요. 원본은 그대로 두고 가장자리를 정리한 사본(`gui/custom/clean/`, `Source/tools/gui_defringe.py`)을 쓰고, 많이 키우던 사원증·휴대폰 틀·PC 창·결과 카드·저장 칸은 코드(SVG)로 다시 그렸어요. 그래서 아래 **C 묶음은 급하지 않아요.**

## 사용법
1. 제미나이 설정은 **Pro 이미지 모델, 고해상도(2K가 되면 2K)**예요. 묶음마다 적힌 화면 비율을 골라요.
2. 디자인 기준으로 **원래 시트 두 장만** 올려요.
   - `Source/game/gui/custom/master_sheets/01_core_ingame_white_rose.png`
   - `Source/game/gui/custom/master_sheets/02_extra_hud_icons_stamp.png`
3. 묶음 블록을 통째로 붙여 넣어요. 중간에 멈추면 `Continue with IMAGE n.`이라고 보내요.
4. 다 받으면 **파일 이름 그대로** 저장해서 이 대화에 올려 주세요. 초록 배경 빼기, 크기 맞추기, 게임 연결은 Claude가 해요.
5. 다시 시킬 때 쓰는 말:
   - 배경이 초록 단색이 아닐 때: `Redo IMAGE n on a flat pure #00FF00 background, no gradient, no shadow on the background.`
   - 글자·자리표시 줄이 생겼을 때: `Redo IMAGE n completely empty: no text, no placeholder lines, no guide marks.`
   - 그림자가 바깥으로 번졌을 때: `Redo IMAGE n without any drop shadow outside the shape.`
   - 비스듬하게 그렸을 때: `Redo IMAGE n as a flat front view, no perspective, no tilt, no mockup scene.`
   - 다른 그림과 스타일이 다를 때: `Redo IMAGE n in exactly the same style as IMAGE 1: same line weight, corner radius and colors.`
   - 요소가 잘렸을 때: `Redo IMAGE n with the whole element inside the frame and 6% empty margin on every side.`

## 공통 규칙 (모든 블록에 들어 있어요)
- **배경:** 완전히 고른 초록 단색 `#00FF00`이에요. 흰 요소가 많아서 흰 배경은 안 돼요. 바닥, 그림자, 그라데이션, 초록 빛 번짐이 없어야 해요.
- **그림자:** 도형 바깥 그림자는 넣지 않아요. 게임에서 코드로 넣어요. 도형 안쪽 입체감은 괜찮아요.
- **보이는 방식:** 정면, 평면이에요. 원근, 기울임, 손, 책상, 화면 목업이 없어야 해요.
- **빈 틀:** 글자, 숫자, 영어 라벨, 자리표시 줄, 가이드 선, 재단 표시가 없어야 해요. 아이콘은 그림 기호만 있어요.
- **스타일:** 미니멀 화이트 + 짙은 차콜 `#2B2F38` + 분홍 포인트 `#E46A7B`예요. 얇은 회색 외곽선(`#3B3F48`), 둥근 모서리, 시트 01·02와 같은 그림체예요.
- **크기:** 요소가 캔버스 가로의 88% 정도를 채우고, 사방에 6% 여백을 둬요. 해상도는 클수록 좋아요(줄이는 건 Claude가 해요).

---

## A 묶음 · 대화·선택지·HUD (가로 16:9, 11장)

> **완료(2026-12-08):** Claude가 Gemini API로 10장을 생성해 `gui/custom/v2/`에 연결했어요. 지문용 대화창은 따로 만들지 않고 대화창 한 장을 같이 써요. 출처·해시·검수는 `Docs/gui-assets-v2-provenance.md`에 있어요.

| # | 요소 | 파일 이름 | 게임에서 보이는 크기 | 메모 |
|---|---|---|---|---|
| 1 | 대화창 | gui_dialogue_box.png | 1600×250 | 9조각으로 늘려 써요. 왼쪽 위 이름표 자리 홈만, 가운데는 비움 |
| 2 | 대화창(이름표 홈 없음) | gui_dialogue_box_plain.png | 1600×250 | 지문용 |
| 3 | 선택지 기본 | gui_choice_idle.png | 1000×80 | 흰 알약 모양 |
| 4 | 선택지 마우스 올림 | gui_choice_hover.png | 1000×80 | 분홍 테두리·옅은 분홍 면 |
| 5 | 선택지 친밀 | gui_choice_intimate.png | 1000×80 | 분홍 면 + 왼쪽 하트 자리 |
| 6 | 왼쪽 위 HUD 띠 | gui_hud_bar.png | 760×75 | 왼쪽 분홍 알약 + 반투명 띠, 아이콘 자리 비움 |
| 7 | 호감도 막대 | gui_affinity_bar.png | 360×100 | 하트 + 빈 홈(채움 없음) |
| 8 | 호감도 채움 | gui_affinity_fill.png | 300×40 | 분홍 채움 조각만 |
| 9 | 호감도 알림 | gui_affinity_toast.png | 720×90 | 흰 알약 + 왼쪽 작은 하트, 글자 자리 비움 |
| 10 | CG 모드 미니바 | gui_cg_minibar.png | 400×130 | 카메라·눈·격자 아이콘 3개 |
| 11 | 결재 도장 | gui_approval_stamp.png | 400×400 | 분홍 원형 도장, 넥타이 그림, 글자 없음 |

```text
Create 11 separate UI element images for a Korean visual novel, one image per item below, in order. Label each image with its number and file name. Do not merge them into a sheet. Do not skip any.

STYLE LOCK (highest priority): Copy the attached UI sheets exactly — minimal white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, clean vector-like rendering. Every image must look like part of the same UI kit as the attached sheets.

FORMAT (identical in all 11 images):
- Landscape 16:9, high resolution (2K if available).
- ONE element per image, centered, flat front view, no perspective, no tilt, no hands, no desk, no device mockup.
- The element fills about 88% of the canvas width with about 6% empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform, no gradient, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the shape. Inner shading is fine.
- Completely empty frames: no text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.
- Crisp, smooth anti-aliased edges for easy background removal.

IMAGES:
IMAGE 1 — gui_dialogue_box.png
Wide dialogue window (about 6.4:1), white rounded rectangle with a thin gray outline and a subtle inner border. A small rounded notch at the top-left edge where a name tag will sit. The inside is completely empty.

IMAGE 2 — gui_dialogue_box_plain.png
The same dialogue window as IMAGE 1 but without the name tag notch. Inside completely empty.

IMAGE 3 — gui_choice_idle.png
Very wide choice button (about 12:1), white pill shape with a thin gray outline. Inside empty.

IMAGE 4 — gui_choice_hover.png
The same choice button as IMAGE 3 in its hover state: pink #E46A7B outline and a very light pink fill. Inside empty.

IMAGE 5 — gui_choice_intimate.png
The same choice button as IMAGE 3 in its intimate state: soft pink fill, a small white heart near the left end. No other marks.

IMAGE 6 — gui_hud_bar.png
Top-left status bar (about 10:1): a small pink pill on the left end followed by a long translucent-looking light bar with a thin outline. Empty slots, no icons, no text.

IMAGE 7 — gui_affinity_bar.png
Affinity meter (about 3.6:1): a pink heart on the left and an empty rounded track to its right. The track is empty, not filled.

IMAGE 8 — gui_affinity_fill.png
Only the pink fill piece of the affinity meter: a rounded pink bar (about 7.5:1).

IMAGE 9 — gui_affinity_toast.png
Notification toast (about 8:1): white pill with a thin outline and a small pink heart near the left end. Inside empty.

IMAGE 10 — gui_cg_minibar.png
Small dark translucent pill bar (about 3:1) holding three simple white line icons evenly spaced: camera, eye with a slash, 2x2 grid.

IMAGE 11 — gui_approval_stamp.png
Round pink rubber stamp seal (1:1 element on the canvas): double circle border, a simple necktie and small heart in the middle, slightly worn ink texture. No letters.
```

---

## B 묶음 · 아이콘 (정사각 1:1, 13장)

> **완료(2026-12-08):** Claude가 Gemini API로 생성해 `gui/custom/v2/`에 연결했어요. 출처·해시·검수는 `Docs/gui-assets-v2-provenance.md`에 있어요.

게임에서는 52px로 보여요. 작아도 알아보게 **기호 하나만 굵고 단순하게**, 그리고 13장 모두 같은 틀(흰 원 + 얇은 회색 테 + 분홍 기호)로 그려 달라고 해요. 지금 원본 일부는 영어 라벨이 잘려 있고 스타일이 섞여 있어요.

| # | 기능 | 파일 이름 |
|---|---|---|
| 1 | 되돌리기 | icon_rollback.png |
| 2 | 대화 기록 | icon_log.png |
| 3 | 자동 진행 | icon_auto.png |
| 4 | 빨리 넘기기 | icon_skip.png |
| 5 | 저장 | icon_save.png |
| 6 | 불러오기 | icon_load.png |
| 7 | 퀵 저장 | icon_qsave.png |
| 8 | 퀵 불러오기 | icon_qload.png |
| 9 | 기록함(앨범) | icon_album.png |
| 10 | 설정 | icon_config.png |
| 11 | 처음 화면 | icon_main_menu.png |
| 12 | 메신저(안 읽음) | icon_phone_unread.png |
| 13 | 메신저(읽음) | icon_phone_read.png |

```text
Create 13 separate icon images for a Korean visual novel quick menu, one image per item below, in order. Label each image with its number and file name. Do not merge them into a sheet. Do not skip any.

STYLE LOCK (highest priority): All 13 icons share ONE identical button base: a white circle with a thin gray #3B3F48 ring and a very subtle inner shade. Inside, ONE bold, simple pink #E46A7B symbol with a thin charcoal #2B2F38 outline, centered. Same circle size, same ring thickness, same symbol weight in every icon. Match the attached UI sheets.

FORMAT (identical in all 13 images):
- Square 1:1, high resolution (at least 1024x1024).
- The circle fills about 86% of the canvas, centered, with about 7% margin on every side.
- Background: flat solid pure chroma green #00FF00, completely uniform, no shadow on the background.
- No drop shadow outside the circle.
- NO text, no letters, no English labels, no numbers inside or under the icon.
- The symbol must stay readable when shrunk to 52 pixels: thick strokes, no tiny details.

IMAGES:
IMAGE 1 — icon_rollback.png: curved arrow pointing back (undo).
IMAGE 2 — icon_log.png: speech bubble with three short lines.
IMAGE 3 — icon_auto.png: play triangle inside a small circular arrow.
IMAGE 4 — icon_skip.png: double right-pointing triangles (fast forward).
IMAGE 5 — icon_save.png: floppy disk.
IMAGE 6 — icon_load.png: open folder.
IMAGE 7 — icon_qsave.png: floppy disk with a small lightning bolt.
IMAGE 8 — icon_qload.png: open folder with a small lightning bolt.
IMAGE 9 — icon_album.png: photo album with a small heart.
IMAGE 10 — icon_config.png: gear.
IMAGE 11 — icon_main_menu.png: house.
IMAGE 12 — icon_phone_unread.png: smartphone, with a small solid pink notification dot touching the circle's top-right ring.
IMAGE 13 — icon_phone_read.png: exactly IMAGE 12 without the notification dot.
```

---

## C 묶음 · 패널·시스템·특수 화면 (급하지 않음, 화면 비율은 표 참고)

지금은 코드로 그려서 선명해요. 그림으로 더 풍부하게 하고 싶을 때만 시켜요. 비율이 다르니 **이미지마다 비율을 바꿔서** 하나씩 시켜도 돼요.

| # | 요소 | 파일 이름 | 비율 | 게임에서 보이는 크기 |
|---|---|---|---|---|
| 1 | 큰 메뉴 패널(빈 틀) | gui_panel.png | 16:9 | 1800×990 |
| 2 | 탭(기본) | gui_tab_off.png | 16:9 | 180×56 |
| 3 | 탭(선택) | gui_tab_on.png | 16:9 | 180×56 |
| 4 | 닫기 버튼 | gui_close.png | 1:1 | 46×46 |
| 5 | 목록 줄 틀 | gui_row.png | 16:9 | 580×140 |
| 6 | 확인 팝업(빈 틀) | gui_confirm_modal.png | 16:9 | 1020×380 |
| 7 | 팝업 버튼(진한/연한) | gui_modal_buttons.png | 16:9 | 240×60 ×2 |
| 8 | 슬라이더 홈 | gui_slider_track.png | 16:9 | 600×30 |
| 9 | 슬라이더 손잡이 | gui_slider_knob.png | 1:1 | 48×48 |
| 10 | 토글 켜짐/꺼짐 | gui_toggle.png | 16:9 | 120×60 ×2 |
| 11 | 저장 칸 카드 | gui_save_card.png | 16:9 | 450×286 |
| 12 | 사원증(목걸이 포함, 글자 없음) | gui_id_card.png | 9:16 | 655×1373 |
| 13 | 휴대폰 틀(화면 비움) | gui_phone_frame.png | 9:16 | 623×1043 |
| 14 | PC 메신저 창(빈 틀, 제목 줄 점 3개) | gui_pc_window.png | 16:9 | 1592×922 |
| 15 | 미니게임 결과 카드(빈 틀) | gui_result_card.png | 3:4 | 412×558 |

> **완료(2026-12-08):** 사용자가 직접 만든 17장을 받아 `gui/custom/v2/`에 연결했어요. 기록은 `Docs/gui-assets-v2-provenance.md`에 있어요.
>
> **복사용 완성 프롬프트(2026-12-08):** API 크레딧이 소진돼 직접 생성용으로 `Docs/gemini-gui-assets-c-prompts.md`에 17장 블록을 정리했어요.

C 묶음은 A 묶음 블록의 STYLE LOCK·FORMAT을 그대로 쓰고, IMAGES 부분만 바꿔서 시키면 돼요. 예:

```text
IMAGE 13 — gui_phone_frame.png
Portrait 9:16. A modern smartphone seen flat from the front: slim dark charcoal bezel with rounded corners, small side buttons, and a completely empty flat white screen area (no status bar, no apps, no text). No hands, no reflections outside the phone.
```

---

## 받은 뒤 Claude가 하는 일
1. 초록 배경을 빼서 반투명 가장자리를 살린 누끼로 만들어요. 초록 번짐도 지워요.
2. 게임에서 보이는 크기에 맞춰 줄이고, 9조각으로 늘리는 요소는 모서리 크기를 재요.
3. 기존 버튼 `id`와 화면 이름은 그대로 두고 새 그림으로 바꿔 끼워요.
4. 실제 게임 화면을 찍어 검수해요(정렬, 글자 여백, 확대 흐림, 가장자리). 검수 전에는 승인본으로 올리지 않아요.
