# 전체 CG 제미나이 프롬프트 v001 (2026-12-07)

현행 대본(`Source/game/*.rpy`)의 `cg()`·`sd_cut()` 호출 지점을 모두 다시 읽고, 지금 게임에 들어 있는 CG를 **전부 제미나이로 다시 뽑는** 기준으로 만든 목록이다. 대본을 읽고 CG가 필요하다고 판단한 새 장면도 함께 넣었다.
`Docs/그림/기준/art-final-shotlist-v001.md`(11-20, ChatGPT용)를 대신한다. 그때보다 바뀐 점은 11-25 이후 대본 수정, v2 무광 그림체 입상, 서윤 분홍 브릿지 삭제, 유진 새 사복 후보, 게임의 실제 의상 규칙(`heroine_sprites.rpy`)으로 다시 정한 장면별 의상이다.

## 0. 한눈에 보기

| 묶음 | 장수 | 상태 |
|---|---:|---|
| A. 기존 장면 CG 다시 뽑기 | 62 | 게임에 파일명이 연결돼 있다. 같은 이름으로 바꾸기만 하면 바로 나온다. |
| B. 새로 제안하는 장면 CG | 23 | 대본에 `$ cg("…")` 한 줄을 넣어야 나온다. 연결 위치는 표에 적었다. |
| C. SD 코믹 컷 다시 뽑기 | 13 | 게임에 연결돼 있다. |
| D. 타이틀 키 비주얼 | 1 | 게임에 연결돼 있다. |
| **합계** | **99** | |

빼는 것
- **성인 이벤트(R07·R12·R15 본장면·도입·이후 그림, `images/events/`)**: 제미나이 정책상 생성되지 않고 별도 파이프라인이 있다. 이 문서 범위 밖이다.
- **아이(서윤)**: 현행 설정상 그리지 않는다.
- **주인공 얼굴·전신**: 1인칭 시점이라 손·팔(소매)만 나온다.

우선순위: **P1** 프롤로그·고백·갈등·피칭·크리스마스(먼저 뽑을 것), **P2** 주요 데이트·결말·특별 장면, **P3** 나머지 일상.

## 1. 첨부할 기준 이미지

제미나이 앱에 **장면마다 2장**을 붙인다. ① 해당 히로인의 **업무복 입상**(얼굴·그림체 기준, 항상)과 ② 그 장면 **의상의 입상**(업무복 장면이면 ①만 붙인다).

| 인물 | 업무복 (항상 첨부) | 사복 | 생활복(집) | 특별(R12 데이트) | 겨울 |
|---|---|---|---|---|---|
| 리아 | `Source/game/images/characters/ria/ria_office_pose01_neutral.png` | `…/ria/ria_casual_pose02_neutral.png` | `…/ria/ria_home_pose02_neutral.png` | `…/ria/ria_special_pose01_neutral.png` | `…/ria/ria_winter_pose01_neutral.png` |
| 지현 | `Source/game/images/characters/jihyun/jihyun_office_pose02_neutral.png` | `CharacterArt/candidates/jihyun-v2-outfits-v001/final_1024/jihyun_casual_pose01_neutral.png` | `…/jihyun_home_pose01_neutral.png` | `…/jihyun_special_pose01_neutral.png` | `…/jihyun_winter_pose01_neutral.png` |
| 서윤 | `Source/game/images/characters/seoyun/seoyun_office_pose02_neutral.png` | `…/seoyun/seoyun_casual_pose02_neutral.png` | `…/seoyun/seoyun_home_pose02_neutral.png` | `…/seoyun/seoyun_special_pose01_neutral.png` | `…/seoyun/seoyun_winter_pose01_neutral.png` |
| 유진 | `Source/game/images/characters/yujin/yujin_office_pose01_neutral.png` | `CharacterArt/candidates/yujin-v2-outfits-v001/final_1024/yujin_casual_pose01_neutral.png` | `…/yujin_home_pose01_neutral.png` | `…/yujin_special_pose01_neutral.png` | `…/yujin_winter_pose01_neutral.png` |

- 업무복은 게임에 연결된 v2 무광판(12-01)이 가장 최신이다. 지현은 턱에 손가락을 댄 pose01 대신 얼굴이 가려지지 않는 pose02를 쓴다. 서윤도 pose02를 쓴다.
- **지현·유진의 사복·생활복·특별·겨울**은 게임 폴더에 아직 예전 그림체가 들어 있다. 가장 최신 v2(12-03 후보, 미연결)를 첨부한다. 유진 사복은 이 후보에서 **세이지그린 카디건+크림 와이드 팬츠로 새로 디자인**됐다. 예전 사복(크림 카디건+갈색 주름치마)을 쓰려면 게임 폴더 파일을 첨부하고 아래 의상 문장을 바꾼다.
- **서윤 업무복 입상에는 분홍 안쪽 머리가 아직 남아 있다.** 12-03 사용자 결정으로 분홍은 뺀다. 프롬프트에 "no colored streaks"를 넣었으니 그림이 분홍으로 나오면 다시 뽑는다.
- 그룹 장면은 네 명의 업무복 입상 4장을 모두 붙인다.
- SD 컷은 `CharacterArt/candidates/heroine-sd-v001/<인물>_office_sd_v001.png`(SD 그림체 기준)를 함께 붙인다.

## 2. 제미나이 앱에서 쓰는 법

1. **히로인마다 새 대화**를 연다. 같은 히로인은 한 대화에서 계속 뽑아야 얼굴이 덜 흔들린다.
2. 대화 첫 메시지: 업무복 입상을 첨부하고 **3절의 [인물 머리말]**을 붙여 보낸다.
3. 그다음부터는 장면마다 의상 입상을 첨부하고 **장면 블록**만 붙인다.
4. 세로나 정사각형으로 나오면 `Make it a wide 16:9 landscape image, same content.`라고 한 번 더 보낸다.
5. 얼굴·그림체가 흔들리기 시작하면 새 대화를 열고 2번부터 다시 한다.
6. 확인할 것: 손가락 5개, 머리색·눈색, 리아 파란 슈슈, 유진 안경+금색 머리핀 **1개**, 서윤 **왼쪽** 눈 밑 점·분홍 없음, 지현 매력점 없음, 주인공 얼굴 안 나옴, 글자·말풍선 없음.
7. 파일명은 블록 제목의 ID로 저장한다. 예: `ria_r07.png`. 후보 폴더는 `CharacterArt/candidates/cg-gemini-v001/`. 받은 뒤 Claude에게 "검수해 줘"라고 하면 해상도·손·얼굴을 확인하고, 승인된 것만 `images/cg/<ID>.jpg`로 바꾼다.
8. 제미나이 생성물의 상업적 이용 조건은 출시 전에 직접 확인한다. 생성 이미지에는 SynthID 워터마크가 들어간다.

## 3. 인물 머리말 — 대화 첫 메시지에 한 번

### 공통 규칙 (모든 머리말 끝에 같이 붙어 있음)
```
RULES FOR EVERY IMAGE IN THIS CHAT:
- STYLE: copy the attached sprite's art style exactly — clean thin dark outlines, matte two-tone cel shading, soft muted colors, Korean/Japanese visual-novel anime style. No painterly texture, no 3D, no glossy shine, no semi-realism.
- FORMAT: wide 16:9 landscape event CG with a full, detailed background drawn in the same style. No text, no letters, no speech bubbles, no logos, no UI, no watermark.
- The male lead "Dohyun" is the camera (first-person view). NEVER draw his face, head or full body. Only his hand or forearm may appear when I say so.
- Adults only. Natural hands with five fingers. No earrings, necklaces or rings unless I ask.
Reply only "OK" and wait for my scene.
```

### 강리아 (28세, 현장 운영)
```
You will draw event CGs for a Korean office-romance visual novel. Main character: KANG RIA, a 28-year-old adult woman, the attached sprite.
Keep her identical in every image: very long wavy honey-blonde hair in a HIGH PONYTAIL tied with a BLUE SCRUNCHIE, straight-cut bangs, bright BLUE eyes, slim oval face, cheerful expressive smile, slender adult figure.
[RULES FOR EVERY IMAGE IN THIS CHAT: … 위 공통 규칙 붙이기]
```

### 백지현 (30세, 사업전략팀장)
```
You will draw event CGs for a Korean office-romance visual novel. Main character: BAEK JIHYUN, a 30-year-old adult woman, team leader, the attached sprite.
Keep her identical in every image: very long deep crimson/wine-red hair that falls straight down along her shoulders and back (not puffed out to the sides), slightly wavy only at the ends, side-swept bangs, sharp red-brown eyes with defined eyeliner, confident calm face, NO beauty mark, tall mature figure.
[RULES FOR EVERY IMAGE IN THIS CHAT: … 위 공통 규칙 붙이기]
```

### 한서윤 (32세, 브랜드전략 선임)
```
You will draw event CGs for a Korean office-romance visual novel. Main character: HAN SEOYUN, a 32-year-old adult woman, the attached sprite.
Keep her identical in every image: very long wavy blue-black hair with a faint dark-plum tint and NO colored streaks or inner color (ignore any pink in the sprite), half-lidded gray-lavender eyes, a small beauty mark under her LEFT eye, mature oval face, relaxed teasing half-smile, curvy mature figure.
[RULES FOR EVERY IMAGE IN THIS CHAT: … 위 공통 규칙 붙이기]
```

