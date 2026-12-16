# 백지현 2D 표정 리그

## 오피스 사원증과 표정 보정

오피스 1 원화의 카드 질감과 이름을 사용합니다. 사원증 외곽은 기본 자세에서 118 × 160px이며 각 포즈의 목걸이 끝에 맞춰 배치합니다. 정장 2는 태블릿에 가려져 사원증을 그리지 않습니다. 인쇄 부분에는 σ 0.43px의 가우시안과 6% 대비 완화를 한 번만 적용합니다.

입술 주변의 분홍색 광택을 최대 35% 줄이고 표정에 따라 윗입술에 가는 선을 더합니다. 홍채 아래쪽 반사광은 최대 22%로 혼합하고 윗속눈썹 아래 그림자는 눈을 감을 때 사라집니다.

**index.html**을 Chrome 또는 Edge로 열면 됩니다. 인터넷 연결이나 설치 없이 WebGL이 켜진 브라우저에서 실행됩니다. 실행할 때 HTML 옆의 JS 파일 5개를 함께 두세요.

## V8 정장 색감 조정

세 정장 모두 V7의 중심선 위치와 형태를 유지하고 주변 붉은 기를 줄였습니다. 중심선 불투명도는 기존의 80%, 주변 음영은 78%로 조정했습니다.

## V7 정장 음영 보정

세 포즈에서 옷깃이 만나는 곳을 기준으로 가슴골의 중심선을 수직으로 맞췄습니다. 위로 갈수록 가늘어지는 선과 양옆의 음영을 같은 축에 배치했습니다. 정장 3은 원화의 기울어진 선이 겹치지 않도록 피부색을 먼저 복원합니다.

## V6 정장 셔츠와 음영

정장 1·3의 열린 앞섶에 정장 2와 같은 단춧구멍과 박음질을 넣었습니다. 세 포즈 모두 화면 왼쪽은 단춧구멍, 오른쪽은 단추입니다. 옷깃 사이에 보이는 피부의 음영을 포즈마다 다르게 조절하고 정장 3의 기존 선을 살렸습니다. 단추와 음영은 몸통 메시를 따라 움직입니다.

## V5 정장 셔츠 단추

정장 1·2·3에 보이는 앞섶, 옷깃과 소매에 옅은 장밋빛 단추를 적용했습니다. 단추 구멍과 실, 테두리의 반사광, 천에 닿는 그림자를 옷의 각도에 맞춰 그렸습니다. 원본 PNG는 그대로 두고 `build.cjs`가 `buttons.cjs`를 불러와 셔츠와 단추를 한 텍스처로 만듭니다. 호흡과 몸의 움직임이 두 부분에 같이 적용됩니다.

## V4 정장 1 턱선과 손가락

턱선을 따라 얼굴과 손의 움직임을 분리했습니다. 고개를 숙일 때 끄덕임 값이 8을 넘으면 추가 움직임을 부드럽게 제한해 턱과 손 사이의 피부가 접히지 않게 했습니다. 이 변경은 정장 1에만 적용됩니다.

놀람과 걱정의 입 모양은 입술과 입 안쪽이 같은 축을 따라 움직입니다. 정장 1에서 얼굴을 좌우로 끌면 손끝 뒤의 턱선이 움직입니다. 검지 끝은 정장 1의 원화에서 분리해 가장 앞에 표시하며 가려진 턱선은 정장 2에서 가져옵니다. 손은 상체 이동과 호흡을 따라갑니다. PNG 원화와 베이스에는 손이 그대로 포함되어 있으며, 손끝 분리는 WebGL 실행 시 적용됩니다.

## 조작

- 18초 자동 연기를 켜면 표정과 시선, 말하는 입 모양이 바뀝니다. 아래 재생 막대를 옮겨 원하는 순간을 확인할 수 있습니다.
- **표정**에서 썸네일을 누르면 자동 연기가 멈추고 고른 표정이 유지됩니다. 호흡, 깜빡임, 시선, 고개, 머리카락의 자동 동작을 따로 켜고 끌 수 있습니다.
- **파츠 조합**에서 눈 7종, 눈썹 5종, 입 6종을 섞을 수 있습니다. 좌우는 화면 기준입니다. 하단 파형 버튼은 말하는 입 동작을 반복합니다. 음성 인식과 오디오 재생은 포함하지 않았습니다.
- **리깅**에서 정지 자세를 선택한 후 슬라이더를 움직이면 자동 동작의 영향 없이 자세를 잡을 수 있습니다. 정수리를 좌우로, 턱과 입을 위아래로, 양쪽 머리카락을 좌우로 끌어 보세요. 재생하면 자동 동작이 다시 적용됩니다.
- **리깅 → 눈**을 누르면 얼굴이 확대됩니다. 눈동자를 드래그하면 양쪽 시선이 함께 움직입니다. 눈꺼풀, 눈꼬리와 눈썹을 위아래로 조절할 수 있습니다. ‘양쪽 같이’를 선택하면 다음 조작부터 좌우에 같은 값이 적용됩니다. 감은 눈 곡률은 눈을 감을수록 뚜렷해집니다.
- **리깅 → 머리카락**을 누르면 긴 머리 끝까지 보입니다. 앞머리 세 곳, 왼쪽과 오른쪽의 관자놀이·어깨 옆머리·긴 머리 중간·끝을 각각 좌우로 끌어 보세요. 바람은 자동 흔들림에 영향을 주며, 감쇠를 낮추면 손을 뗀 뒤 더 오래 흔들립니다. 외곽선과 잔머리는 직전 버전을 유지했습니다. 11개 조절 영역은 메시 가중치와 물리 연산을 공유합니다.
- 리그 표시를 끄면 조절점 없이 표정을 볼 수 있습니다. 이전 버전의 설정 JSON도 불러올 수 있습니다. 새 조절값은 기본값으로 채워집니다.
- **설정 저장**은 표정과 자세의 목표값, 포즈, 동작 설정을 JSON에 기록합니다. 재생 중인 찰나의 이미지는 **투명 PNG 저장**으로 배경과 가이드 없이 2080 × 3120 크기로 저장합니다.

