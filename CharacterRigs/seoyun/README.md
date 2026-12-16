# 한서윤 2D 표정 리그

## 오피스 사원증과 표정 보정

오피스 1 원화의 카드 질감과 이름을 사용합니다. 사원증 외곽은 기본 자세에서 118 × 160px이며 각 포즈의 목걸이 끝에 맞춰 배치합니다. 오피스 3은 위쪽 연결 고리를 유지합니다. 인쇄 부분에는 σ 0.43px의 가우시안과 6% 대비 완화를 한 번만 적용합니다.

입술 주변의 분홍색 광택을 최대 35% 줄이고 표정에 따라 윗입술에 가는 선을 더합니다. 홍채 아래쪽 반사광은 최대 20%로 혼합하고 윗속눈썹 아래 그림자는 눈을 감을 때 사라집니다. 오피스 왼쪽 레이스는 원본의 무늬를 유지하면서 어두운 부분을 밝힙니다.

**index.html**을 Chrome 또는 Edge로 열면 됩니다. 인터넷 연결이나 설치 없이 WebGL이 켜진 브라우저에서 실행됩니다. 실행할 때 HTML 옆의 JS 파일 5개를 함께 두세요.

## 조작

- 18초 자동 연기를 켜면 표정과 시선, 말하는 입 모양이 바뀝니다. 아래 재생 막대를 옮겨 원하는 순간을 확인할 수 있습니다.
- **표정**에서 썸네일을 누르면 자동 연기가 멈추고 고른 표정이 유지됩니다. 호흡, 깜빡임, 시선, 고개, 머리카락의 자동 동작을 따로 켜고 끌 수 있습니다.
- **파츠 조합**에서 눈 8종, 눈썹 5종, 입 6종을 섞을 수 있습니다. 좌우는 화면 기준입니다. 하단 파형 버튼은 말하는 입 동작을 반복합니다. 음성 인식과 오디오 재생은 포함하지 않았습니다.
- **리깅**에서 정지 자세를 선택한 후 슬라이더를 움직이면 자동 동작의 영향 없이 자세를 잡을 수 있습니다. 정수리를 좌우로, 턱과 입을 위아래로, 양쪽 머리카락을 좌우로 끌어 보세요. 재생하면 자동 동작이 다시 적용됩니다.
- **리깅 → 눈**을 누르면 얼굴이 확대됩니다. 눈동자를 드래그하면 양쪽 시선이 함께 움직입니다. 눈꺼풀, 눈꼬리와 눈썹을 위아래로 조절할 수 있습니다. ‘양쪽 같이’를 선택하면 다음 조작부터 좌우에 같은 값이 적용됩니다. 감은 눈 곡률은 눈을 감을수록 뚜렷해집니다.
- **리깅 → 머리카락**을 누르면 긴 머리 끝까지 보입니다. 앞머리 세 곳, 왼쪽과 오른쪽의 관자놀이·어깨 옆머리·긴 머리 중간·끝을 각각 좌우로 끌어 보세요. 바람은 자동 흔들림에 영향을 주며, 감쇠를 낮추면 손을 뗀 뒤 더 오래 흔들립니다. 오피스는 1번, 가디건은 2번의 외곽선과 잔머리를 기준으로 합니다. 11개 조절 영역은 메시 가중치와 물리 연산을 공유합니다.
- 리그 표시를 끄면 조절점 없이 표정을 볼 수 있습니다. 이전 버전의 설정 JSON도 불러올 수 있습니다. 새 조절값은 기본값으로 채워집니다.
- **설정 저장**은 표정과 자세의 목표값, 포즈, 동작 설정을 JSON에 기록합니다. 재생 중인 찰나의 이미지는 **투명 PNG 저장**으로 배경과 가이드 없이 2080 × 3120 크기로 저장합니다.

## 게임에서 사용

이 프로젝트는 WebGL용 2D 메시 리그입니다. 모델의 앞뒤 회전이나 가려진 신체 부위의 복원은 지원하지 않습니다. Live2D Cubism의 cmo3, moc3 형식과 호환되지 않습니다.

