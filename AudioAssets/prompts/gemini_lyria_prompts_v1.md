# 〈퇴근 후, 우리〉 Gemini(Lyria) BGM 생성 프롬프트 v1

작성 2026-12-07. 곡 목록·파일명은 [`../bgm_manifest.csv`](../bgm_manifest.csv), 음악 방향은 [`Docs/audio/BGM_음악디자인_v1.md`](../../Docs/audio/BGM_음악디자인_v1.md)를 따른다.

> **이 문서의 상태:** 프롬프트만 작성했다. 이 작업에서 실제 음원은 하나도 생성하지 않았다.
> 작업 환경에서 Gemini API의 모델 목록 조회는 성공했다(`lyria-3.5`, `lyria-3-pro-preview`, `lyria-3-clip-preview`, `lyria-realtime-exp`가 보임). 그러나 공식 문서·약관·가격 페이지에는 접속하지 못해 길이 제한·출력 형식·과금·상업 이용 조건을 확인하지 못했다. 생성 비용이 사용자 계정에 청구될 수 있으므로, 사용자 지시 없이 생성 요청을 보내지 않았다.

## 0. 사용 방법

1. **먼저 메인 테마(`main_title`)만** 만든다. 마음에 드는 결과가 나오면 그 곡을 기준으로 나머지를 만든다. 히로인 테마 4곡 → 자주 나오는 일상곡(`office_work`, `after_work`, `date`) → 나머지 순서를 권장한다(매니페스트의 우선순위 A→B→C).
2. 한 곡당 기본 프롬프트로 **2~4개 후보**를 받는다. 가장 나은 후보가 기준 미달이면 아래 '개선 프롬프트' 중 문제에 맞는 문장을 기본 프롬프트 **뒤에 덧붙여** 다시 생성한다. 기본 프롬프트를 통째로 바꾸지 않는다(곡 간 통일성 유지).
3. 받은 파일은 이름을 바꾸지 말고 `AudioAssets/originals/<bgm_id>_<YYYYMMDD>_<후보번호>_<원래파일명>`으로 저장한다. 예: `main_title_20261208_02_lyria_out.wav`
4. 같은 이름의 메모를 `AudioAssets/licenses/generation_log.csv`에 한 줄 추가한다(서비스·모델·날짜·사용한 프롬프트 번호·구독 플랜). 형식은 [`../licenses/README.md`](../licenses/README.md).
5. 검사·후처리는 `python3 -I Source/tools/audio_pipeline.py inspect ...`부터 시작한다([오디오 시스템 문서](../../Docs/audio/BGM_오디오시스템_v1.md)).

### 모델이 지키지 못할 수 있는 것
- **BPM·조성·박자·길이·반복 지점은 '희망 사항'이다.** 텍스트 프롬프트로 정확한 수치를 보장할 수 없다고 가정한다. 실제 값은 검수에서 측정하고, 크게 다르면 재생성한다(±8 BPM, 같은 성격의 조성이면 허용).
- **메인 모티프를 정확히 재현하지 못한다.** 프롬프트에는 선율의 '모양'(상행·도약·하행)만 말로 적는다. 곡 사이의 연결감은 악기 팔레트·화성 색·믹스 질감으로 확보하고, 모티프 일치는 덤으로 본다.
- **루프:** 모델은 이음매 없는 루프를 만들지 못하는 경우가 많다. "끝이 처음으로 자연스럽게 이어지게"라고 요청하되, 실제 반복은 후처리(반복 지점 탐색 + 크로스페이드)로 만든다.
- **보컬 금지:** 허밍·코러스·말소리가 섞일 수 있다. 섞이면 무조건 재생성한다.
- **작곡가·아티스트·게임 이름을 프롬프트에 넣지 않는다.** 특정인의 스타일 모방 요청은 거절되거나 권리 문제를 만들 수 있다. 장르·악기·질감으로만 묘사한다.

### 모든 프롬프트 끝에 붙이는 공통 문장 (이미 각 프롬프트에 포함됨)
```
Instrumental only: no vocals, no humming, no choir, no whispering, no spoken words, no lyrics.
Background music for dialogue: keep the mid-range (1–4 kHz) uncluttered, no sudden loud hits, no long silences.
Clean, warm, professional studio mix; realistic acoustic instruments; no lo-fi vinyl noise unless asked; no distortion or clipping.
End the piece so that it can loop back smoothly to its beginning.
```