### 차유진 (27세, 브랜드디자이너)
```
You will draw event CGs for a Korean office-romance visual novel. Main character: CHA YUJIN, a 27-year-old adult woman, designer, the attached sprite.
Keep her identical in every image: silver-white chin-length straight bob (front slightly longer), side-swept bangs, exactly ONE small gold hairpin on one side, thin ROUND metal-frame glasses, amber-brown eyes, calm shy gentle smile, soft curvy mature figure.
[RULES FOR EVERY IMAGE IN THIS CHAT: … 위 공통 규칙 붙이기]
```

### 의상 문장 (장면 블록의 `Outfit:` 줄에 이미 들어 있음, 참고용)

| 인물 | 업무복 | 사복 | 생활복 | 특별(R12) | 겨울 |
|---|---|---|---|---|---|
| 리아 | white collared blouse, rolled sleeves, black high-waist pencil skirt, sheer black pantyhose, black pumps, navy lanyard ID | cream cable-knit sweater, denim mini skirt, sheer black tights, white sneakers | oversized cream hoodie, gray lounge shorts, gray slippers | cream bouclé jacket over light-blue knit, long black flared skirt, black knee boots, small black shoulder bag | cream wool coat, light-blue scarf, white blouse, black skirt, black tights |
| 지현 | charcoal tailored jacket, burgundy shirt, black pencil skirt with black belt, sheer black pantyhose, black stilettos, navy lanyard ID | long camel trench coat, burgundy turtleneck knit, long dark maroon skirt, brown ankle boots | gray button cardigan, cream top, gray knit lounge pants, hair tied up loosely | long dark-brown coat, cream cable-knit sweater dress, cream scarf, black tights, brown boots | long black coat, burgundy shirt, black belted pencil skirt, black tights, black heels |
| 서윤 | pale lavender collared blouse, rolled sleeves, navy high-waist pencil skirt with black belt, black lace-top stockings, black pumps, navy lanyard ID | beige open cardigan, gray tank top, long gray ribbed knit skirt with side slit, white sneakers | pale pink satin pajama shirt and shorts | long black coat, gray knit top with ruffled collar, black leather pants, black boots, sunglasses on her head | dark navy coat, lavender scarf, lavender blouse, black mini skirt, black stockings |
| 유진 | open cream cable-knit cardigan, white collared blouse, charcoal pencil skirt, sheer black pantyhose, black pumps, navy lanyard ID | oversized sage-green cable-knit cardigan, white shirt collar, cream high-waist wide pants, brown loafers, canvas tote | oversized white button-up shirt, black leggings, cream slippers | cream jacket with brown trim, beige top, long brown plaid skirt, sheer tights, brown ankle boots | short camel coat, brown plaid scarf, white blouse, dark-brown pencil skirt, sheer black tights |

주인공 소매: 업무복 날 `dark navy suit sleeve with white shirt cuff`, 주말 `plain gray knit sleeve`, 겨울 바깥 `dark charcoal wool coat sleeve`.

---

## 4. 공통·그룹 장면

### prologue_hands — 피칭 중 책상 아래 손 · P1 · 기존
대본 `prologue.rpy:18` · 첫 화면 · 첨부: 리아 업무복 1장(그림체 기준). **인물 머리말 없이 새 대화에서 이 블록만 쓴다.**
```
Wide 16:9 visual-novel event CG in exactly the art style of the attached image (thin clean outlines, matte cel shading). No characters' faces.
Scene: December, pitch day, a large client boardroom in tense silence. Close-up under a long presentation table: a man's hand resting on his knee (dark navy suit sleeve, white shirt cuff); a woman's slender hand with a plain cuff and no ring presses gently once on the back of his hand. Her identity must not be recognizable.
Above the table edge, blurred stacks of papers, water glasses and the cool glow of a projector screen.
Lighting: cold blue projector light from above, a small warm light on the two hands. Mood: "it's okay".
No text, no logos, no watermark.
```

### common_c05 — 네 명과 첫 점심 · P2 · 기존
대본 `common.rpy:273` · 기본 진행 · 첨부: 네 명 업무복 4장
```
Wide 16:9 visual-novel event CG in exactly the art style of the attached sprites. Four adult women from the attached sprites, each identical to her sprite and in her office outfit:
Kang Ria (blonde high ponytail, blue scrunchie, blue eyes), Baek Jihyun (long crimson hair, red-brown eyes, charcoal jacket), Han Seoyun (long wavy blue-black hair, no colored streaks, beauty mark under left eye), Cha Yujin (silver-white bob, round glasses, one gold hairpin).
Scene: lunch at a cozy cafe near the office, a few days after the first day. Around one table: Yujin points at one line on the menu with a short laugh; Jihyun pours water from a bottle into five glasses; Ria grins while handing out spoons; Seoyun rests her chin on her hand, watching with a teasing smile.
The viewer (Dohyun) sits at the table: only his hand (navy suit sleeve) near the fifth glass at the bottom edge.
Bright midday window light, warm wood tones. No text.
```

### common_colleague_ending — 동료 결말 · P2 · 기존
대본 `core.rpy:151` · 동료 결말 · 첨부: 네 명 업무복 4장
```
Wide 16:9 visual-novel event CG in exactly the art style of the attached sprites. The four women from the attached sprites (same descriptions as before), all in office outfits.
Scene: GY Branding meeting room a few weeks later, right after a collaboration meeting ends at dusk. Everyone is tidying up: Jihyun closes her laptop, Yujin hugs her sketch notebook while pushing in her chair, Seoyun slings her bag over a shoulder and looks back with a half-smile, Ria waves goodbye on her way to the door.
Viewer's point of view from his seat; his hands (navy suit sleeves) gathering papers at the bottom edge.
Warm orange sunset through the windows, relaxed friendly mood. No text.
```

### c08_office_autumn — 10월 말, 퇴근 십 분 전 · P2 · **신규**
대본 `common.rpy:710~715` 서술 · 연결: `common.rpy:709` location 다음 줄에 `$ cg("c08_office_autumn")` · 첨부: 네 명 업무복 4장
```
Wide 16:9 visual-novel event CG in exactly the art style of the attached sprites. The four women from the attached sprites in office outfits, seen across an open-plan office from the viewer's desk.
Scene: late October, ten minutes before leaving work. Each heroine in her own corner, slightly worn out before the big pitch:
Ria at her desk smiling to a coworker but glancing at her phone with a not-smiling face; Jihyun under her desk lamp pressing her temple with two fingers; Yujin secretly sketching inside her long cardigan sleeve, ready to close the notebook; Seoyun standing up to take a client call away from her seat, phone at her ear.
Through the big windows, yellow ginkgo leaves falling outside, late-afternoon autumn light. Wistful, slightly lonely mood. No text.
```

### spring_newcomer — 이듬해 3월, 신입 첫 출근 · P3 · **신규**
대본 `spring_story.rpy:19~23` · 연결: 23행 뒤 `$ cg("spring_newcomer")` · 첨부: 리아 업무복
```
Scene CG "spring_newcomer". Outfit: Ria's office outfit plus a two-way radio clipped to her skirt.
Place/time: next March, morning, entrance of a pop-up event venue being set up.
Action: A nervous new hire (a young man in his 20s with short hair and a dark suit, seen from behind or side, clutching a printed org chart) bows deeply. Ria jogs up and drapes a bright staff vest over his shoulders, then turns to the viewer with a playful wink.
Composition: medium-wide shot, Ria in focus, the newcomer from behind at left. Fresh spring morning light, banners and boxes around.
```

### spring_bbq_envelope — 고깃집과 '철회' 봉투 · P3 · **신규**
대본 `spring_story.rpy:74~87` · 연결: 75행 뒤 `$ cg("spring_bbq_envelope")` · 첨부: 네 명 업무복 4장
```
Wide 16:9 visual-novel event CG in exactly the art style of the attached sprites. The four women from the attached sprites in office outfits (jackets off, sleeves rolled).
Scene: Friday night at a Korean BBQ restaurant in front of the office. Jihyun places an old envelope stamped "CONFIDENTIAL" (draw only a red stamp shape, no readable letters) face-down in front of a young male newcomer (back view, holding his glass with both hands). Ria, Seoyun and Yujin lean in, about to burst out laughing.
Grill smoke, warm lamps, side dishes on the table; viewer's hand (navy suit sleeve) holding tongs at the bottom edge. No text.
```

### spring_rooftop — 피칭 전날 옥상 · P2 · 기존
대본 `spring_story.rpy:109` · 숨은 이야기 · 첨부: 네 명 업무복 4장
```
Wide 16:9 visual-novel event CG in exactly the art style of the attached sprites. The four women from the attached sprites in office outfits, March evening on the office rooftop.
Scene: after rehearsal, the newcomer (a young man with short hair in a suit, back view) has just asked "Will this team last?". Everyone bursts out laughing at the same time and, instead of answering, taps the shoulder of the person next to them: Ria taps Jihyun, Jihyun taps Seoyun, Seoyun taps Yujin, Yujin shyly taps the newcomer.
Viewer stands among them; his hand (navy suit sleeve) reaching for a shoulder at the edge.
Chilly spring wind in their hair, pink-orange sunset over the city. Joyful. No text.
```

### spring_pitch — 여섯 이름의 첫 장 · P2 · 기존
대본 `spring_story.rpy:118` · 숨은 이야기 · 첨부: 네 명 업무복 4장
```
Wide 16:9 visual-novel event CG in exactly the art style of the attached sprites. The four women from the attached sprites in office outfits.
Scene: pitch day in the same client boardroom as last year. A large presentation screen shows six name blocks of equal size (draw them as blank equal rectangles, no readable text). In front of the screen the four heroines stand side by side, calm and proud; Jihyun holds the remote.
Viewer's view from the front row; the judges' table blurred in the foreground.
Clean cool boardroom light with warm light on the team. No text.
```

