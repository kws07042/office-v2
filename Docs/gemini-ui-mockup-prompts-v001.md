# 상업 출시 수준 전체 UI 시안 프롬프트 5종 (v001)

〈퇴근 후, 우리〉의 전체 화면 UI 시안을 이미지 생성 모델(Gemini 등)로 뽑을 때 쓰는 프롬프트예요. 게임에 바로 넣는 자산이 아니에요. 방향을 고르는 **디자인 참고 시안**이에요.

- 고른 시안은 Claude가 조각(9조각 틀·버튼·아이콘)으로 나누어 다시 그리거나, C 묶음처럼 조각 프롬프트로 다시 뽑아 연결해요.
- 지금 팔리는 연애 비주얼 노벨·오토메 게임의 **완성도와 관례**(화면 구성, 정보 위계, 여백, 상태 표시)를 기준으로 삼아요. 특정 게임의 로고·캐릭터·레이아웃을 따라 하지 않는 오리지널 디자인이에요.
- 시안의 인물·배경은 자리 채움용이에요. 실제 히로인 설정이나 원화로 쓰지 않아요.

## 쓰는 법

1. 한 장씩 시켜요. **공통 블록 + 화면 블록**을 이어 붙여 한 번에 보내요.
2. 비율은 16:9를 고르고, 가능하면 2K 이상으로 받아요.
3. 한글이 깨지거나 엉뚱한 글자가 나오면 같은 프롬프트로 다시 시켜요. 한글이 끝내 안 되면 공통 블록의 TEXT 줄을 "Use short placeholder bars instead of text"로 바꿔요. 글자는 나중에 게임에서 넣어요.
4. 마음에 드는 방향이 나오면 그 이미지를 첨부하고 "같은 스타일로 다음 화면"이라고 이어서 시키면 5장이 한 세트로 맞춰져요.
5. 지금 게임 캡처를 참고로 첨부할지는 직접 정해 주세요. 비공개 자산을 외부 서비스에 올리는 일이라 Claude가 대신 올리지 않아요.

---

## 공통 블록 (모든 화면 앞에 붙임)

```text
Create ONE full-screen UI mockup (16:9, 1920x1080 composition) for a commercial Korean romance visual novel titled "퇴근 후, 우리" (After Work, Us): an office romance set in a Seoul branding agency, warm and grown-up, slice-of-life with tender evening moods.

QUALITY BAR: polished, shippable UI at the level of a premium romance visual novel currently sold on Steam and mobile stores. Clear information hierarchy, generous spacing, consistent 8px grid, crisp vector UI elements, refined micro-details (subtle inner highlights, soft shadows used sparingly, consistent corner radii). It must look like a finished product screenshot, not a wireframe. Original design: do not imitate any existing game's logo, characters or layout.

ART DIRECTION:
- Palette: warm ivory (#FBF7F2), deep charcoal (#2B2F38), wine (#8E1C3D), rose pink accent (#E46A7B), soft dusk lavender (#B9AFC8), thin warm-gray lines (#D8D2CC). Pink only for actions and important states.
- Motif: an office window at dusk — thin window mullion lines, a soft city-light glow, a lanyard/ID-badge detail used once as an accent. No generic tech dashboard patterns.
- Typography: clean rounded Korean sans-serif for UI and dialogue, a small elegant italic serif for English sub-labels. Consistent type scale.
- Panels: frosted ivory glass or solid ivory cards with thin outlines; dark charcoal used for name plates and primary buttons.
- Characters and backgrounds: anime-style, soft painterly lighting, placeholder characters only (adult office workers in their late 20s, business casual). Faces must stay clear of UI.

TEXT: Render all Korean text exactly as given, crisp and correctly spelled. No other text, no lorem ipsum, no watermark, no fake logos.

SCREEN:
```

---

## 1. 타이틀 화면

```text
TITLE SCREEN. Key visual fills the whole frame: a woman in business casual standing by a tall office window at dusk, city lights blooming behind her, looking back over her shoulder with a small smile; the right two thirds of the frame. The left third is calmer (softly blurred interior wall) and holds the UI:
- Wordmark "퇴근 후, 우리" in an elegant custom Korean logotype (charcoal with a thin rose-pink stroke detail), English sub-line "AFTER WORK, US" in small spaced serif.
- A short vertical menu under it, left-aligned, each item Korean label + tiny English label: "이어서 읽기 Continue", "처음부터 읽기 New Game", "불러오기 Load", "회상 갤러리 Gallery", "미니게임 Mini Games", "설정 Settings". The first item is in the hover state: a slim rose-pink bar on the left and a soft ivory highlight pill.
- Bottom-left small "VER 1.0", bottom-right small icon buttons for credits and exit.
A thin window-mullion line crosses the composition as a subtle graphic accent.
```

## 2. 대화 + 선택지 화면