### 공통 개선 문장 (문제 유형별 — 어느 곡에나 덧붙일 수 있음)
| 문제 | 덧붙일 문장 |
|---|---|
| 목소리·허밍이 섞임 | `Absolutely no human voice of any kind. Purely instrumental. If a melody is needed, play it on piano or guitar.` |
| 대사를 가릴 만큼 바쁨 | `Make the arrangement sparser: fewer notes, longer sustained chords, melody only every other phrase, softer drums.` |
| 싸구려 스톡 음악 느낌 | `Avoid generic corporate stock-music clichés: no ukulele, no hand claps, no whistling, no glockenspiel loops. Use richer jazz-influenced harmony (maj7, 9th, 11th chords) and expressive, human timing.` |
| 너무 웅장·자극적 | `Keep it intimate and small: no big drums, no cymbal crashes, no orchestral swells, no risers or drops.` |
| 악기 음질이 인공적 | `Use natural, high-quality instrument tones: real-sounding piano with soft hammers, warm round bass, natural room reverb. No harsh synthetic timbres.` |
| 멜로디가 기억에 안 남음 | `Give it one clear, singable main melody that repeats twice with a small variation, played by piano. Simple rhythm, mostly stepwise with one expressive leap upward.` |
| 반복이 지루함 | `Structure: A (8 bars) – A' (8 bars, melody varied) – B (8 bars, new harmony) – A'' (8 bars, thinner texture) and return.` |
| 끝이 갑자기 끊기거나 페이드아웃 | `Do not fade out and do not end with a final ritardando or big ending chord; keep the groove steady to the last bar.` |
| 다른 곡들과 톤이 다름 | `Match the sound palette of a modern Korean office-romance soundtrack: grand piano, Rhodes electric piano, nylon or steel acoustic guitar, round jazz bass, soft brushed drums, light strings. Warm, polished, slightly nostalgic.` |
| 클리핑·과한 음압 | `Leave headroom: moderate overall loudness, gentle dynamics, no heavy compression or limiting.` |

---

## 1. 메인 타이틀 — `main_title` 「퇴근 후, 우리」

**기본 프롬프트**
```
Main title theme for "After Work, With You", a Korean visual novel about an office romance between adult coworkers at a branding agency in Seoul. The title screen shows the city at dusk through an office window. Mood: the relief of finishing a long workday and the quiet excitement of meeting someone you like after work — warm, sophisticated, gently nostalgic, hopeful.
Genre: modern city-pop ballad with acoustic pop warmth. Tempo around 84 BPM, 4/4, D major.
Instruments: grand piano carrying the main melody, Rhodes electric piano chords, nylon-string guitar arpeggios, round fretless-style jazz bass, soft brushed drums, a small string section that enters in the second half.
Melody: a memorable, singable theme. It begins on the tonic, rises through the major triad to the sixth degree, then sighs down to the fifth; the answering phrase climbs to the high tonic before resolving. State the theme on piano, then repeat it with strings and fuller harmony.
Harmony: lush jazz-pop chords (maj7, add9, sus4), smooth voice leading, a short bridge that moves to the relative minor and returns.
Arrangement density: medium; spacious enough to sit under a title menu.
Structure: short 4-bar intro, theme A, theme A with strings, bridge B, theme A softly, then continue so the ending flows back into the start.
Instrumental only: no vocals, no humming, no choir, no whispering, no spoken words, no lyrics.
Clean, warm, professional studio mix; realistic acoustic instruments; no distortion or clipping. Around 2 minutes 30 seconds. End the piece so that it can loop back smoothly to its beginning.
```
**개선 프롬프트(결과가 평범하거나 기억에 남지 않을 때)**
```
Same piece, but make the main melody more distinctive and emotional: clear 8-bar phrase, the upward leap to the sixth on the second beat of bar 1, a held note at the end of bar 2, and a higher climax in bar 6. Keep drums very soft until the second chorus. Avoid generic corporate stock-music clichés: no ukulele, no hand claps, no whistling. Richer harmony with maj7 and 9th chords. Instrumental only, no voice of any kind.
```

## 2. 강리아 테마 — `theme_ria` 「지도에 없는 저녁」

캐릭터 근거: 28세 캠페인 매니저, 주인공과 동갑. 밝은 분위기 메이커, 마음에 든 장소를 지도에 저장, 먼저 다가오는 친근함 → 조용히 함께 쉬고 싶은 진지한 애정. 비밀: 이직 면접(밝음 아래의 고민).

