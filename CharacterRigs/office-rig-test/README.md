# 캐릭터 표정 스튜디오

폴더 전체를 내려받아 Chrome 또는 Edge에서 `index.html`을 열면 된다. WebGL을 사용하며 서버나 패키지 설치 없이 실행된다. 캐릭터 4명의 오피스 3, 사복 2, 실내복 1, 특별복 1, 속옷 2까지 총 36포즈를 확인할 수 있다.

실내복과 특별복은 `live.js`와 `data`의 메시 및 텍스처를 사용한다. `face-data`에는 표정 파츠가 들어 있다. 오피스, 사복과 속옷은 `stock/CharacterRigs`의 스튜디오를 사용한다. 이 폴더는 독립 실행용 미리보기이며 게임의 원화 및 표시 설정에는 영향을 주지 않는다.

검증용 스크립트는 Node.js, Playwright, Chrome, sharp가 필요하다. `node check-views.cjs`로 화면 전환을, `node check-hd.cjs`로 16개 추가 포즈의 투명 PNG 출력을 확인할 수 있다. `node poses-check.cjs final`은 기울기 비교를 저장한다.
