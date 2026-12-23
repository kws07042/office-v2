# 캐릭터 표정 스튜디오

폴더 전체를 내려받아 Chrome 또는 Edge에서 `index.html`을 열면 된다. WebGL을 사용하며 서버나 패키지 설치 없이 실행된다. 캐릭터 4명의 오피스 3, 사복 2, 실내복 1, 특별복 1, 속옷 2까지 총 36포즈를 확인할 수 있다.

실내복과 특별복은 `live.js`와 `data`의 메시 및 텍스처를 사용한다. `face-data`에는 표정 파츠가 들어 있다. 오피스, 사복과 속옷은 `stock/CharacterRigs`의 스튜디오를 사용한다. 이 폴더는 독립 실행용 미리보기이며 게임의 원화 및 표시 설정에는 영향을 주지 않는다.

검증용 스크립트는 Node.js, Playwright, Chrome, sharp가 필요하다. `node check-views.cjs`로 화면 전환을, `node check-hd.cjs`로 16개 추가 포즈의 투명 PNG 출력을 확인할 수 있다. `node poses-check.cjs final`은 기울기 비교를 저장한다.

## 손과 턱의 움직임

지현과 서윤의 실내복은 `node fit-contact.cjs`로 기존 메시의 변형 계수만 다시 계산한다. `*-home-basis.png`는 그 계산의 원본 데이터다. 속옷은 각 캐릭터의 `rig.js`가 실행 중에 같은 접점 설정을 읽는다.

아래 명령으로 실내복, 속옷 1, 속옷 2 순서로 각각 −9°, 0°, +10° 화면을 저장할 수 있다. 마지막 명령은 각 손의 여섯 지점에서 정면과 기울인 화면 사이의 픽셀 이동량을 비교한다. 손가락과 손목이 같은 방향으로 움직이는지 확인하기 위한 근사 측정이다.

```sh
node check-contact.cjs jihyun-check jihyun
node check-contact.cjs seoyun-check seoyun
node measure-contact.cjs jihyun-check.png seoyun-check.png
```