**기본 프롬프트**
```
Character theme for Ria, a cheerful 28-year-old campaign manager in a Korean office-romance visual novel. She is the friendly mood-maker of the team who saves favorite neighborhood spots on her phone map and always suggests where to go next — but underneath the brightness there is a sincere, quiet affection, and she wants someone to simply rest with.
Mood: bright, warm, playful forward momentum in the first half; softer and more tender in the second half.
Genre: acoustic city pop. Tempo around 112 BPM, 4/4, G major.
Instruments: strummed steel-string acoustic guitar, Rhodes electric piano, piano melody, warm bass, light shaker and a soft, tight drum kit.
Melody: catchy and friendly, bouncing upward with small skips, ending phrases with a smile-like upward turn. In the second half, the same melody returns slower in feel on solo piano with the drums dropped out, as if she finally sits down and breathes.
Harmony: bright major with jazz color (maj7, 6/9), occasional borrowed iv minor chord for a hint of hidden worry.
Arrangement: medium density, never busy; leave room for dialogue.
Instrumental only: no vocals, no humming, no choir, no whistling, no hand claps, no spoken words.
Clean, warm, professional studio mix; no distortion. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선 프롬프트**
```
Keep the same style, but make it less like advertising music: fewer strums, more space, a more personal piano melody. The quiet second half should be clearly gentler (drums out, guitar fingerpicked) and then rebuild lightly. No ukulele, no glockenspiel, no hand claps, no voice.
```

## 3. 백지현 테마 — `theme_jihyun` 「결론은 보류」

캐릭터 근거: 30세 사업전략팀 팀장. 결론부터 말하는 단정한 반말, 모든 판단을 혼자 확인하고 책임을 떠안음(비밀: TF 해체 예고를 혼자 막는 중). 사적으로는 문장을 다시 고르고 망설이며, 천천히 하는 조립 취미가 있음.

**기본 프롬프트**
```
Character theme for Jihyun, a composed 30-year-old team leader in a Korean office-romance visual novel. At work she is decisive and precise, carrying every responsibility alone; in private she hesitates, chooses her words again, and enjoys slow, careful hobbies like assembling models.
Mood: controlled, elegant, quietly confident, with a hidden softness and a moment of hesitation.
Genre: smooth jazz / neo-soul. Tempo around 88 BPM, 4/4, B-flat major with Dorian color.
Instruments: Rhodes electric piano, clean muted electric guitar, tight round jazz bass, rim-click and brushed drums, low strings that swell gently in the second section.
Melody: short, exact phrases that finish firmly, like stating a conclusion; in the second section the melody pauses for a beat before continuing, then becomes warmer and more lyrical on piano with a cello answer.
Harmony: sophisticated extended chords (m9, maj9, 11), a precise steady groove that never rushes.
Arrangement: restrained and tidy, low-to-medium density; plenty of space for dialogue.
Instrumental only: no vocals, no humming, no choir, no spoken words.
Polished, warm studio mix, no distortion. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선 프롬프트**
```
Same piece but make the contrast clearer: the first half tighter and more rhythmic (staccato Rhodes, rim clicks), the second half softer and more vulnerable (sustained Rhodes, cello melody, drums reduced to brushes). Avoid sounding like hotel lobby music: use more interesting chord movement and a recognizable melody. No saxophone solo, no voice.
```

## 4. 차유진 테마 — `theme_yujin` 「창가의 스케치」

캐릭터 근거: 27세 브랜드디자인팀 디자이너. 수줍고 존댓말 유지, 3층 복도 끝 창가, 서체 견본·전시 티켓 수집, 익명 일러스트 계정 '창가'의 주인. 준비된 자리에선 정확하게 말하고, 관계에선 먼저 날짜를 정하는 반전.