브라우저 게임에서는 textures.js, source.js, face.js, rig.js를 순서대로 로드하고 아래처럼 사용합니다. studio.js는 편집 화면에서만 필요합니다.

```js
async function run(canvas) {
  const actor = new SeoyunRig(canvas)
  await actor.pose(4)
  const p = { ...rest, ...features(moods.curious) }
  let last = performance.now()
  function draw(t) {
    const dt = Math.min((t - last) / 1000, 0.06)
    last = t
    p.breath = Math.sin(t * 0.0015)
    p.open = 0.2 + 0.2 * Math.sin(t * 0.022)
    actor.render(p, dt, 3 * Math.sin(t * 0.001), [-660, 0, 2080, 3120])
    requestAnimationFrame(draw)
  }
  requestAnimationFrame(draw)
}
```

포즈 번호는 가디건 1·2가 0·1, 오피스 1·2·3이 2·3·4입니다. p.tilt는 고개 기울기(도), p.nod와 p.sway는 끄덕임과 좌우 이동(픽셀), p.left와 p.right는 눈 뜨기(0~1.24), p.open은 입 벌림(0~1), p.breath는 호흡(-1~1), p.hair는 머리카락 움직임(-21~21)입니다. render의 세 번째 인자는 바람 세기, 마지막 배열은 화면에 표시할 영역입니다.

### 세부 조절값

L과 R은 화면에서 본 왼쪽과 오른쪽입니다. 예를 들어 p.lidL은 화면 왼쪽 윗눈꺼풀을 올리는 값입니다. 각 슬라이더의 범위는 studio.js에 정의했습니다.

| 부위 | 공통 조절값 | 좌우별 조절값 (L 또는 R 추가) |
|---|---|---|
| 시선과 홍채 | look, lookY, iris, shine | gazeX, gazeY |
| 눈꺼풀과 눈썹 | left, right, foldOpacity, blinkSpeed, rise, slope | lid, lower, corner, curve, fold, brow, arch |
| 머리카락 | hair, bangL, bangC, bangR, wind, spring, damping | temple, lock, length, tip |

blinkSpeed는 스튜디오의 깜빡임 재생 속도입니다. 외부 게임에서는 직접 left와 right에 0에서 1 사이의 값을 넣어 깜빡임을 만듭니다. 물리 연산에는 매 프레임 양수인 경과 시간(초)을 전달하세요.

## PNG 파츠 패키지

ZIP 안의 parts/layout.json은 2080 × 3120 원본 좌상단을 기준으로 각 레이어를 놓을 위치를 기록합니다.

1. 의상과 포즈에 맞는 *_base.png를 (460, 0)에 놓습니다.
2. expressions 폴더에서 full_로 시작하는 통합 표정 하나를 얹거나, 홍조·눈·눈썹·입을 따로 골라 겹칩니다. 모든 얼굴 파츠의 공통 크기는 330 × 270입니다. 가디건 1·2는 모두 (893, 253)에 놓습니다. 오피스 1·2·3은 모두 (893, 240)에 놓습니다.
3. 같은 포즈의 *_fringe.png를 (890, 120)에 얹습니다.

*_head와 *_body는 원본 경계에서 맞물리는 보조 분할본입니다. 원화에 가려진 목 뒤까지 그린 독립 회전용 레이어가 아니므로, 애니메이션은 전체 베이스에 목과 어깨 가중치를 적용합니다. 긴 머리카락은 몸과 맞닿은 부위를 유지한 채 메시에서 움직이며 앞머리는 별도 레이어로 움직입니다. 극단적인 각도에서는 턱선과 손끝, 머리 경계가 일부 늘어날 수 있습니다.