### spring_crosswalk — 각자의 방향으로 흔드는 손 · P2 · **신규**
대본 `spring_story.rpy:146` · 연결: 146행 앞 `$ cg("spring_crosswalk")` · 첨부: 네 명 업무복 4장
```
Wide 16:9 visual-novel event CG in exactly the art style of the attached sprites. The four women from the attached sprites in office outfits with light spring coats or jackets over their arms.
Scene: evening, the crosswalk in front of the office. The light has just turned green; on the far side of the crosswalk the four heroines each wave at the viewer while heading off in their own directions — Ria waving big with both arms, Jihyun a small raised hand, Yujin a shy little wave, Seoyun a lazy two-finger salute.
Viewer stands on this side, his hand (navy suit sleeve) putting a phone into his pocket at the bottom edge.
Blue-hour sky, street lights turning on, cherry blossom petals in the air. Ending-credits mood. No text.
```

---

## 5. 강리아 (기존 15 + 신규 4)

대화 시작: 리아 업무복 첨부 + [강리아 머리말].

### ria_r02 — 처음 잡은 손 · P3 · 기존
대본 `ria_r02_r04.rpy:96` · R02에서 손잡기를 고른 경우 · 첨부: 업무복
```
Scene CG "ria_r02". Outfit: OFFICE — white collared blouse with rolled sleeves, black high-waist pencil skirt, sheer black pantyhose, black pumps, navy lanyard ID.
Place/time: a quiet street on the way home from work, still bright early evening.
Action: walking side by side holding hands. Ria glances shyly sideways at the viewer, then forward again, cheeks lightly pink, matching his pace.
Composition: medium shot from slightly ahead and to the side; the viewer's hand (navy suit sleeve) holding hers in the lower foreground. Warm early-evening light, long shadows.
```

### ria_r04 — 고백 뒤 산책길 · P1 · 기존
대본 `ria_r02_r04.rpy:370` · 고백 수락 · 첨부: 업무복
```
Scene CG "ria_r04". Outfit: OFFICE (same as sprite).
Place/time: Friday evening, a lit-up walking path by a small park after the confession.
Action: the two have just become a couple and stop for a moment on the quiet path. Ria stands close, facing the viewer, smiling softly and a bit embarrassed, hands clasped behind her back.
Composition: waist-up, slight low angle, string lights and street lamps bokeh behind her, warm night colors. Tender, quiet.
```

### ria_r07 — 비 오는 날 우산 · P1 · 기존
대본 `ria_r05_r08.rpy:279` · 기본 진행 · 첨부: 사복
```
Scene CG "ria_r07". Outfit: CASUAL — cream cable-knit sweater, denim mini skirt, sheer black tights, white sneakers.
Place/time: Saturday afternoon, rainy day, under the awning of a small neighborhood cafe door.
Action: Ria was about to open her umbrella and stopped — water dripping from the awning hit her sneakers first. With a mock-stern playful pout-smile she holds the closed umbrella out toward the viewer ("whoever laughed carries it").
Composition: knee-up medium shot, rain streaks, wet pavement reflections, warm light from the cafe window. The viewer's hand (gray knit sleeve) reaching for the handle at the bottom right.
```

### ria_r08 — 둘의 아침 식탁 · P3 · 기존
대본 `ria_r05_r08.rpy:358` · R07에서 함께 머문 경우 · 첨부: 생활복
```
Scene CG "ria_r08". Outfit: HOME — oversized cream hoodie, gray lounge shorts.
Place/time: Sunday morning, Ria's small apartment kitchen table.
Action: Ria puts two slices of toast on the viewer's plate, secretly having given him the better-toasted one, grinning proudly. Two mugs on the table.
Composition: viewer's seat at the table, Ria across or leaning in from the side, soft morning sunlight through the window, cozy lived-in apartment.
```

### ria_r10 — 동네 지도 · P3 · 기존
대본 `ria_r09_r12.rpy:95` · 기본 진행 · 첨부: 생활복
```
Scene CG "ria_r10". Outfit: HOME (hoodie and shorts).
Place/time: Saturday afternoon, Ria's apartment living room.
Action: Ria has spread a hand-marked neighborhood map on a low table (blue dots and empty circles, no readable text). Its folded corner keeps lifting; the viewer presses one side down with a notebook. Ria, about to set a cup on the other corner, freezes when she notices their arms overlapping, then looks up at him with a surprised blush.
Composition: close, slightly top-down over the table, both arms visible (viewer's gray knit sleeve). Warm afternoon light.
```

### ria_r11 — 함께 파스타 · P2 · 기존
대본 `ria_r09_r12.rpy:299` · R11에서 파스타를 고른 경우 · 첨부: 생활복
```
Scene CG "ria_r11". Outfit: HOME (hoodie with sleeves pushed up, hair in ponytail).
Place/time: Sunday evening, Ria's small kitchen.
Action: Ria lifts pasta out of the pot with tongs while the viewer stirs the sauce in a pan; each holds a small tasting spoon. Ria pinches salt over the sauce and grins ("just a pinch!").
Composition: side-by-side at the stove from the viewer's position, his hand (gray knit sleeve) stirring at the bottom. Steam, warm kitchen light.
```

### ria_r12 — 역 앞에서 먼저 찾은 얼굴 · P2 · **신규**
대본 `ria_r09_r12.rpy:381` · 연결: 381행 앞 `$ cg("ria_r12")` · 첨부: 특별복
```
Scene CG "ria_r12". Outfit: SPECIAL DATE OUTFIT — cream bouclé jacket over a light-blue knit, long black flared skirt, black knee boots, small black shoulder bag.
Place/time: Saturday 7 pm, in front of a train station, after a week of missed schedules.
Action: Ria spots the viewer in the crowd, adjusts her bag strap and hurries toward him with a bright relieved smile, ponytail swinging.
Composition: full-to-knee shot, Ria moving toward the camera, blurred commuters and warm station lights behind her, evening blue sky.
```

### ria_r13 — 반으로 가른 소금빵 · P1 · **신규**
대본 `ria_r13_e01.rpy:34~78` · 연결: 72행(리아 눈이 빨개짐) 앞 `$ cg("ria_r13")` · 첨부: 업무복 (대본상 정장 차림)
```
Scene CG "ria_r13". Outfit: OFFICE (blouse, pencil skirt, pumps) — she came straight from somewhere formal.
Place/time: Sunday 5:10 pm, a window seat in a cafe near the station, she arrived very late.
Action: Ria's eyes are red and teary, lips pressed together, not covering it with a joke this time. She has split a salt bread roll in half and put the bigger half in front of the viewer. Her phone lies face-down on the table. One coffee cup only on his side.
Composition: across the table, waist-up, paper bakery bag between them. Fading late-afternoon light, muted colors. Heavy, quiet mood.
```

### ria_r14 — 냅킨과 웃음 · P2 · **신규**
대본 `ria_r13_e01.rpy:204~229` · 연결: 225행 앞 `$ cg("ria_r14")` · 첨부: 사복
```
Scene CG "ria_r14". Outfit: CASUAL (cream knit sweater, denim skirt).
Place/time: Saturday 4:20 pm, a quiet inner seat of a cafe, the reconciliation date.
Action: Ria holds up a paper napkin to cover her mouth, laughing helplessly; the viewer's hand points at the foam on HER lip (gray knit sleeve, pointing from the bottom edge). His notebook lies closed on the table.
Composition: across the table, waist-up, two drinks. Soft afternoon light, relief and warmth.
```

### ria_r15 — 작은 공원의 긴 의자 · P2 · 기존
대본 `ria_r13_e01.rpy:259` · R10에서 공원을 고른 경우 · 첨부: 사복
```
Scene CG "ria_r15". Outfit: CASUAL.
Place/time: Sunday afternoon, a small neighborhood park they picked on the map.
Action: Ria sits on a long wooden bench, marking their spot on her folded map with a pen, smiling to herself. The viewer sits beside her writing a short line in his notebook (his hand and notebook in the lower foreground).
Composition: side view along the bench, long golden afternoon shadows, trees. Calm and happy.
```

### ria_r16 — 이긴 날 옥상 · P1 · 기존
대본 `ria_r13_e01.rpy:495` · 리아 본편 · 첨부: 업무복
```
Scene CG "ria_r16". Outfit: OFFICE.
Place/time: pitch day, sunset, the company rooftop; the team has just heard they won.
Action: Ria leans on the railing letting out a long breath, then turns to the viewer with a huge proud grin ("I did best today, right?"). Wind lifts her ponytail.
Composition: waist-up from slightly below, city skyline glowing orange behind her, lens flare from the sun. Triumphant and relieved.
```

### ria_e01 — 완성한 기록집 · P2 · 기존
대본 `ria_r13_e01.rpy:563` · 리아 결말 · 첨부: 생활복
```
Scene CG "ria_e01". Outfit: HOME (hoodie; early summer, may wear a light T-shirt instead if hoodie looks hot — keep the same colors).
Place/time: about half a year later, an early-summer day off, Ria's apartment.
Action: the viewer slides a thin finished photo booklet (plain cover, no readable title) across the table. Ria does not open it yet; she strokes the cover once with her palm, eyes shining, trying not to look too excited.
Composition: over the table, his hand pushing the booklet at the bottom, a second copy beside it. Bright early-summer sunlight, green leaves outside.
```