**기본 프롬프트**
```
Character theme for Yujin, a shy 27-year-old designer in a Korean office-romance visual novel. She sketches by the hallway window in the afternoon light, collects type specimens and exhibition tickets, and secretly runs a popular anonymous illustration account. She speaks softly, but when it matters she states exactly what she wants.
Mood: delicate, curious, light as afternoon sun through a window, with a clear and determined inner line.
Genre: chamber pop waltz. Tempo around 96 BPM in 3/4 time, E major.
Instruments: soft felt piano, nylon-string guitar, pizzicato strings, clarinet, and very sparse glockenspiel accents.
Melody: begins tentatively with small, careful steps on piano; in the second half the clarinet takes the melody with confidence and a clear upward leap, as if she proposes the plan herself.
Harmony: gentle major harmony with added 9ths and colorful passing chords; transparent textures.
Arrangement: light and airy, low density; never sugary or childish.
Instrumental only: no vocals, no humming, no choir, no spoken words.
Clean, intimate studio mix with natural room sound. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선 프롬프트**
```
Same piece, but less childish and less like a music box: remove the glockenspiel loop, keep pizzicato subtle, and give the piano and clarinet a more mature, expressive phrasing. Make the second-half melody noticeably more confident. Keep 3/4 waltz feel. No voice.
```

## 5. 한서윤 테마 — `theme_seoyun` 「시럽은 빼고」

캐릭터 근거: 32세 브랜드전략팀 선임. 관찰과 농담으로 여유 있게 대화를 이끄는 누님, 오래된 재즈 바와 서점 단골, 위스키를 작은 잔으로 음미. 진지한 말을 농담으로 흐리는 습관 → 농담을 멈추고 진심을 말함. 비밀: 전남편이 피칭 상대 담당자.

**기본 프롬프트**
```
Character theme for Seoyun, a witty and self-assured 32-year-old senior brand strategist in a Korean office-romance visual novel. She is a regular at an old jazz bar and a neighborhood bookstore, leads every conversation with relaxed humor, and hides her real feelings behind jokes — until she finally speaks plainly.
Mood: relaxed, mature, elegant late-evening warmth, a little teasing, with sincere tenderness underneath.
Genre: late-night jazz ballad with a slow bossa feel. Tempo around 78 BPM, 4/4, D-flat major.
Instruments: piano trio (piano, upright bass, brushed drums), flugelhorn playing the melody, a soft tenor saxophone pad in the background.
Melody: lazy, behind-the-beat phrasing with playful grace notes in the first half; in the second half the flugelhorn plays the melody straight and simply, without ornaments, like speaking honestly.
Harmony: rich jazz reharmonization (maj7#11, 13th chords, tritone substitutions), smooth and unhurried.
Arrangement: intimate and sparse; no bar crowd noise or glass sounds.
Instrumental only: no vocals, no scat, no humming, no spoken words.
Warm analog-feeling studio mix, no vinyl crackle, no distortion. About 2 minutes 30 seconds. End so it loops back smoothly to the beginning.
```
**개선 프롬프트**
```
Same piece but more memorable and less generic lounge jazz: a clear melodic hook on flugelhorn that repeats, a more distinct contrast between the playful first half and the simple, honest second half. Reduce saxophone. No crowd noise, no voice.
```

## 6. 출근·아침 — `morning` 「편한 신발을 신고 오세요」
```
Morning commute music for a Korean office-romance visual novel: walking to work on a crisp autumn morning, coffee in hand, the start of a new day at a branding agency.
Mood: fresh, light, gently optimistic, not overly energetic.
Genre: light city pop. Tempo around 116 BPM, 4/4, A major.
Instruments: Rhodes electric piano, clean electric guitar cutting rhythm, smooth bass, soft tight drums, bright light strings.
Melody: short friendly motif that rises through a major triad, played on Rhodes and answered by guitar.
Arrangement: medium-light density, steady groove, room for dialogue.
Instrumental only: no vocals, no humming, no choir, no spoken words.
Clean, polished studio mix. About 1 minute 45 seconds. End so it loops back smoothly to the beginning.
```
**개선:** `Less busy and less like a TV commercial: remove slap bass and big drum fills, simplify the guitar to light chops, keep the melody short and repeat it with variation. No whistling, no hand claps, no voice.`

## 7. 사무실 업무 — `office_work` 「GY브랜딩 3층」 (가장 자주 반복되는 곡)
```
Background music for everyday office work in a Korean office-romance visual novel: a modern branding agency floor, laptops, quick meetings, light chatter between coworkers. This track repeats for long periods under dialogue, so it must be unobtrusive and never tiring.
Mood: focused, calm, quietly lively and pleasant.
Genre: lo-fi-influenced jazz pop (clean, not dusty). Tempo around 92 BPM, 4/4, F major.
Instruments: Rhodes electric piano chords, muted clean guitar, soft round bass, gentle brushed lo-fi drum groove, sparse marimba accents.
Melody: minimal — a short two-bar figure that appears only occasionally; mostly chordal texture and groove.
Harmony: relaxed jazz chords (maj7, m9) cycling smoothly without dramatic changes.
Arrangement: low density, consistent energy, no build-ups, no breaks.
Instrumental only: no vocals, no humming, no choir, no spoken words.
Clean, warm studio mix without vinyl noise; no distortion. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Even more minimal and steady: remove marimba, keep the same chord loop with tiny variations, reduce hi-hat brightness, no lead melody for the first 16 bars. It must work as background for hours without fatigue. No voice.`

## 8. 점심·카페 — `lunch_cafe` 「두부 반쪽」
```
Café and lunchtime music for a Korean office-romance visual novel: small neighborhood cafés, bookstore cafés and casual restaurants where coworkers talk about little everyday details.
Mood: relaxed, cozy, conversational, lightly playful.
Genre: bossa nova. Tempo around 120 BPM, 4/4, C major.
Instruments: nylon-string guitar comping, Rhodes electric piano, upright bass, brushed drums, a gentle flute that plays the melody only in the second half.
Melody: simple and charming, mostly stepwise.
Arrangement: low-medium density, conversational space.
Instrumental only: no vocals, no humming, no scat, no spoken words, no café crowd noise.
Clean, warm studio mix. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `More authentic bossa feel: syncopated nylon guitar comping, softer flute, no electronic drums, no crowd ambience. Make the melody more memorable but still relaxed. No voice.`

## 9. 퇴근·저녁 — `after_work` 「퇴근길 신호등」
```
After-work evening music for a Korean office-romance visual novel: leaving the office at dusk, waiting at a crosswalk, walking home or to the park with someone you are starting to like. This is the emotional home of the game's title, "After Work, With You".
Mood: warm, tender, slightly nostalgic, comfortable companionship.
Genre: acoustic pop ballad. Tempo around 90 BPM, 4/4, E-flat major.
Instruments: fingerpicked acoustic guitar, piano melody, warm bass, soft drums with brushes, gentle string pad.
Melody: a gentle melody that rises to the sixth degree and settles on the fifth, like a soft sigh of relief; the second phrase reaches higher.
Harmony: warm major harmony with maj7 and sus chords, one tender turn to the relative minor.
Arrangement: medium-low density, unhurried.
Instrumental only: no vocals, no humming, no choir, no spoken words.
Clean, warm studio mix; no distortion. About 2 minutes 15 seconds. End so it loops back smoothly to the beginning.
```
**개선:** `Make it more intimate and less pop-radio: fewer drums (brushes only), more fingerpicked guitar and piano dialogue, a clearer sighing melody. No voice.`

## 10. 회식·포차 — `night_out` 「2차는 포차」
```
Music for a lively team dinner and a late second round at a Korean street tent bar in an office-romance visual novel. Coworkers celebrate after a rehearsal; two people secretly dating try not to be noticed.
Mood: fun, warm, a little mischievous, with a light undercurrent of "almost caught" tension.
Genre: light funky city pop. Tempo around 104 BPM, 4/4, E minor.
Instruments: clean funk guitar, Rhodes, groovy bass, tight drum kit, soft brass stabs.
Melody: short playful riffs traded between guitar and Rhodes rather than a long melody.
Arrangement: medium density but controlled; no big solos.
Instrumental only: no vocals, no chanting, no crowd noise, no clinking glasses, no spoken words.
Clean, punchy but not loud studio mix. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Reduce brass and drum fills so dialogue stays clear; make the groove more relaxed and warm, less like a dance track. No crowd sounds, no voice.`

## 11. 늦은 밤 — `late_night` 「읽음 표시」
```
Late-night music for a Korean office-romance visual novel: a quiet street or café after dark, a hotel corridor on a business trip, thinking about a message that has been read but not answered.
Mood: calm, introspective, a little lonely but soft.
Genre: chill night jazz. Tempo around 72 BPM, 4/4, A minor.
Instruments: Rhodes with gentle tremolo, upright bass, brushed drums, distant vibraphone.
Melody: sparse, a few notes at a time, with long pauses.
Arrangement: low density, spacious reverb.
Instrumental only: no vocals, no humming, no spoken words.
Clean, warm mix, no vinyl noise. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Slightly warmer and less gloomy: add a major-key color in the second half, keep it sparse. No voice.`

## 12. 집 — `home` 「각자의 집」
```
Music for private home scenes in a Korean office-romance visual novel: each heroine's apartment or studio, cooking together, quiet evenings on the sofa, the comfort of a personal space shared with someone close.
Mood: cozy, intimate, peaceful, softly affectionate.
Genre: soft piano ambient pop. Tempo around 70 BPM, 4/4, F major.
Instruments: felt piano, warm pad, nylon guitar harmonics, very light bass; no drums.
Melody: a slow, simple melody on felt piano, sometimes resting while the pad sustains.
Arrangement: very low density.
Instrumental only: no vocals, no humming, no spoken words.
Clean, close, warm mix. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Make the melody slightly more memorable and the harmony more interesting (maj9, add11), still very calm. No new age clichés, no wind chimes, no voice.`

## 13. 코믹 — `comedy` 「들킬 뻔했다」
```
Comedic music for a Korean office-romance visual novel: two coworkers who are secretly dating almost get caught in the elevator or meeting room, playful teasing and small flustered moments.
Mood: cute, mischievous, light, bouncy — charming rather than slapstick.
Genre: playful staccato jazz. Tempo around 132 BPM, 4/4, B-flat major.
Instruments: pizzicato strings, clarinet, staccato piano, walking upright bass, brushed drums.
Melody: tiptoeing staccato phrases with surprised little pauses.
Arrangement: light density, no cartoon sound effects.
Instrumental only: no vocals, no humming, no spoken words.
Clean studio mix. About 1 minute 30 seconds. End so it loops back smoothly to the beginning.
```
**개선:** `Less cartoonish: no slide whistles, no exaggerated hits, keep it elegant and witty like a romantic comedy film. No voice.`

## 14. 데이트 — `date` 「토요일 오후 두 시」
```
Date music for a Korean office-romance visual novel: a Saturday afternoon date at a small gallery, a bookstore, or a neighborhood street; two adults enjoying each other's company outside the office.
Mood: happy, light, fluttering, warm.
Genre: bossa-tinged acoustic city pop. Tempo around 108 BPM, 4/4, D major.
Instruments: nylon-string guitar, piano melody, light strings, bass, brushed drums, soft flute.
Melody: lilting and memorable, opening with an upward leap to the sixth degree and a gentle step back down — a cheerful relative of the game's main theme.
Arrangement: medium-light density; dialogue-friendly.
Instrumental only: no vocals, no humming, no whistling, no spoken words.
Clean, warm studio mix. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Make it feel more like a real romantic date and less like a commercial: softer drums, more guitar and piano interplay, a sweeter melody. No ukulele, no whistling, no voice.`

## 15. 설렘·긴장 — `heartbeat` 「반 걸음」
```
Music for the moment just before a confession in a Korean office-romance visual novel: standing close, not sure who will speak first, a heartbeat of nervous anticipation.
Mood: fluttering, tender, suspended, hopeful but unresolved.
Genre: minimal piano and strings. Tempo around 76 BPM, 4/4, G major.
Instruments: felt piano, sustained strings, a soft low pulse (bass note or muted piano) that feels like a gentle heartbeat without being a literal heartbeat sound.
Melody: a short rising phrase that repeats and does not fully resolve, leaving the harmony open.
Arrangement: very sparse, lots of space for dialogue and silence.
Instrumental only: no vocals, no humming, no spoken words, no heartbeat sound effect.
Clean, intimate mix. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Keep the tension gentle and romantic, not suspenseful or scary: no dissonant clusters, no horror drones. Leave the final chord open (suspended), not a full cadence. No voice.`

## 16. 고백·감정 절정 — `confession` 「농담 아니야」
```
Emotional climax theme for a Korean office-romance visual novel: after a hard-won company pitch, on the rooftop or in an emergency stairwell at dusk, two adults finally say what they truly feel.
Mood: heartfelt, sincere, moving, cathartic but not melodramatic.
Genre: piano and strings ballad. Tempo around 68 BPM, 4/4, D major.
Instruments: grand piano, string ensemble, solo cello; no drums.
Melody: the game's main theme in its fullest, most emotional form — it rises from the tonic to the sixth, sighs to the fifth, and in the second phrase climbs to the high tonic. Start on solo piano, add cello, then the full strings for the climax, then return to piano.
Harmony: warm diatonic harmony with suspensions and a moving bass line.
Arrangement: begins very sparse and grows to a full but not overwhelming climax; no timpani, no cymbal swells.
Instrumental only: no vocals, no humming, no choir, no spoken words.
Natural, high-quality orchestral mix with room reverb, no clipping. About 2 minutes 45 seconds. End so it loops back smoothly to the beginning.
```
**개선:** `Less cinematic and less epic: smaller string section, more piano, a gentler climax. The melody must be memorable and singable. No choir, no drums, no voice.`

## 17. 성인 로맨스(친밀한 장면) — `intimate` 「불을 끄지 않은 방」

> 프롬프트에는 성적 묘사를 넣지 않았다. 음악 생성 서비스의 금지 정책·성인 등급 게임 사용 조건은 **확인 전**이다([`../licenses/README.md`](../licenses/README.md)).
```
Slow, tender late-night romance music for a mature Korean visual novel: two adults who love each other spend a quiet, intimate night together in a softly lit room.
Mood: warm, sensual in a gentle and tasteful way, affectionate, calm, trusting.
Genre: slow instrumental neo-soul / ambient R&B. Tempo around 64 BPM, 4/4, A-flat major.
Instruments: Rhodes electric piano, warm analog pad, soft sub bass, very light rim and brush pulse.
Melody: minimal; slow Rhodes phrases with long pauses.
Harmony: lush extended chords (maj9, 13, m11), slow changes.
Arrangement: very low density, smooth and continuous, no build-ups.
Instrumental only: no vocals, no breathing sounds, no moaning, no whispering, no humming, no spoken words.
Clean, warm, intimate mix. About 2 minutes 30 seconds. End so it loops back smoothly to the beginning.
```
**개선:** `Less like hotel lounge music and more emotional: a simple tender melody on Rhodes, warmer harmony, slightly slower. Absolutely no human sounds of any kind.`

## 18. 진지한 대화 — `serious_talk` 「할 말이 있어」
```
Music for a serious, honest conversation in a Korean office-romance visual novel: two partners sit down after a misunderstanding to talk through what went wrong and decide what to do next.
Mood: calm, sincere, a little heavy at first, gradually warmer and hopeful.
Genre: piano and cello chamber piece. Tempo around 72 BPM, 4/4, C minor moving to E-flat major in the second half.
Instruments: piano, cello, viola, soft pad.
Melody: a gentle cello line answered by piano, mostly stepwise; the second half resolves into major.
Arrangement: low density, steady, dialogue-friendly.
Instrumental only: no vocals, no humming, no spoken words.
Natural, warm mix. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Less sad and less dramatic; neutral and supportive, like a quiet talk at a café table. Make the shift to major in the second half clear. No voice.`

## 19. 갈등·슬픔 — `conflict` 「답장 없는 밤」
```
Music for conflict and sadness in a Korean office-romance visual novel: a broken promise, hurt feelings, a message left unanswered late at night. The conflict is not resolved yet.
Mood: melancholic, lonely, restrained; not tragic or melodramatic.
Genre: sad solo-piano ballad with distant strings. Tempo around 64 BPM, 4/4, B minor.
Instruments: solo piano, distant soft strings entering in the second half.
Melody: a minor-key variation of a warm theme — it rises to the sixth but falls further than expected; long pauses between phrases.
Arrangement: very sparse.
Instrumental only: no vocals, no humming, no spoken words.
Natural, intimate mix with soft room reverb. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `More restrained and less tear-jerking: fewer notes, no big string swells, keep the hurt quiet. No voice.`

## 20. 피칭 긴장 — `pitch_tension` 「피칭 D-1」
```
Tension music for a high-stakes client pitch in a Korean office-romance visual novel: the night before the pitch in the office and the pitch day itself, when the team's survival is on the line.
Mood: focused, determined, tense but stylish and hopeful.
Genre: modern pop with light orchestral elements. Tempo around 124 BPM, 4/4, D minor.
Instruments: sixteenth-note piano ostinato, staccato strings, muted electric guitar, tight drum kit, subtle synth bass.
Melody: short rhythmic motif derived from a warm theme, compressed and driving.
Arrangement: medium density, steady momentum without epic trailer drums.
Instrumental only: no vocals, no choir, no spoken words.
Clean, punchy, professional mix; moderate loudness, no clipping. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Less like an action movie trailer: no booming drums, no risers or braams, keep it office-sized and elegant. Reduce volume of drums under dialogue. No voice.`

## 21. 크리스마스 — `christmas` 「철수한 트리 아래」
```
Christmas Eve music for a Korean office-romance visual novel: a pop-up event being taken down on December 24th, a small dinner at home, warm lights on a cold winter night with someone you love.
Mood: cozy, sparkling, warm, gently romantic.
Genre: jazz waltz. Tempo around 100 BPM in 3/4 time, F major.
Instruments: piano trio (piano, upright bass, brushes), celesta, soft strings; a very subtle sleigh bell only in the intro.
Melody: an original winter melody in waltz time — do not quote any existing Christmas carol.
Arrangement: medium-low density.
Instrumental only: no vocals, no choir, no humming, no spoken words.
Warm, clean studio mix. About 2 minutes. End so it loops back smoothly to the beginning.
```
**개선:** `Less generic holiday music: remove sleigh bells entirely, no carol quotations, more sophisticated jazz harmony, keep the celesta subtle. No voice.`

## 22. 후일담·좋은 결말 — `epilogue` 「초여름, 우리」
```
Epilogue music for a Korean office-romance visual novel: about half a year later, an early-summer day off, a couple comfortable in their life together after everything they went through.
Mood: bright, peaceful, content, quietly happy.
Genre: warm acoustic pop. Tempo around 96 BPM, 4/4, D major.
Instruments: acoustic guitar, piano, strings, light drums, Rhodes.
Melody: a brighter, relaxed version of the game's main theme — rising to the sixth, resting on the fifth, then completing with a satisfying resolution.
Arrangement: medium density, airy and sunny.
Instrumental only: no vocals, no humming, no whistling, no spoken words.
Clean, warm studio mix. About 2 minutes 15 seconds. End so it loops back smoothly to the beginning.
```
**개선:** `More heartfelt and less like a commercial jingle: softer drums, more space, a clearly singable melody on piano with strings answering. No voice.`

## 23. 관계 종료 결말 — `ending_closed` 「서로의 자리로」
```
Ending music for a bittersweet ending in a Korean office-romance visual novel: two adults part ways without blame and return to being good colleagues.
Mood: bittersweet, gentle, accepting, a little wistful.
Genre: solo piano with light string pad. Tempo around 66 BPM, 4/4, G major with borrowed minor chords.
Instruments: solo piano, faint string pad.
Melody: a warm theme played slowly, ending on an unresolved chord.
Arrangement: very sparse.
Instrumental only: no vocals, no humming, no spoken words.
Natural, intimate mix. About 1 minute 45 seconds. End so it loops back smoothly to the beginning.
```
**개선:** `Less sad: acceptance rather than grief, a hint of warmth in the last phrase. No voice.`

## 24. 크레딧 — `credits` 「퇴근 후, 우리 (엔딩 편곡)」 (반복 안 함)
```
End credits music for "After Work, With You", a Korean office-romance visual novel: a full arrangement of the main title theme that looks back on the whole story with gratitude.
Mood: warm, uplifting, nostalgic, celebratory but gentle.
Genre: full-band city-pop ballad. Tempo around 84 BPM rising to about 92 BPM, 4/4, D major modulating up to E major for the final section.
Instruments: grand piano lead, Rhodes, acoustic and clean electric guitars, bass, drums, full string section.
Melody: the main theme (rising from the tonic to the sixth, sighing to the fifth, climbing to the high tonic), with short quotes of four character motifs in the middle: a bright guitar figure, a tight Rhodes figure, a clarinet waltz figure, and a flugelhorn phrase.
Structure: intro, theme, bridge with character quotes, key change, final theme, gentle ending with a held final chord (this track does not loop).
Instrumental only: no vocals, no humming, no choir, no spoken words.
Clean, polished, professional mix, no clipping. About 3 minutes 15 seconds.
```
**개선:** `Make the key change smoother and the ending more graceful (piano alone for the last bars). Keep character quotes short and recognizable. No voice.`

---

## 부록 A. 히로인 테마 후보 비교용 짧은 프롬프트 (Clip 모델 등 30초 시안)
긴 곡을 만들기 전에 히로인 4명의 분위기를 30초씩 비교하고 싶을 때 쓴다. 각 기본 프롬프트의 첫 두 문장 + `30-second sketch, focus on the main melody and instrumentation.` + 공통 문장.

## 부록 B. 재생성 판단 기준 (요약)
- 목소리·말소리·허밍 → 즉시 재생성.
- 장르·분위기가 장면과 다름 → 개선 프롬프트로 재생성.
- 좋은데 BPM/조성이 다름 → 다른 곡과 어울리면 수용, 매니페스트에 실제 값 기록.
- 좋은데 이음매가 어색 → 재생성하지 말고 후처리(반복 구간 + 크로스페이드) 시도.
- 상세 검수표는 [`Docs/audio/BGM_음악디자인_v1.md` 6절](../../Docs/audio/BGM_음악디자인_v1.md#6-음원-검수-기준).