원화 다섯 장의 얼굴 위치에 맞춰 오피스 3 원화의 눈, 속눈썹, 홍채, 입술 질감을 공통으로 사용했습니다. 가디건 2의 흑청색을 기준으로 머리색을 맞추고 눈 아래 점을 살렸습니다. 가디건 1은 손끝을 별도 레이어로 분리해 고개를 기울여도 손을 고정합니다. 눈썹은 원래 형태를 따라 별도로 그렸고 쌍꺼풀은 눈꺼풀과 함께 움직입니다. 머리카락에 남아 있던 눈썹 선은 레이어 분리 전에 지웠습니다. source_ 파일은 리그를 만드는 데 쓰는 원본 크기의 중간 파츠입니다. ZIP에서 PNG를 재생성할 때는 Node.js와 @napi-rs/canvas, sharp를 준비하고 Windows에서 seoyun 폴더의 상위 폴더에서 node seoyun/build.cjs, node seoyun/atlas.cjs, node seoyun/export.cjs 순서로 실행합니다.

## V7 기본 표정과 포즈

처음 열거나 초기화하면 기본 표정을 유지하면서 호흡과 깜빡임이 재생됩니다. 자동 연기를 누르면 18초 연기가 시작됩니다. 기본 눈은 relaxed, 이전의 기본 눈은 normal(또렷)입니다. 기본 입은 V3의 smile(미소)입니다.

원화는 poses 폴더에 그대로 보존했습니다. build.cjs는 어깨선을 포즈별로 20~29픽셀 올리고, 가디건 1과 2의 머리와 앞머리를 가디건 2에 맞춰 공유합니다. 손끝과 소매 주변은 각 자세에 맞게 겹칩니다. 오피스 1~3은 머리카락 사이에 뒷머리 층을 추가했습니다. 가디건 1은 턱을 짚은 손가락을 유지하고 접힌 손 왼쪽에 돌출된 작은 부분만 목과 쇄골 색으로 정리했습니다. 오피스 세 포즈는 오피스 1의 머리와 앞머리, 양쪽 머리카락의 윤곽을 공유합니다. 팔이 겹치거나 오피스 1에서 가려져 있는 부분은 각 자세에 맞게 연결했습니다.

오피스 3은 office03-reference.png에서 두 손을 가져오고 치마 아래 다리는 오피스 1을 사용합니다. 두 손이 각각 가슴과 허리의 움직임을 따라갑니다. 오피스 1과 3은 shirt01.png와 shirt03.png를 사용해 오피스 2의 셔츠 디자인에 맞췄습니다.

오피스 3에서는 엄지 외곽과 손바닥을 잇는 선을 linework.cjs에서 그립니다. 화면 오른쪽 팔은 어깨와 허리에 놓인 손목의 위치로 팔꿈치 각도를 계산합니다. 팔이 호흡과 함께 움직이면서도 소매와 팔뚝의 폭이 유지되도록 뒷머리 움직임을 분리했습니다. 패키지 상위 폴더에서 `node seoyun/test-office03.cjs`를 실행하면 팔 너비, 머리카락 간섭, 메시 뒤집힘을 검사합니다.

## 배경 제작

노을 배경은 내장 imagegen으로 제작했습니다. 다음은 배경 제작에 사용한 프롬프트입니다.

Use case: illustration-story. Asset type: background art for an interactive Korean romance visual novel. Wide 16:10 landscape, full bleed. Intimate quiet modern high-rise Seoul office meeting room at late golden hour, seen at standing eye level. Floor to ceiling window with slim dark vertical mullions at left and right, softly glowing layered lavender-blue city skyline in atmospheric perspective across a peach pink sunset sky, small distant Namsan tower towards the left third and an elegant band of glowing apricot clouds. Subtle horizontal bands of warm light from venetian blinds along the upper left, a soft silhouette of a leafy indoor tree and a piece of the meeting table with an empty chair low at bottom left. Warm wood panel with an amber sconce at far right. Refined hand-painted anime background with delicate cel shaded edges and cinematic soft focus, luminous, slightly dreamy. Middle 50% is uncluttered luminous pale peach negative space for a character to be composited later. No people, no character, no text, no marks, no interface, no frame.