### ria_o04 — 역 앞 숙소, 문 옆 · P3 · 기존
대본 `ria_o04.rpy:45` · O04에서 숙소를 고른 경우 · 첨부: 업무복
```
Scene CG "ria_o04". Outfit: OFFICE, fully dressed.
Place/time: Thursday night, a modest small hotel room near the station, just stepped inside.
Action: Ria hangs her bag on the chair and leans back against the wall next to the door, looking down at the hand she was just holding, then up at the viewer with a shy, determined smile. Non-explicit.
Composition: waist-up, dim warm lamp light, window with night city lights. Romantic, gentle.
```

### ria_sp1 — 코인 세탁방 · P2 · 기존
대본 `special_scenes.rpy:28` · 특별 장면 · 첨부: 사복
```
Scene CG "ria_sp1". Outfit: CASUAL.
Place/time: Sunday afternoon, a neighborhood coin laundromat.
Action: sitting side by side on plastic chairs, Ria rests her head on the viewer's shoulder, eyes half closed, relaxed. Her phone lies on the viewer's open palm (she handed it over to stop checking it). Washing machine window spinning in front of them.
Composition: from the viewer's shoulder, her head and ponytail close in frame, his palm with the phone in the foreground. Soft fluorescent and window light. Peaceful "doing nothing" mood.
```

### ria_sp2 — 야근 뒤 옥상, '만약에' · P2 · 기존
대본 `special_scenes.rpy:46` · 특별 장면 · 첨부: 업무복
```
Scene CG "ria_sp2". Outfit: OFFICE (cardigan or jacket over shoulders optional, same colors).
Place/time: Thursday night after overtime, the office rooftop.
Action: Ria holds two unopened canned coffees, forcing a smile while asking a "what if" question; her laugh comes a beat too late. Eyes slightly uncertain.
Composition: waist-up, night city lights below, cool blue night with a warm rooftop lamp on her face. Bittersweet.
```

### ria_x01 — 크리스마스이브, 새 슈슈 · P1 · 기존
대본 `xmas_scenes.rpy:56` · 리아 크리스마스 · 첨부: 겨울
```
Scene CG "ria_x01". Outfit: WINTER — cream wool coat, light-blue scarf.
Place/time: December 24th night, a half-dismantled pop-up event venue, one lit Christmas tree left.
Action: Ria sits with her back turned toward the viewer on a packing box. The viewer's hands clumsily wind a NEW blue velvet scrunchie around her blonde ponytail; her shoulders relax. A paper bag of fish-shaped pastries beside her.
Composition: from behind/over her shoulder, his two hands (charcoal coat sleeves) in the upper frame on her hair, tree lights changing color in the background bokeh. Warm and intimate.
```

### ria_x01b — 크리스마스 아침 · P2 · 기존
대본 `xmas_scenes.rpy:72` · 크리스마스 진엔딩 경로 · 첨부: 생활복
```
Scene CG "ria_x01b". Outfit: HOME (hoodie).
Place/time: December 25th morning, Ria's apartment, snow outside.
Action: Ria is already awake at the window holding a mug, turning back to the viewer with a sleepy happy smile; the new blue scrunchie is still wound crookedly in her hair.
Composition: from the bed side of the room (blanket edge in the foreground), soft white winter morning light. Non-explicit, cozy.
```

### ria_x02 — 1월 퇴근길 횡단보도 · P2 · 기존
대본 `xmas_after.rpy:11` · 크리스마스 후 · 첨부: 겨울
```
Scene CG "ria_x02". Outfit: WINTER (coat, light-blue scarf, new blue scrunchie).
Place/time: a January weekday evening on the way home, at a crosswalk as the light turns green.
Action: Ria, half a step ahead, turns back and tugs the viewer's hand forward with a bright smile, ponytail swinging.
Composition: his hand (charcoal coat sleeve) held in hers in the foreground, street lights and the green walking signal behind her, breath visible in the cold. Lively.
```

### ria_breakup — 현관 계단의 노트 · P2 · **신규**
대본 `bond_breakup.rpy:24~34` · 연결: 24행 뒤 `$ cg("ria_breakup")` · 첨부: 사복
```
Scene CG "ria_breakup". Outfit: CASUAL.
Place/time: Saturday evening, the front steps of Ria's apartment building, long past their 4 pm plan.
Action: Ria sits on the entrance steps with her shop-list notebook open on her knees, showing a page with one small pencil line (no readable text). She is smiling — and that smile is the saddest part.
Composition: viewer standing a little below, looking at her on the steps, warm entrance light against blue dusk. Quiet, melancholic.
```

---

## 6. 백지현 (기존 14 + 신규 5)

대화 시작: 지현 업무복 첨부 + [백지현 머리말].

### jihyun_r04 — 카페 고백 · P1 · 기존
대본 `jihyun_r01_r04.rpy:301` · 고백을 고른 경우 · 첨부: 업무복
```
Scene CG "jihyun_r04". Outfit: OFFICE — charcoal tailored jacket, burgundy shirt, black belted pencil skirt, sheer black pantyhose, navy lanyard ID.
Place/time: Friday 7 pm, a quiet cafe after work.
Action: right after the viewer's confession. Jihyun had been about to answer instantly, then lets go of her water glass and looks straight at him, speaking slowly, a small rare honest smile, ears slightly red.
Composition: across a small table, waist-up, her hand just leaving the glass. Warm evening cafe lamps.
```

### jihyun_r05 — 강변 카페 냅킨 · P3 · 기존
대본 `jihyun_r05_r12.rpy:19` · 기본 진행 · 첨부: 사복
```
Scene CG "jihyun_r05". Outfit: CASUAL — long camel trench coat, burgundy turtleneck knit, long dark maroon skirt.
Place/time: Saturday afternoon, a riverside cafe terrace.
Action: Jihyun folds a paper napkin twice with precise corners; the viewer stands an empty sugar packet on top of it like a tiny sign. She looks at it with a puzzled half-smile ("the sign is bigger than the building").
Composition: close on the table with both their hands, Jihyun waist-up behind, river sparkling in the background.
```

### jihyun_r08 — 잼 바른 아침 · P3 · 기존
대본 `jihyun_r05_r12.rpy:361` · 함께 아침을 맞은 경우 · 첨부: 생활복
```
Scene CG "jihyun_r08". Outfit: HOME — gray button cardigan, cream top, gray knit lounge pants, hair tied up loosely.
Place/time: Sunday morning, Jihyun's tidy apartment.
Action: after watching the viewer spread a lot of jam, Jihyun quietly adds more jam to her own toast, avoiding eye contact with a tiny embarrassed pout.
Composition: across the breakfast table, jam jar between them, his hand with a butter knife at the bottom. Clean morning light.
```

### jihyun_r09 — 리허설 맨 뒷줄의 초시계 · P3 · **신규**
대본 `jihyun_r05_r12.rpy:441~448` · 연결: 448행 앞 `$ cg("jihyun_r09")` · 첨부: 업무복
```
Scene CG "jihyun_r09". Outfit: OFFICE.
Place/time: Friday afternoon, pitch rehearsal in the big meeting room.
Action: Jihyun sits in the back row holding a stopwatch, keeping a strict team-leader face fixed on it — but the tips of her ears are bright red (she just sent him a secret "you did well, your voice was good" message).
Composition: viewer's view from the front podium looking back across rows of chairs; his phone in his hand in the lower foreground showing a blank message bubble (no readable text). Cool office lighting.
```

### jihyun_r10 — 미니어처 조립 · P2 · 기존
대본 `jihyun_r05_r12.rpy:582` · 기본 진행 · 첨부: 생활복
```
Scene CG "jihyun_r10". Outfit: HOME (cardigan, hair up).
Place/time: Saturday afternoon, Jihyun's apartment, a desk with a miniature dollhouse in progress (roof not attached yet).
Action: the tiny part slipped from the viewer's tweezers twice; on the third try Jihyun cups her palm under it, looking down at the part with focused, amused eyes.
Composition: close-up over the desk, his hand with tweezers (gray knit sleeve) and her open palm below, Jihyun's face above. Warm desk lamp.
```

### jihyun_r11 — 카드게임 · P2 · 기존
대본 `jihyun_r05_r12.rpy:687` · 기본 진행 · 첨부: 생활복
```
Scene CG "jihyun_r11". Outfit: HOME.
Place/time: Sunday evening, after dinner at Jihyun's apartment.
Action: a light card game collecting bread and tea illustrations (simple cute pictures, no readable text). Jihyun stacks the cards with backs aligned; the viewer picks a bread card and a tea card comes stuck under it. Jihyun narrows her eyes with a competitive smile ("you can't take two").
Composition: low table between them, cards in focus, his hand at the bottom. Cozy lamp light.
```

### jihyun_r12 — 기차 통로 너머 귤 · P2 · **신규**
대본 `jihyun_r05_r12.rpy:767~777` · 연결: 774행 앞 `$ cg("jihyun_r12")` · 첨부: 업무복
```
Scene CG "jihyun_r12". Outfit: OFFICE.
Place/time: Wednesday morning, a business-trip train; they sit across the aisle from each other, a coworker asleep in the seat next to her.
Action: after glancing around, Jihyun secretly passes a tangerine across the aisle; their fingertips touch for one second. Her face stays toward her laptop but her eyes slide toward the viewer, lip slightly bitten.
Composition: from the viewer's seat across the aisle, his hand reaching for the tangerine in the foreground, the sleeping coworker blurred beside her. Morning light through the train window.
```

