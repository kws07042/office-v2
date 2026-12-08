# Gemini GUI C 묶음 프롬프트 (직접 생성용, v001)

API 크레딧이 없어서 Gemini 앱이나 AI Studio에서 직접 뽑을 때 쓰는 복사용 프롬프트예요. 요청서와 표시 크기는 `Docs/gemini-gui-assets-v001.md`의 C 묶음을 보세요.

## 쓰는 법
1. 한 번에 **한 장씩** 시켜요. 블록 하나를 통째로 복사해 붙여 넣어요.
2. 이미지 비율은 각 블록 제목에 적힌 대로 고르세요. 앱에서 비율을 못 고르면 그대로 두세요. 받은 뒤 Claude가 잘라 써요.
3. **스타일 기준 그림을 꼭 함께 첨부해요.** 블록 끝 문장이 '첨부한 그림'을 기준으로 삼아요.
   - 기본 기준: `Source/game/gui/custom/v2/gui_dialogue_box.png`(A 묶음 대화창).
   - 짝 그림(탭 선택, 팝업 '아니요', 토글 꺼짐): 먼저 받은 짝의 결과 그림을 첨부해요. 블록에 따로 적어 뒀어요.
4. 받은 그림은 제목의 파일 이름으로 저장해요. 초록 배경 그대로 두면 돼요. 누끼는 Claude가 따요.
5. 테두리가 잘렸거나, 글자·그림자가 들어갔거나, 배경이 초록 단색이 아니면 다시 시켜요.
6. 다 받으면 파일을 대화에 올리거나 저장소의 새 폴더에 넣어 주세요. Claude가 누끼, 크기 맞춤, 게임 연결, 검수를 해요.

사원증·휴대폰·PC 창·결과 카드는 게임 코드가 그림 위 정해진 자리에 글자와 칸을 얹어요. 비율(띠 높이, 화면 위치 등)이 블록 설명과 많이 다르면 맞추기 어려우니 다시 뽑아 주세요.

---

## C01 · gui_panel.png (가로 16:9)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A large empty menu panel, about 1.8 times wider than tall: an off-white (#FBFBFC) rounded rectangle with small corner radius (about 3% of its height), a thin charcoal-gray (#3B3F48) outline, and ONE thin light-gray inner border line slightly inset from the edge. The inside must be perfectly uniform flat off-white so it can be stretched as a 9-slice frame. No tabs, no header, no icons, no decorations.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C02 · gui_tab_off.png (가로 21:9)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A small tab button: a fully rounded white pill about 3 times wider than tall with a thin gray (#3B3F48) outline. Perfectly uniform and empty.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C03 · gui_tab_on.png (가로 21:9)

