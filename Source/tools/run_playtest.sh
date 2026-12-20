#!/bin/bash
# 가상 게이머 플레이테스트: 엔진 안 봇으로 네 루트를 끝까지 플레이하고 리포트를 만든다.
#
#   Source/tools/run_playtest.sh <Ren'Py SDK 폴더> [출력 폴더]
#
# - 게임 파일은 읽기만 한다. 봇은 별도 세이브 폴더(<출력>/save)를 써서 평소 세이브·설정을 건드리지 않는다.
# - 화면이 없는 리눅스에서는 xvfb-run이 있으면 자동으로 쓴다.
# - 결과: <출력>/<페르소나>.jsonl(플레이 기록), <출력>/report.md(리포트)
set -euo pipefail
SDK=${1:?"Ren'Py SDK 폴더를 지정하세요"}
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=${2:-$ROOT/Source/playtest-output}
mkdir -p "$OUT/save"
RUN=("$SDK/renpy.sh" "$ROOT/Source" --savedir "$OUT/save" test playtest_bot --report-detailed)
if [ -z "${DISPLAY:-}" ] && command -v xvfb-run >/dev/null; then
  RUN=(xvfb-run -a -s "-screen 0 1920x1080x24" "${RUN[@]}")
fi
PLAYTEST_OUT="$OUT" SDL_AUDIODRIVER=${SDL_AUDIODRIVER:-dummy} "${RUN[@]}" > "$OUT/engine.log" 2>&1 || {
  echo "엔진 실행 실패: $OUT/engine.log 를 확인하세요"; tail -20 "$OUT/engine.log"; exit 1; }
grep -a "Status:" "$OUT/engine.log" | tail -1
python3 "$ROOT/Source/tools/playtest_report.py" --logs "$OUT" --out "$OUT/report.md"