### jihyun_r13 — 유리벽 너머의 통화 · P1 · **신규**
대본 `jihyun_r13_e01.rpy:11~21` · 연결: 11행 앞 `$ cg("jihyun_r13")` · 첨부: 업무복
```
Scene CG "jihyun_r13". Outfit: OFFICE (jacket off on chair).
Place/time: Monday early morning, a glass-walled collaboration meeting room.
Action: seen through the glass wall, Jihyun stands with her back half-turned, on a phone call, saying in a low voice that she will take responsibility. Dark circles under her eyes. On the desk: three cold coffee cups and a face-down envelope with a red stamp shape (no readable letters).
Composition: viewer outside the glass, reflections on the glass, cold gray morning light. Tense and distant.
```

### jihyun_r14 — 비교 검토, 내려놓은 펜 · P3 · 기존
대본 `jihyun_r13_e01.rpy:122` · 기본 진행 · 첨부: 업무복
```
Scene CG "jihyun_r14". Outfit: OFFICE.
Place/time: Wednesday morning, a comparison review meeting.
Action: Jihyun lifts her pen, then puts it down, waiting until the viewer has fully answered the question before opening her own folder. Serious, but she is standing on his side.
Composition: viewer at the presentation screen (site photo on screen, no text), Jihyun seated at the table beside him, reviewers blurred. Bright meeting-room light.
```

### jihyun_r14b — 회사 앞 벤치, 펴 보인 빈손 · P2 · **신규**
대본 `jihyun_r13_e01.rpy:145~166` · 연결: 145행 앞 `$ cg("jihyun_r14b")` · 첨부: 업무복
```
Scene CG "jihyun_r14b". Outfit: OFFICE with her coat over her arm.
Place/time: Wednesday after work, a bench in front of the office building.
Action: Jihyun sits at one end of the bench with her documents beside her. The viewer holds out his empty open palm toward her; after a pause she finally lets out a short, tired, relieved laugh.
Composition: side view along the bench, his open hand (navy suit sleeve) in the foreground, office lights behind, dusk sky. Reconciliation.
```

### jihyun_r16 — 비상계단 · P1 · 기존
대본 `jihyun_r13_e01.rpy:315` · R16에서 먼저 다가가기를 고른 경우 · 첨부: 업무복
```
Scene CG "jihyun_r16". Outfit: OFFICE.
Place/time: pitch day evening, the company emergency staircase, green exit sign glowing.
Action: Jihyun stands one step above the viewer so their eyes are level; she closes her eyes as he leans in, just before a kiss. A door opens somewhere below, but neither moves away.
Composition: close-up, her face slightly above, green and warm light mixing, stair railing. Romantic, breathless. Non-explicit.
```

### jihyun_r16b — 카페 앞, 먼저 내민 손 · P2 · 기존
대본 `jihyun_r13_e01.rpy:352` · 지현 본편 · 첨부: 사복
```
Scene CG "jihyun_r16b". Outfit: CASUAL (trench coat, burgundy turtleneck).
Place/time: Sunday evening, just outside a neighborhood cafe.
Action: standing side by side, Jihyun starts to reach out her hand first, then looks up into the viewer's eyes, a little shy ("if you're going to hold it, hold it now").
Composition: waist-up, her extended hand toward the lower frame where his hand (gray knit sleeve) meets it, warm shop lights and evening street behind.
```

### jihyun_e01 — 나란히 앉을 자리 · P2 · 기존
대본 `jihyun_r13_e01.rpy:417` · 지현 결말 · 첨부: 생활복
```
Scene CG "jihyun_e01". Outfit: HOME.
Place/time: about half a year later, a day off, afternoon at Jihyun's apartment.
Action: about to spread out game cards, Jihyun instead moves her miniature house aside to make room for the two of them to sit together — and keeps holding the viewer's hand even after the space is made, smiling softly.
Composition: sofa and low table, the dollhouse moved aside, their joined hands in the foreground. Warm afternoon light, settled happiness.
```

### jihyun_sp1 — 번진 본드 · P2 · 기존
대본 `special_scenes.rpy:66` · 특별 장면 · 첨부: 생활복
```
Scene CG "jihyun_sp1". Outfit: HOME.
Place/time: Saturday afternoon, Jihyun's apartment.
Action: on the tiny staircase railing of the miniature house, a little glue has smeared. Jihyun reaches out to fix it, stops, pulls her hand back and smiles softly — she wants to keep the one spot she didn't make.
Composition: close over the miniature, his hand holding tweezers (gray knit sleeve), her hand hovering, her gentle face above. Desk lamp warmth.
```

### jihyun_sp2 — 소파에서 잠든 지현 · P2 · 기존
대본 `special_scenes.rpy:84` · 특별 장면 · 첨부: 생활복
```
Scene CG "jihyun_sp2". Outfit: HOME.
Place/time: Tuesday evening after dinner, Jihyun's sofa.
Action: Jihyun has fallen asleep leaning back on the sofa, face peaceful for once. The viewer holds her phone (alarm screen, no readable numbers) in his hand in the foreground — he took it so she could sleep.
Composition: from beside the sofa, standing lamp light, cozy dim room.
```

### jihyun_x01 — 크리스마스이브 일정표 · P1 · 기존
대본 `xmas_scenes.rpy:98` · 지현 크리스마스 · 첨부: 생활복
```
Scene CG "jihyun_x01". Outfit: HOME (gray cardigan).
Place/time: December 24th afternoon, the front door of Jihyun's apartment.
Action: Jihyun opens the door and holds out a printed one-page schedule divided into 30-minute boxes (draw as a grid of boxes, no readable text), one box at the bottom left blank. She tries to look composed, but her ears are red.
Composition: viewer at the doorway, her waist-up holding the paper toward him, Christmas wreath on the door, winter afternoon light.
```

### jihyun_x01b — 크리스마스 아침 · P2 · 기존
대본 `xmas_scenes.rpy:133` · 크리스마스 진엔딩 경로 · 첨부: 생활복
```
Scene CG "jihyun_x01b". Outfit: HOME (pajama-like cardigan and lounge pants, hair down).
Place/time: December 25th morning, Jihyun's bedroom.
Action: her phone has been off since last night. Instead of turning it on, Jihyun lies under the blanket turned toward the viewer with a relaxed, unguarded smile ("let's stay without knowing the time").
Composition: viewer's eye level lying on the other side, blanket up to her shoulders, soft winter morning light. Non-explicit, cozy.
```

### jihyun_x02 — 1월 버스 정류장 · P2 · 기존
대본 `xmas_after.rpy:32` · 크리스마스 후 · 첨부: 겨울
```
Scene CG "jihyun_x02". Outfit: WINTER — long black coat, burgundy shirt, black skirt, black tights; dark gloves.
Place/time: a January weekday evening, the bus stop in front of the office.
Action: sitting side by side on the bus-stop bench, Jihyun presses the back of the viewer's hand once with her gloved hand, looking ahead with a small smile. A bus approaching with headlights.
Composition: their hands in the foreground, her face in profile, bus-stop light glow, cold blue evening.
```

### jihyun_breakup — 빈 회의실 창가 · P2 · **신규**
대본 `bond_breakup.rpy:47~55` · 연결: 55행 앞 `$ cg("jihyun_breakup")` · 첨부: 업무복
```
Scene CG "jihyun_breakup". Outfit: OFFICE.
Place/time: the evening after the presentation, an empty meeting room with no documents on the table.
Action: Jihyun stands at the window; her face is faintly reflected in the glass. She has just turned toward the viewer — not her team-leader face, quietly sad but composed.
Composition: wide-ish, empty table in the foreground, city lights outside, cool blue dusk. Lonely.
```

---

## 7. 한서윤 (기존 14 + 신규 5)

대화 시작: 서윤 업무복 첨부 + [한서윤 머리말].

### seoyun_r02 — 서점, 엉뚱한 책 · P2 · 기존
대본 `seoyun_r01_r04.rpy:152` · 기본 진행 · 첨부: 사복
```
Scene CG "seoyun_r02". Outfit: CASUAL — beige open cardigan, gray tank top, long gray ribbed knit skirt, white sneakers.
Place/time: Saturday 2 pm, her favorite bookstore with a book cafe.
Action: Seoyun pulls out a thin essay book she loves (plain cover, no readable title). The viewer, judging by covers, has picked a book with a comically huge title from the next shelf (no readable text). Seoyun looks at his choice with an amused raised eyebrow.
Composition: between tall bookshelves, his hand holding the big book in the foreground, warm bookstore lights.
```

### seoyun_r04 — 북카페, 서윤의 고백 · P1 · 기존
대본 `seoyun_r01_r04.rpy:387` · 기본 진행 · 첨부: 업무복
```
Scene CG "seoyun_r04". Outfit: OFFICE — pale lavender blouse with rolled sleeves, navy belted pencil skirt, navy lanyard ID.
Place/time: Friday 7 pm, the book cafe they promised.
Action: Seoyun has just confessed first. She sets down her cup and looks straight at the viewer, not turning it into a joke this time — calm, a little nervous, sincere.
Composition: across the table, waist-up, bookshelves and warm lamps behind her.
```

### seoyun_r05 — 반으로 가른 과자 · P3 · 기존
대본 `seoyun_r05_r12.rpy:73` · 기본 진행 · 첨부: 사복
```
Scene CG "seoyun_r05". Outfit: CASUAL.
Place/time: the Saturday afternoon after the confession, a cafe table.
Action: a pastry split in half came out uneven; Seoyun reaches for the bigger piece, then stops mid-reach and looks up at the viewer with a caught, playful expression.
Composition: close on the plate and her hand, her face behind, his hand at the edge. Bright afternoon.
```