## 게임에서 사용

이 프로젝트는 WebGL용 2D 메시 리그입니다. 모델의 앞뒤 회전이나 가려진 신체 부위의 복원은 지원하지 않습니다. Live2D Cubism의 cmo3, moc3 형식과 호환되지 않습니다.

브라우저 게임에서는 textures.js, source.js, face.js, rig.js를 순서대로 로드하고 아래처럼 사용합니다. studio.js는 편집 화면에서만 필요합니다.

```js
async function run(canvas) {
  const actor = new JihyunRig(canvas)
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

포즈 번호는 코트 1·2가 0·1, 정장 1·2·3이 2·3·4입니다. p.tilt는 고개 기울기(도), p.nod와 p.sway는 끄덕임과 좌우 이동(픽셀), p.left와 p.right는 눈 뜨기(0~1.24), p.open은 입 벌림(0~1), p.breath는 호흡(-1~1), p.hair는 머리카락 움직임(-21~21)입니다. render의 세 번째 인자는 바람 세기, 마지막 배열은 화면에 표시할 영역입니다.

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
2. expressions 폴더에서 full_로 시작하는 통합 표정 하나를 얹거나, 홍조·눈·눈썹·입을 따로 골라 겹칩니다. 모든 얼굴 파츠의 공통 크기는 330 × 270입니다. 코트는 (940, 240), 정장 1·2는 (949, 231), 정장 3은 (950, 231)에 놓습니다.
3. 같은 포즈의 *_fringe.png를 (950, 120)에 얹습니다.

*_head와 *_body는 원본 경계에서 맞물리는 보조 분할본입니다. 원화에 가려진 목 뒤까지 그린 독립 회전용 레이어가 아니므로, 애니메이션은 전체 베이스에 목과 어깨 가중치를 적용합니다. 긴 머리카락은 몸과 맞닿은 부위를 유지한 채 메시에서 움직이며 앞머리는 별도 레이어로 움직입니다. 극단적인 각도에서는 턱선과 손끝, 머리 경계가 일부 늘어날 수 있습니다.

원화 다섯 장의 얼굴 위치에 맞춰 정장 3 원화의 눈, 속눈썹, 홍채, 입술 질감을 공통으로 사용했습니다. 머리색은 정장 3의 버건디색을 기준으로 맞췄고, 코트 1의 왼쪽 잔머리를 이었으며 정장 2의 왼쪽 관자놀이에서 튀어나온 가닥을 제거했습니다. 눈썹은 원래 형태를 따라 별도로 그렸고 쌍꺼풀은 눈꺼풀과 함께 움직입니다. 머리카락에 남아 있던 눈썹 선은 레이어 분리 전에 지웠습니다. source_ 파일은 리그를 만드는 데 쓰는 원본 크기의 중간 파츠입니다. ZIP에서 PNG를 재생성할 때는 Node.js와 @napi-rs/canvas, sharp를 준비하고 Windows에서 jihyun 폴더의 상위 폴더에서 node jihyun/build.cjs, node jihyun/atlas.cjs, node jihyun/export.cjs 순서로 실행합니다.

## 배경 제작

노을 배경만 내장 imagegen으로 제작했습니다. 다음은 사용한 프롬프트입니다.

Use case: illustration-story. Asset type: background art for an interactive Korean romance visual novel. Wide 16:10 landscape, full bleed. Intimate quiet modern high-rise Seoul office meeting room at late golden hour, seen at standing eye level. Floor to ceiling window with slim dark vertical mullions at left and right, softly glowing layered lavender-blue city skyline in atmospheric perspective across a peach pink sunset sky, small distant Namsan tower towards the left third and an elegant band of glowing apricot clouds. Subtle horizontal bands of warm light from venetian blinds along the upper left, a soft silhouette of a leafy indoor tree and a piece of the meeting table with an empty chair low at bottom left. Warm wood panel with an amber sconce at far right. Refined hand-painted anime background with delicate cel shaded edges and cinematic soft focus, luminous, slightly dreamy. Middle 50% is uncluttered luminous pale peach negative space for a character to be composited later. No people, no character, no text, no marks, no interface, no frame.