첨부: 먼저 받은 `gui_tab_off.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: EXACTLY the same pill shape as the attached reference tab (same proportions, same size on the canvas), in its SELECTED state: very light pink fill (#FDE7EC) and a thicker deep pink (#C2416A) outline. Perfectly uniform and empty.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C04 · gui_close.png (정사각 1:1)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A round close button: a white circle with a thin gray (#3B3F48) ring and a bold dark charcoal (#2B2F38) X mark centered inside, the X spanning about 40% of the circle's diameter with rounded stroke ends. The circle fills about 86% of the canvas, centered.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C05 · gui_row.png (가로 21:9)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A list row frame, about 4 times wider than tall: a white rounded rectangle (corner radius about 16% of its height) with a thin light gray (#C9CCD4) outline and a very subtle soft inner shade along its bottom edge. Perfectly uniform along its length and empty inside.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C06 · gui_confirm_modal.png (가로 16:9)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A confirmation popup panel, about 2.7 times wider than tall: a white rounded rectangle (corner radius about 8% of its height) with a thin charcoal (#3B3F48) outline and ONE thin light-gray inner border line slightly inset, plus a slim pink (#E46A7B) accent bar running along the inside of the TOP edge. The rest of the inside is perfectly uniform flat white: no buttons, no icons.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C07 · gui_modal_yes.png (가로 21:9)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A confirm button: a rounded rectangle about 4 times wider than tall with corner radius about 25% of its height, solid flat dark charcoal (#2B2F38) fill with a very subtle slightly lighter edge line. Perfectly uniform, empty.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C08 · gui_modal_no.png (가로 21:9)

첨부: 먼저 받은 `gui_modal_yes.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: EXACTLY the same rounded rectangle shape as the attached reference button (same proportions, same corner radius, same size on the canvas), but as the secondary button: flat white fill with a thin dark charcoal (#2B2F38) outline. Perfectly uniform, empty.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C09 · gui_slider_track.png (가로 21:9)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A slim horizontal slider groove: ONE fully rounded capsule, about 10 times wider than tall, flat light gray (#E3E5EA) fill with a thin gray (#B4B8C0) outline and a very slight inner shadow along its top edge. Perfectly uniform along its length.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C10 · gui_slider_knob.png (정사각 1:1)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A slider knob: a white circle with a thin charcoal (#3B3F48) ring and a solid pink (#E46A7B) dot in its center, the dot about 34% of the circle's diameter. The circle fills about 86% of the canvas, centered.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C11 · gui_toggle_on.png (가로 16:9)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A toggle switch in the ON state: a fully rounded pill about 1.7 times wider than tall, solid flat pink (#E46A7B) fill with a thin darker pink (#C2416A) outline, and a white circular knob with a thin gray ring inside the pill at its RIGHT end (small even gap to the edge).

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C12 · gui_toggle_off.png (가로 16:9)

첨부: 먼저 받은 `gui_toggle_on.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: EXACTLY the same toggle switch shape as the attached reference (same pill proportions, same knob size, same size on the canvas) but in the OFF state: flat light gray (#D9DCE2) pill with a thin gray (#9EA3AC) outline, and the white knob at the LEFT end.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C13 · gui_save_card.png (가로 3:2)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A save-slot card, about 1.6 times wider than tall: a light gray (#E8EAEE) rounded rectangle (corner radius about 6% of its height) with a thin gray (#D2D5DB) outline; inside it, inset by about 4% on every side, a flat white (#FBFBFC) rounded panel with a hairline gray edge. Nothing else: empty, uniform.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C14 · gui_id_card.png (세로 9:16)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: An employee ID badge hanging from a lanyard, flat front view. A dark charcoal (#2B2F38) fabric strap comes straight down from the very TOP EDGE of the canvas (it may touch the top edge) to a small silver metal crimp and a small silver clip that holds the card at its top center. The card is a vertical rounded rectangle, about 1.5 times taller than wide, with a thin charcoal outline: the TOP 38% of the card is solid flat dark charcoal (#2B2F38) with a small light-gray slot hole near its top center; the middle part is flat white (#F6F7F9); the BOTTOM 8% is a solid flat dark charcoal band. A short thin pink (#E46A7B) line sits on the boundary between the dark top and the white middle at the right side. The card is completely empty: no photo, no barcode, no text, no logo. The card is centered horizontally and occupies the lower two thirds of the canvas; the strap is above it.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C15 · gui_phone_frame.png (세로 9:16)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A modern smartphone, flat front view: a slim dark charcoal (#2B2F38) bezel of even thickness (about 4% of the phone's width) with large rounded corners, two small side buttons on the left edge and one on the right edge, and a completely empty flat white screen area (no notch, no camera, no status bar, no apps, no text). The phone fills about 86% of the canvas height.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C16 · gui_pc_window.png (가로 16:9)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A desktop app window, flat front view: a white (#FBFBFC) body with a thin charcoal (#3B3F48) outline and small rounded corners (about 2% of the window height), and a solid flat dark charcoal (#2B2F38) title bar across the whole top (about 7% of the window height) with three small round dots at its LEFT end: pink (#E46A7B), amber (#E8B86A), green (#8DBF96). No other buttons. The body is completely empty and uniform.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```

## C17 · gui_result_card.png (세로 3:4)

첨부: `Source/game/gui/custom/v2/gui_dialogue_box.png`

```text
Create ONE UI element image for a Korean visual novel's in-game interface.

STYLE (strict): modern minimal UI kit. Clean white surfaces, dark charcoal #2B2F38, pink accent #E46A7B, thin gray outlines #3B3F48, soft rounded corners, crisp flat vector rendering with very subtle inner shading only. Smooth anti-aliased edges.

FORMAT (strict):
- ONE element only, centered, flat front view. No perspective, no tilt, no hands, no desk, no device mockup, no scene.
- The element fills about 88% of the canvas width with clear empty margin on every side. Never crop the element.
- Background: flat solid pure chroma green #00FF00, completely uniform. No gradient, no texture, no floor, no shadow on the background, no green light spill on the element.
- No drop shadow outside the element.
- Completely empty: NO text, no letters, no numbers, no placeholder lines, no guide marks, no crop marks, no logo, no watermark.

ELEMENT: A result card, about 1.35 times taller than wide: an off-white (#FBFBFC) rounded rectangle (corner radius about 5% of its width) with a thin charcoal (#3B3F48) outline, ONE thin light-gray inner border line slightly inset, a few faint thin light-gray circuit-like decorative lines near the corners, and a small folded pink (#E46A7B) page corner at the TOP RIGHT. The middle area is completely empty and uniform: no photo, no buttons, no bars.

STYLE REFERENCE: The attached image is element #1 of the same UI kit. Match it EXACTLY: same outline color and thickness, same white, same corner style, same rendering quality. Only the element changes.
```