### seoyun_r07 — 지하철, 어깨에 기댄 세 정거장 · P2 · **신규**
대본 `seoyun_r05_r12.rpy:228~241` · 연결: 241행 앞 `$ cg("seoyun_r07")` · 첨부: 사복
```
Scene CG "seoyun_r07". Outfit: CASUAL.
Place/time: Saturday afternoon, a subway car heading to the neighborhood she used to live in.
Action: Seoyun leans her head on the viewer's shoulder, eyes half closed, a smile that failed to fully form. As the train passes through a tunnel, the dark window opposite reflects the two of them.
Composition: side view from the viewer's shoulder, her hair spilling onto his gray knit sleeve, the reflection in the window as a second layer, route map strip above (no readable text). Quiet, tender, slightly sad.
```

### seoyun_r08 — 작업실의 아침 · P3 · 기존
대본 `seoyun_r05_r12.rpy:284` · 함께 머문 경우 · 첨부: 생활복
```
Scene CG "seoyun_r08". Outfit: HOME — pale pink satin pajama shirt and shorts.
Place/time: Sunday morning, the small kitchenette of Seoyun's private studio.
Action: Seoyun pushes a nicely toasted slice of bread onto the viewer's plate; he has split his own slice in half to give back. She laughs softly at the exchange.
Composition: small table, his hand holding the half slice, her sleepy amused face, morning sun through studio windows with books and design boards.
```

### seoyun_r10 — 케이크 바꿔 먹기 · P3 · 기존
대본 `seoyun_r05_r12.rpy:461` · 기본 진행 · 첨부: 사복
```
Scene CG "seoyun_r10". Outfit: CASUAL.
Place/time: Saturday afternoon, the familiar book cafe.
Action: they each spooned a bite of their cake onto the other's plate. The viewer just ate the sour lemon cake (his hand reaching for a water glass); Seoyun tasted his chocolate cake and is staring at her own plate in betrayal, then laughing.
Composition: table with two cakes, her face lit with laughter, cozy cafe light.
```

### seoyun_r11 — 다리 아래 바람 · P2 · 기존
대본 `seoyun_r05_r12.rpy:593` · 다리 산책을 고른 경우 · 첨부: 사복
```
Scene CG "seoyun_r11". Outfit: CASUAL with the cardigan fluttering.
Place/time: Sunday 6:30 pm, walking under a bridge by the river.
Action: wind blows between the railings and they stop for a moment. Seoyun holds her hair back with one hand, looking at the railing, then turns her head back to the viewer, softened ("I can hear you fine even without the wind").
Composition: medium shot under the bridge, river and sunset sky beyond, strands of her hair in the wind.
```

### seoyun_r12 — 캐리어와 비상계단 · P2 · **신규**
대본 `seoyun_r05_r12.rpy:637~646` · 연결: 642행 앞 `$ cg("seoyun_r12")` · 첨부: 업무복
```
Scene CG "seoyun_r12". Outfit: OFFICE (with a light trench coat over her arm).
Place/time: Monday morning, the company emergency staircase before her four-day business trip.
Action: Seoyun leans against the handle of her rolling suitcase and, without a reason, straightens the viewer's shirt collar with one hand, looking up at him with a soft, reluctant smile.
Composition: close two-shot from his eye level, her hand at his collar (navy suit, white shirt) in the foreground, suitcase beside her, dim stairwell with a green exit sign.
```

### seoyun_r12b — 서점 앞, 가방 깊숙이 넣은 휴대폰 · P3 · **신규**
대본 `seoyun_r05_r12.rpy:656~658` · 연결: 656행 앞 `$ cg("seoyun_r12b")` · 첨부: 특별복
```
Scene CG "seoyun_r12b". Outfit: SPECIAL DATE OUTFIT — long black coat, gray knit top with ruffled collar, black leather pants, black boots, sunglasses pushed up on her head.
Place/time: Friday 7 pm, in front of the bookstore after her business trip.
Action: the moment she arrives, Seoyun pushes her phone deep into her bag and looks up at the viewer's face instead of a screen, with a warm, tired smile.
Composition: knee-up, bookstore window glowing behind her, evening street.
```

### seoyun_r13 — 덮은 수첩 · P1 · 기존
대본 `seoyun_r13_e01.rpy:50` · 기본 진행 · 첨부: 업무복
```
Scene CG "seoyun_r13". Outfit: OFFICE.
Place/time: Monday 7 pm, a cafe they promised to talk at.
Action: Seoyun closes her notebook. Only two cups remain on the table. She looks at the viewer without her usual joke: honest, a little fragile ("I want to keep seeing you").
Composition: across the table, waist-up, the closed notebook under her hand, muted evening light.
```

### seoyun_r14 — 찬바람, 주머니에 넣은 손 · P2 · **신규**
대본 `seoyun_r13_e01.rpy:111~115` · 연결: 111행 앞 `$ cg("seoyun_r14")` · 첨부: 업무복 (+ 코트)
```
Scene CG "seoyun_r14". Outfit: OFFICE with a dark coat on top.
Place/time: Monday evening, outside the cafe, cold wind.
Action: Seoyun almost links her arm with the viewer's out of habit, then sees the client company building across the street and puts her hand into her coat pocket instead. A brief smile that disappears quickly.
Composition: medium shot, the tall client building lit across the street, her hand going into her pocket, his arm (navy suit sleeve) at the edge. Cold blue evening.
```

### seoyun_r16 — 엘리베이터 앞 팔짱 · P1 · 기존
대본 `seoyun_r13_e01.rpy:334` · 서윤 본편 · 첨부: 업무복
```
Scene CG "seoyun_r16". Outfit: OFFICE.
Place/time: pitch day evening, in front of the elevators at the client company.
Action: Seoyun has just answered her ex-husband (a man in a suit, only a blurred back view in the background). She turns away from him, walks to the viewer and links her arm through his, calm and light-hearted ("Let's go").
Composition: her arm through his (navy suit sleeve) in the foreground, her relieved face, the blurred man behind, elevator lights.
```

### seoyun_e01 — 북카페, 먼저 내민 책 · P2 · 기존
대본 `seoyun_r13_e01.rpy:409` · 서윤 결말 · 첨부: 사복
```
Scene CG "seoyun_e01". Outfit: CASUAL (early summer).
Place/time: about half a year later, a day off, afternoon at the familiar book cafe.
Action: Seoyun strokes the cover of the finished photo booklet (plain cover, no readable title) with her palm; after reading the first page she pushes the booklet toward the viewer before her own cup, smiling ("I laughed here — guess why").
Composition: across the table, warm summer light through the window, books around.
```

### seoyun_sp1 — 자정의 낭독 (전화) · P2 · 기존
대본 `special_scenes.rpy:142` · 특별 장면, 주인공 없음 · 첨부: 생활복
```
Scene CG "seoyun_sp1". Outfit: HOME (satin pajamas).
Place/time: weeknight, midnight, Seoyun's room on the phone with the viewer.
Action: under a bedside lamp, Seoyun sits against pillows, a thin book open in her lap, reading aloud softly into the phone held to her ear. A calm voice and face he has never seen.
Composition: no other person in frame, intimate medium shot, warm lamp in a dark room. Non-explicit, quiet.
```

### seoyun_sp2 — 출장 짐 싸기 · P2 · 기존
대본 `special_scenes.rpy:162` · 특별 장면 · 첨부: 사복
```
Scene CG "seoyun_sp2". Outfit: CASUAL.
Place/time: Sunday 11 pm, Seoyun's studio.
Action: Seoyun folds shirts into a small suitcase, laughing at her own joke; the viewer's hand passes her another folded shirt. Her phone lies screen-down out of reach.
Composition: suitcase on the floor between them, studio lamp light, design sketches on the walls.
```

### seoyun_x01 — 와인 잔 두 개 · P1 · 기존
대본 `xmas_scenes.rpy:214` · 서윤 크리스마스 · 첨부: 사복
```
Scene CG "seoyun_x01". Outfit: CASUAL (cardigan).
Place/time: December 24th evening, Seoyun's studio with a small heater glowing.
Action: Seoyun slowly polishes two wine glasses side by side on the work table. On a chair, her cardigan is hung over the viewer's coat.
Composition: medium shot, warm heater glow, wine bottle, cold window with city lights. Gentle and a little emotional.
```

### seoyun_x01b — 크리스마스 아침 · P2 · 기존
대본 `xmas_scenes.rpy:248` · 크리스마스 진엔딩 경로 · 첨부: 생활복
```
Scene CG "seoyun_x01b". Outfit: HOME (satin pajamas).
Place/time: December 25th morning, Seoyun's studio, the heater off but not cold.
Action: Seoyun wakes first under a blanket on the studio sofa, smiling sleepily at the viewer ("let's have cake for breakfast"). Two empty wine glasses on the work table.
Composition: viewer's eye level, blanket in the foreground, soft winter morning light. Non-explicit, cozy.
```

### seoyun_x02 — 1월 카페, 농담 없는 눈 · P2 · 기존
대본 `xmas_after.rpy:72` · 크리스마스 후 · 첨부: 겨울
```
Scene CG "seoyun_x02". Outfit: WINTER — dark navy coat, lavender scarf.
Place/time: a January weekday evening, a window seat in a cafe in front of the office.
Action: Seoyun puts down her latte and looks straight at the viewer without any joke — a vulnerable, steady gaze. The client building visible through the window.
Composition: across two lattes, waist-up, cold blue window light and warm cafe light on her face.
```

