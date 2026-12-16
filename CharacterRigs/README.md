# 퇴근 후, 우리 · 캐릭터 리그

[백지현 사용법](jihyun/README.md) · [한서윤 사용법](seoyun/README.md) · [강리아 사용법](ria/README.md) · [차유진 사용법](yujin/README.md)

각 캐릭터 폴더를 내려받은 뒤 Chrome이나 Edge에서 `index.html`을 열면 됩니다. 한서윤은 기본 표정으로 시작하며 하단의 **자동 연기**로 18초 연기를 재생할 수 있습니다. 인터넷이나 서버가 필요하지 않습니다. **리깅 → 눈**과 **리깅 → 머리카락**에서 조절점을 움직이고 설정을 JSON으로 저장할 수 있습니다. **투명 PNG 저장**으로 현재 프레임을 원본 크기인 2080 × 3120으로 내보냅니다.

| 캐릭터 | 의상과 포즈 | 실행 파일 |
|---|---|---|
| 백지현 | 코트 2종, 정장 3종 | [jihyun/index.html](jihyun/index.html) |
| 한서윤 | 가디건 2종, 오피스 3종 | [seoyun/index.html](seoyun/index.html) |
| 강리아 | 니트 2종, 오피스 3종 | [ria/index.html](ria/index.html) |
| 차유진 | 가디건 2종, 오피스 3종 | [yujin/index.html](yujin/index.html) |

[강리아 오피스 미리보기](ria/office.png) · [차유진 안경 파츠와 합성 순서](yujin/GLASSES.md)

네 스튜디오는 게임과 독립적으로 실행되는 WebGL 도구입니다. Ren’Py에서 쓸 정지 스프라이트는 투명 PNG로 저장하세요. 실시간 리그를 게임에서 재생하려면 별도 연동이 필요합니다.

## PNG 파츠 다시 만들기

원화는 캐릭터별 `poses` 폴더, 배경은 `sunset.png`입니다. 실행용 텍스처는 이미 JS에 들어 있습니다. 분리된 PNG와 좌표표가 필요하면 Windows에서 Node.js를 준비하고 이 폴더에서 다음 명령을 실행하세요.

```powershell
npm install --no-save @napi-rs/canvas sharp
foreach ($name in 'jihyun','seoyun','ria','yujin') {
    node "$name/build.cjs"
    if (Test-Path "$name/atlas.cjs") { node "$name/atlas.cjs" }
    node "$name/export.cjs"
}
```

`parts/expressions`에 백지현은 44장, 한서윤과 차유진은 각각 46장, 강리아는 포즈별 46장의 표정 및 파츠가 생성됩니다. 레이어 위치와 조합값은 `parts/layout.json`에서 확인할 수 있습니다.