```text
IN-GAME DIALOGUE WITH CHOICES. Background: a modern open office at 7 pm, warm desk lamps, empty desks. A heroine (placeholder) stands center-right, waist-up, gentle surprised expression.
- Bottom: a wide ivory dialogue window (about 84% of screen width, 23% of height), thin outline, rounded corners. Over its top-left edge sits a dark charcoal name plate with a short vertical color bar and the name "강리아" plus small italic "Kang Ria". Dialogue text in two lines: "오늘은 그냥 같이 있는 시간이 좋아. 네가 좋아하는 곳도 알고 싶고." A small pink triangle advance indicator at the lower right of the text.
- Inside the window's lower-right corner: five small line icons in one row (auto, skip, log, menu, hide).
- Above the dialogue, centered: three choice rows stacked, each a wide pill with a small number "01", "02", "03" in rose and left-aligned text:
  "같은 마음이라고 답한다" (special romantic choice: rose-pink filled pill with a small white heart and a tiny tag "친밀한 장면으로 이어짐" on the right),
  "오늘은 차를 마시고 돌아가고 싶다고 말한다",
  "잠깐 더 앉아 서로의 이야기를 한다" (hover state: light pink fill, deeper outline).
- Top-left HUD: a compact charcoal pill with a pink chapter chip "R07", a calendar icon "토요일 저녁", a pin icon "회사 라운지".
- Top-right: heroine status card "강리아 · 알아가는 중" with a heart-shaped affinity gauge about 70% filled, and a round phone button with a small red notification dot.
```

## 3. 휴대폰 메신저 화면

```text
PHONE MESSENGER OVERLAY. The in-game scene (a quiet apartment at night) is dimmed and softly blurred behind a translucent dark overlay. Center: a modern portrait smartphone with a slim charcoal bezel, about 85% of screen height.
- Status bar inside the phone: "오후 11:42", signal, wifi, battery.
- Chat header: back arrow, circular profile with initial "리", name "강리아", small status "대화 중".
- Soft cool chat background (#DCE3EC). Incoming bubbles white with the sender name above the first one; outgoing bubbles warm yellow (#FFE27A) aligned right; small timestamps "오후 11:40" and a tiny read marker "1" next to an outgoing bubble.
  Incoming: "아직 안 자?" / "오늘 회의 끝나고 말 못 한 게 있어서."
  Outgoing: "응, 아직. 무슨 일 있어?"
  Incoming: "내일 점심 같이 먹을래?"
- Bottom of the phone: "답장 고르기" label and three reply option pills, the first in hover state:
  "좋아, 내가 살게." / "내일은 일정 확인해 보고 말할게." / "점심보다 저녁은 어때?"
- To the right of the phone, outside it: a small vertical stack of round utility buttons (되돌리기, 저장, 불러오기, 설정) with tiny labels.
```

## 4. 저장·불러오기 화면

```text
SAVE / LOAD SYSTEM MENU. Behind: the game scene blurred and dimmed. A large ivory panel with thin outline fills most of the screen.
- Panel header: large Korean title "저장" with small italic "Save", and a one-line hint "저장할 칸을 고르세요. 선택과 기억이 함께 저장됩니다."
- Top tab row (right side of header): "저장", "불러오기", "설정", "대화 기록", "우리의 기록" — "저장" selected (rose outline pill).
- Page selector: small round buttons "자동", "퀵", "1", "2", "3", "4", "5", "6"; "1" selected (wine filled).
- A 3x2 grid of save-slot cards. Each card: a 16:9 thumbnail of a scene on the left, then a large rose number "01", "1쪽", date "12월 08일 21:42", place "역 근처 카페", and a bottom line with the save name "리아 R07 · 오늘의 속도". One card is empty ("빈 칸" with a soft plus icon), one card is in hover state (light pink tint, lifted shadow).
- A small centered confirmation dialog is NOT shown. Bottom-right: a "돌아가기" pill button.
```

## 5. 회상 갤러리 · 관계 기록 화면

```text
GALLERY AND RELATIONSHIP RECORD. Ivory full-screen menu with a thin top bar: left "돌아가기", right tabs "설정", "우리의 기록", "대화 기록", "저장·불러오기" ("우리의 기록" selected).
- Left column (about 28% width): large Korean title "우리의 기록", under it four heroine selector rows with circular portrait placeholders and names "강리아", "백지현", "차유진", "한서윤"; "강리아" selected with a rose bar. Under each name a tiny relationship label such as "알아가는 중".
- Right area, top: filter pills "관계", "이야기", "CG · 회상", "결말" with "CG · 회상" selected.
- Right area, main: a 4x2 grid of CG thumbnails with thin rounded frames; three are unlocked (warm romantic office/city scenes, placeholder characters), five are locked (soft beige tiles with a small lock icon and "아직 보지 않은 장면").
- Right area, bottom strip: relationship summary card for 강리아 with a heart-shaped gauge "마음 72 / 100", a smaller gauge "신뢰 58 / 100", and progress text "21장면 중 9장면 · 회상 3 / 8".
```