### seoyun_breakup — 작업실 앞 계단, 따지 않은 캔커피 · P2 · **신규**
대본 `bond_breakup.rpy:89~98` · 연결: 89행 뒤 `$ cg("seoyun_breakup")` · 첨부: 사복
```
Scene CG "seoyun_breakup". Outfit: CASUAL.
Place/time: Wednesday night, the stairs outside Seoyun's studio; she hasn't opened the door.
Action: Seoyun sits on the steps holding an unopened canned coffee, then holds it out to the viewer, no trace of her usual teasing.
Composition: viewer standing below, her on the stairs under a single entrance light, dark night. Quiet and sad.
```

---

## 8. 차유진 (기존 14 + 신규 5)

대화 시작: 유진 업무복 첨부 + [차유진 머리말].

### yujin_r02 — 작은 전시실 · P2 · 기존
대본 `yujin_r01_r04.rpy:83` · 기본 진행 · 첨부: 사복
```
Scene CG "yujin_r02". Outfit: CASUAL — oversized sage-green cable-knit cardigan, white shirt collar, cream high-waist wide pants, brown loafers.
Place/time: Saturday 2 pm, a small gallery room.
Action: Yujin walks along the wall and stops in front of one painting (a warm-colored room with a slightly crooked empty chair). She looks at it with quiet wonder, starting to reach for her notebook.
Composition: from slightly behind and beside her, the painting large in frame, soft gallery spotlights.
```

### yujin_r04 — 덮은 메뉴판 · P1 · 기존
대본 `yujin_r01_r04.rpy:269` · 기본 진행 · 첨부: 업무복
```
Scene CG "yujin_r04". Outfit: OFFICE — open cream cable-knit cardigan, white blouse, charcoal pencil skirt, navy lanyard ID.
Place/time: Friday 7 pm, the cafe they promised.
Action: Yujin closes the menu in front of her and, before greeting, takes one deep breath — about to say something important, nervous but determined, fingers on the menu corner.
Composition: across a small table, waist-up, warm cafe light reflecting on her glasses.
```

### yujin_r07 — 떡볶이와 물잔 · P3 · 기존
대본 `yujin_r05_r08.rpy:249` · 기본 진행 · 첨부: 사복
```
Scene CG "yujin_r07". Outfit: CASUAL.
Place/time: Saturday evening, a small tteokbokki restaurant.
Action: two plates of the same tteokbokki, one mild and one spicy. Yujin slides a glass of water in front of the viewer, who hasn't even taken his first bite; she smiles teasingly.
Composition: table top with steam, her hand pushing the water glass, his chopsticks at the bottom. Warm restaurant light.
```

### yujin_r07b — 무인 사진관 · P2 · **신규**
대본 `yujin_r05_r08.rpy:255~262` 서술(사진관) · 연결: 255행 뒤 `$ cg("yujin_r07b")` · 첨부: 사복
```
Scene CG "yujin_r07b". Outfit: CASUAL.
Place/time: Saturday night, inside a small self-service photo booth near a crosswalk.
Action: Yujin, who already paid for two, leans close to the viewer in front of the booth camera, flustered but smiling, holding a little prop; the flash light reflects on her glasses.
Composition: from the booth camera's point of view looking at her (the viewer only as a shoulder and arm at the edge), ring light, colorful curtain. Playful, slightly shy.
```

### yujin_r08 — 커튼과 아침 그림자 · P3 · 기존
대본 `yujin_r05_r08.rpy:319` · 함께 머문 경우 · 첨부: 생활복
```
Scene CG "yujin_r08". Outfit: HOME — oversized white button-up shirt, black leggings.
Place/time: Sunday morning, Yujin's apartment by the window.
Action: Yujin opens one curtain a little; the viewer opens the other side. Morning light draws the same shadow on the windowsill as in her painting from the day before. She points at it, delighted.
Composition: window between them, his hand on the curtain edge, warm golden morning light, plants and art supplies.
```

### yujin_r10 — 전시 티켓 · P3 · 기존
대본 `yujin_r09_r12.rpy:165` · 기본 진행 · 첨부: 사복
```
Scene CG "yujin_r10". Outfit: CASUAL.
Place/time: Saturday afternoon, a neighborhood cafe.
Action: Yujin opens her personal notebook; an old exhibition ticket (no readable text) slips out of the inner pocket. She holds it up, a little embarrassed that she kept it.
Composition: close over the table, notebook and ticket in focus, her shy face behind, a new pencil beside his cup.
```

### yujin_r11 — 음악 기기와 컵 두 개 · P3 · 기존
대본 `yujin_r09_r12.rpy:277` · 기본 진행 · 첨부: 생활복
```
Scene CG "yujin_r11". Outfit: HOME.
Place/time: Sunday evening, Yujin's apartment.
Action: Yujin clears space next to a small music player and brings two cups; the viewer writes the name of a song he picked on a slip of paper (no readable text). She glances at the watch on his wrist — the same watch she drew.
Composition: low table, his hand writing and the watch visible, her face looking down at it, warm lamp light.
```

### yujin_r12 — 고양이 가면의 '창가' 부스 · P1 · **신규**
대본 `yujin_r09_r12.rpy:347~352` · 연결: 347행 뒤 `$ cg("yujin_r12")` · 첨부: 사복
```
Scene CG "yujin_r12". Outfit: CASUAL — but her face is hidden by a cute cat mask; keep her silver-white bob, gold hairpin and glasses-free mask look recognizable from her hair.
Place/time: Sunday afternoon, a small indie zine/illustration fair; a corner booth with window-themed postcards.
Action: the masked artist (Yujin) freezes when the viewer picks up one of her postcards; she hurriedly writes something on the back of the postcard (no readable text), shoulders stiff with embarrassment. A line of visitors admiring the art.
Composition: viewer across the booth table, his hand holding a postcard in the foreground, many soft-lit window illustrations displayed. Funny and sweet.
```

### yujin_r12b — 평소와 다른 소매 · P3 · **신규**
대본 `yujin_r09_r12.rpy:436~439` · 연결: 436행 앞 `$ cg("yujin_r12b")` · 첨부: 특별복
```
Scene CG "yujin_r12b". Outfit: SPECIAL DATE OUTFIT — cream jacket with brown trim, beige top, long brown plaid skirt, sheer tights, brown ankle boots.
Place/time: Thursday evening, a restaurant after their reunion.
Action: Yujin looks down at the sleeve of her unusual dress-up outfit, fiddling with it, then lowers her hand and meets the viewer's eyes with a shy brave smile.
Composition: across the table, waist-up, warm restaurant light glinting on her glasses.
```

### yujin_r13 — 반쯤 덮은 노트북 · P1 · **신규**
대본 `yujin_r13_e01.rpy:11~14` · 연결: 14행 앞 `$ cg("yujin_r13")` · 첨부: 업무복
```
Scene CG "yujin_r13". Outfit: OFFICE.
Place/time: Friday morning, an empty meeting room before the final review.
Action: Yujin has half-closed her laptop (a team chat was on screen); her fingertips gripping the lid have gone white. Her face is pale behind her glasses, eyes lowered, holding in panic.
Composition: close on her hands on the laptop lid, her face above, cold gray light from the window. Anxious.
```

### yujin_r16 — "제가 그렸습니다" · P1 · 기존
대본 `yujin_r13_e01.rpy:333` · 유진 본편 · 첨부: 업무복
```
Scene CG "yujin_r16". Outfit: OFFICE.
Place/time: pitch day, the client's big boardroom, Q&A.
Action: Yujin stands beside the presentation screen gripping the remote, knuckles white, but she lifts her head and speaks: "That account is mine too." Trembling yet brave.
Composition: viewer's view from the front row, Yujin standing tall by the screen (design on screen, no text), judges blurred in the foreground.
```

### yujin_e01 — 기록집과 접지 초안 · P2 · 기존
대본 `yujin_r13_e01.rpy:419` · 유진 결말 · 첨부: 생활복
```
Scene CG "yujin_e01". Outfit: HOME (early summer).
Place/time: about half a year later, an early-summer day off, Yujin's apartment.
Action: the viewer hands her a small finished photo booklet; Yujin places it next to an old folded draft she once saw, comparing them side by side with a moved, happy face.
Composition: desk top with both booklets (no readable text), his hand at the edge, bright summer window light.
```

### yujin_o02 — 컵 안의 빛 · P2 · 기존
대본 `yujin_optional.rpy:100` · O02에서 손 그림자를 고른 경우 · 첨부: 사복
```
Scene CG "yujin_o02". Outfit: CASUAL.
Place/time: Saturday afternoon, the same cafe.
Action: the viewer moves his hand so a bright line of light returns inside a glass cup; Yujin quickly sketches the tip of his hand's shadow on her paper, smiling in concentration ("keep your hand still").
Composition: close on the table — glass cup, light and shadow, his hand (gray knit sleeve), her pencil and sketchbook, her face above. Warm sunlight.
```

### yujin_sp1 — 벤치 위의 손 스케치 · P2 · 기존
대본 `special_scenes.rpy:105` · 특별 장면 · 첨부: 사복
```
Scene CG "yujin_sp1". Outfit: CASUAL.
Place/time: Saturday afternoon, a park bench.
Action: Yujin draws the viewer's hand resting on the bench back in the sketchbook on her knees, side profile completely focused.
Composition: his hand on the bench back in the foreground, Yujin in profile with the sketchbook, dappled sunlight through trees.
```

### yujin_sp2 — 서른 장의 뒷모습 · P2 · 기존
대본 `special_scenes.rpy:119` · 특별 장면 · 첨부: 생활복
```
Scene CG "yujin_sp2". Outfit: HOME.
Place/time: Sunday night, Yujin's apartment.
Action: Yujin pushes her laptop toward the viewer; the screen shows a grid of about thirty thumbnail sketches, all the back view of the same man (simple silhouettes). She grips her sleeve nervously, cheeks red.
Composition: laptop facing the viewer, her anxious face over the screen, lamp light in a dark room.
```

### yujin_x01 — 처음 그린 얼굴 · P1 · 기존
대본 `xmas_scenes.rpy:169` · 유진 크리스마스 · 첨부: 생활복
```
Scene CG "yujin_x01". Outfit: HOME (cardigan over the white shirt allowed, same colors).
Place/time: December 24th late afternoon, a desk by Yujin's window.
Action: Yujin turns her sketchbook around and holds it out: a pencil portrait of a man sitting by a window, seen from the front for the first time (face drawn softly and partly cropped by the angle so it is not a clear face), a small signature mark in the corner (no readable letters). Low winter sun on her cheek and glasses.
Composition: sketchbook toward the viewer, her shy proud face behind it, orange winter light.
```

### yujin_x01b — 크리스마스 아침 연필 · P2 · 기존
대본 `xmas_scenes.rpy:191` · 크리스마스 진엔딩 경로 · 첨부: 생활복
```
Scene CG "yujin_x01b". Outfit: HOME.
Place/time: December 25th morning, Yujin's room, snow has stopped.
Action: wrapped in a blanket, Yujin is already holding a pencil and sketchbook, peeking at the viewer over it ("don't move — it's the morning light").
Composition: viewer's eye level from the bed, blanket in the foreground, bright snowy morning light on her glasses. Non-explicit, cozy.
```

### yujin_x02 — 1월 복도 끝 창문 · P2 · 기존
대본 `xmas_after.rpy:49` · 크리스마스 후 · 첨부: 업무복
```
Scene CG "yujin_x02". Outfit: OFFICE.
Place/time: a January weekday at 4:10 pm, the window at the end of the third-floor corridor.
Action: Yujin rests her sketchbook on the windowsill to show the viewer the first page: two hands overlapping under a meeting table, pencil drawing (no readable title). Short winter sunset light.
Composition: from beside her at the window, the sketchbook in focus, orange light on the floor and walls.
```

### yujin_breakup — 접힌 메모 · P2 · **신규**
대본 `bond_breakup.rpy:67~79` · 연결: 79행 앞 `$ cg("yujin_breakup")` · 첨부: 업무복
```
Scene CG "yujin_breakup". Outfit: OFFICE.
Place/time: Friday 4:10 pm, the window at the end of the third-floor corridor.
Action: Yujin presses a folded memo into the viewer's hand without opening it and lays her hand on the back of his hand once, as if saying "don't read it now". She looks at him, eyes glistening behind her glasses.
Composition: their hands and the folded note in the foreground, her face above, the evening light crossing the floor and climbing the wall.
```

---

## 9. SD 코믹 컷 13장 (기존, 모두 다시)

SD 컷은 **새 대화**에서 한다. 첫 메시지에 SD 기준(`heroine-sd-v001`)과 해당 히로인 업무복 입상을 붙이고 아래 머리말을 보낸다.
```
You will draw short comedic SD (super-deformed, chibi, about 2.5 heads tall) cut-ins for a Korean office-romance visual novel, matching the attached SD sample's style: thick clean outlines, flat bright colors, big expressive eyes, simple comic effects (sweat drops, sparkles, motion lines, steam puffs).
Characters must keep their hair color, hairstyle, eye color and outfit from the attached sprites. The male lead appears only from behind as a faceless chibi or only as a hand — never his face.
Wide 16:9, simple soft background. No text, no letters, no speech bubbles. Reply "OK".
```

| ID | 대본 | 인물·의상 | 장면 (그대로 붙여 넣기) |
|---|---|---|---|
| ria_sd_c01 | `common.rpy:33` | 리아·업무복 | `SD "ria_sd_c01": first day at a pop-up venue. Ria and the male lead (back view) stand on opposite sides and both point at the SAME direction sign at the same moment; Ria bursts out laughing "pfft!" with sparkles.` |
| seoyun_sd_c04 | `common.rpy:237` | 서윤·업무복 | `SD "seoyun_sd_c04": Seoyun at the shared table, caught off guard, getting up with her cup and turning her head back with a sly grin, a little "caught!" sweat drop.` |
| common_sd_c05 | `common.rpy:307` | 네 명·업무복 | `SD "common_sd_c05": four heroines at a cafe table reacting to the male lead's notebook title — Jihyun deadpan with a water cup, Yujin pretending to faint "can't go home", Seoyun laughing, Ria raising her hand "I haven't voted yet!".` |
| ria_sd_r02 | `ria_r02_r04.rpy:7` | 리아·업무복 | `SD "ria_sd_r02": Ria reading a "closed today" sign on a shop door (draw a blank sign) for the third time, shocked face, phone map in hand, dramatic gloom lines.` |
| ria_sd_r06 | `ria_r05_r08.rpy:218` | 리아·업무복 | `SD "ria_sd_r06": night alley, Ria leaning in for a kiss when a taxi's high beams flash; she jumps back in panic, both startled with big "!" marks.` |
| ria_sd_r09 | `ria_r09_r12.rpy:17` | 리아·업무복 | `SD "ria_sd_r09": Korean BBQ team dinner; under the table Ria's sneaker taps the male lead's ankle while she innocently flips meat with tongs, Seoyun suspicious in the background.` |
| jihyun_sd_r06 | `jihyun_r05_r12.rpy:113` | 지현·업무복 | `SD "jihyun_sd_r06": a tiny model-parts shop; the friendly old shop owner hands a small free gift bag, Jihyun turns bright red to the ears with steam puffs.` |
| jihyun_sd_r12 | `jihyun_r05_r12.rpy:787` | 지현·업무복 | `SD "jihyun_sd_r12": hotel corridor at night, elevator "ding" — Jihyun and the male lead (back view) each jump one step apart, Jihyun clutching a canned coffee, heart-attack face.` |
| seoyun_sd_r02 | `seoyun_r01_r04.rpy:178` | 서윤·사복 | `SD "seoyun_sd_r02": bookstore; Seoyun tries to hide her blushing face behind a book, then lowers it again, flustered with little hearts.` |
| seoyun_sd_r09 | `seoyun_r05_r12.rpy:401` | 서윤·업무복 | `SD "seoyun_sd_r09": restaurant; Seoyun imagining the male lead's "window view" as just a line of hanging towels in a thought cloud, laughing.` |
| yujin_sd_r02 | `yujin_r01_r04.rpy:90` | 유진·사복 | `SD "yujin_sd_r02": gallery; Yujin covers the title plate under a painting with her hand, finger to her lips "no hints today~", playful.` |
| yujin_sd_r05 | `yujin_r05_r08.rpy:86` | 유진·사복 | `SD "yujin_sd_r05": park bench; Yujin leaning in for a kiss jumps away at a bicycle bell ringing behind her, glasses askew, both laughing.` |
| yujin_sd_r07 | `yujin_r05_r08.rpy:265` | 유진·생활복 | `SD "yujin_sd_r07": Yujin's room; she covers her whole face with both hands, ears burning red, realizing the male lead is a fan of her secret art account.` |

---

## 10. 타이틀 키 비주얼 — title_keyvisual · P1 · 기존

연결 `screens.rpy:328`, `desktop_title.rpy:113` · 첨부: 네 명 업무복 4장
```
Visual-novel TITLE KEY VISUAL in exactly the art style of the attached sprites (thin clean outlines, matte cel shading). Wide 16:9.
The four adult heroines from the attached sprites, each identical to her sprite and in office outfits, stand together on an office rooftop just after work at blue hour, city lights turning on, a few office windows still lit:
Kang Ria front-center leaning forward with a bright wave (blonde high ponytail, blue scrunchie); Baek Jihyun to the left with arms loosely crossed and a small confident smile (long crimson hair); Cha Yujin to the right holding a sketchbook to her chest, glasses catching the light (silver-white bob, one gold hairpin); Han Seoyun slightly behind, hair moving in the wind, teasing half-smile (long wavy blue-black hair, no colored streaks, beauty mark under left eye).
Leave the upper-left third as calm sky for the game logo. Warm sunset rim light, cool blue sky. No text, no logo, no watermark.
```

---

## 11. 받은 뒤

- 기존 슬롯(A·C·D 76장): 승인본을 1920×1080 JPEG로 `Source/game/images/cg/<ID>.jpg`에 덮어쓰면 바로 나온다. 지금 `art_stage.rpy`는 1280×720 그림을 키워 쓰므로 1920×1080으로 바꾸면 더 선명해진다. `ART_RUNTIME.json`에 출처·해시를 갱신한다.
- 신규(B 23장): 승인 뒤 각 블록의 "연결" 위치에 `$ cg("<ID>")`를 넣는다. 장소가 바뀌면 CG가 자동으로 내려가므로, 연결 줄이 같은 location 안에 있는지 확인한다. 회상 갤러리(`gallery.rpy`)에도 추가해야 한다.
- 대화창이 하단을 가리므로 손·책·카드 같은 핵심 소품이 화면 아래 1/4에 몰리지 않았는지 본다.
