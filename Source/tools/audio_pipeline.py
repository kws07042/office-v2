"""퇴근 후, 우리 — BGM 검수·후처리 파이프라인.

Gemini(Lyria)로 만든 음원을 원본 보존 → 기술 검사 → 게임용 OGG 변환까지 처리한다.
이 스크립트는 배포판에 넣지 않는다(options.rpy: tools/** 제외). 외부 네트워크를 쓰지 않는다.
필요: python3, numpy, ffmpeg/ffprobe.

폴더 (저장소 루트 기준)
    AudioAssets/originals/   받은 그대로의 원본. 이 스크립트는 읽기만 한다.
    AudioAssets/candidates/  후처리 중간본(WAV, 무손실)과 검사 보고서.
    AudioAssets/approved/    사람이 듣고 승인한 마스터(WAV, 무손실).
    Source/game/audio/bgm/<분류>/bgm_<ID>.ogg  게임용. approved에서 한 번만 인코딩.

사용법 (저장소 루트에서, -I로 실행)
    python3 -I Source/tools/audio_pipeline.py inspect FILE...
        길이·형식·통합 음량(LUFS)·트루피크·클리핑·앞뒤 무음·반복 지점 후보를 출력한다.
    python3 -I Source/tools/audio_pipeline.py prepare BGM_ID ORIGINAL [--trim] [--loop START END] [--xfade SEC] [--fade-out SEC]
        원본을 candidates/<BGM_ID>_cand.wav (48kHz/24bit 아님: 원본 표본률 유지, 32bit float)로 만든다.
        --trim: 앞뒤 무음 제거.  --loop: 반복 구간을 잘라 끝→시작을 크로스페이드해 이음매를 숨긴다.
        --fade-out: 반복하지 않는 곡(크레딧 등)의 끝 페이드.
    python3 -I Source/tools/audio_pipeline.py encode BGM_ID [--target-lufs N] [--quality Q]
        approved/<BGM_ID>.wav 를 음량 보정(1회, 선형 이득)해 게임용 OGG로 만든다.
        목표 음량의 기본값은 매니페스트의 target_lufs. 기계적으로 모두 같게 하지 않는다.
    python3 -I Source/tools/audio_pipeline.py report
        매니페스트의 모든 곡에 대해 파일 유무와 단계별 상태를 표로 출력한다.

원칙
    - originals는 절대 덮어쓰지 않는다. 손실 압축 재인코딩은 approved(WAV) → OGG 한 번뿐이다.
    - 음량 보정은 압축기 없이 선형 이득만 쓴다. 트루피크가 -1 dBTP를 넘으면 이득을 낮추고 경고한다.
    - 반복 지점 후보는 계산값일 뿐이다. 반드시 귀로 확인하고 매니페스트에 기록한다.
"""

import argparse
import csv
import json
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "AudioAssets")
GAME_AUDIO = os.path.join(ROOT, "Source", "game", "audio")
MANIFEST = os.path.join(ASSETS, "bgm_manifest.csv")

ANALYSIS_SR = 22050          # 분석용 표본률(반복 지점 탐색)
SILENCE_DB = -60.0           # 무음 판정 문턱(dBFS)
CLIP_LEVEL = 0.999           # 표본 클리핑 판정(풀스케일 대비)
TRUE_PEAK_LIMIT = -1.0       # dBTP


# ── 공통 ────────────────────────────────────────────────────

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError("명령 실패: %s\n%s" % (" ".join(cmd), p.stderr.decode("utf-8", "replace")[-2000:]))
    return p


def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries",
               "format=duration,format_name,bit_rate:stream=codec_name,sample_rate,channels",
               "-of", "json", path]).stdout
    data = json.loads(out)
    st = (data.get("streams") or [{}])[0]
    fm = data.get("format", {})
    return {
        "codec": st.get("codec_name"),
        "sample_rate": int(st.get("sample_rate", 0) or 0),
        "channels": int(st.get("channels", 0) or 0),
        "duration": float(fm.get("duration", 0) or 0),
        "bit_rate": int(fm.get("bit_rate", 0) or 0),
        "container": fm.get("format_name"),
    }


def decode(path, sr=None, mono=False):
    """ffmpeg로 float32 PCM을 읽는다. 반환: (frames x channels 배열, 표본률)."""
    info = probe(path)
    rate = sr or info["sample_rate"]
    ch = 1 if mono else max(1, info["channels"])
    raw = run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-acodec", "pcm_f32le",
               "-ac", str(ch), "-ar", str(rate), "-"]).stdout
    data = np.frombuffer(raw, dtype="<f4").reshape(-1, ch)
    return data, rate


def write_wav(path, data, rate):
    """32bit float WAV로 쓴다(무손실 중간본)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(rate),
                        "-ac", str(data.shape[1]), "-i", "-", "-c:a", "pcm_f32le", path],
                       input=np.ascontiguousarray(data, dtype="<f4").tobytes(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace"))


def loudness(path):
    """EBU R128 통합 음량(LUFS), 음량 범위(LU), 트루피크(dBTP)."""
    err = run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    text = err.decode("utf-8", "replace")
    summary = text[text.rfind("Summary:"):]
    vals = {}
    for line in summary.splitlines():
        line = line.strip()
        for key, name in (("I:", "lufs"), ("LRA:", "lra"), ("Peak:", "true_peak")):
            if line.startswith(key):
                try:
                    vals[name] = float(line.split()[1])
                except (IndexError, ValueError):
                    pass
    return vals


# ── 분석 ────────────────────────────────────────────────────

def edge_silence(data, rate, threshold_db=SILENCE_DB):
    """앞·뒤 무음 길이(초)."""
    level = np.max(np.abs(data), axis=1)
    thr = 10 ** (threshold_db / 20.0)
    loud = np.nonzero(level > thr)[0]
    if len(loud) == 0:
        return len(level) / rate, len(level) / rate
    return loud[0] / rate, (len(level) - 1 - loud[-1]) / rate


def clipping(data):
    """풀스케일에 닿은 표본 수와 연속 구간 수."""
    hit = np.max(np.abs(data), axis=1) >= CLIP_LEVEL
    runs = int(np.count_nonzero(hit[1:] & ~hit[:-1]) + (1 if len(hit) and hit[0] else 0))
    return int(np.count_nonzero(hit)), runs


def chroma_frames(mono, rate, hop=2048, win=4096):
    """간단한 크로마(12음 에너지) + RMS 특징. 반복 지점 비교에 쓴다."""
    if len(mono) < win:
        return np.zeros((0, 13)), hop
    n = 1 + (len(mono) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    frames = mono[idx] * np.hanning(win)[None, :]
    spec = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(win, 1.0 / rate)
    valid = (freqs > 55) & (freqs < 4200)
    pitch = np.round(12 * np.log2(freqs[valid] / 440.0)).astype(int) % 12
    chroma = np.zeros((n, 12))
    for pc in range(12):
        chroma[:, pc] = spec[:, valid][:, pitch == pc].sum(axis=1)
    chroma /= (np.linalg.norm(chroma, axis=1, keepdims=True) + 1e-9)
    rms = np.sqrt(np.mean(frames ** 2, axis=1))
    rms = rms / (rms.max() + 1e-9)
    return np.hstack([chroma, rms[:, None]]), hop


def loop_candidates(data, rate, min_len=30.0, top=5):
    """끝부분과 앞부분의 소리가 닮은 (start, end) 쌍을 찾는다.

    반환: [(start_sec, end_sec, score)] — score가 1에 가까울수록 비슷하다.
    마지막 8초(페이드아웃 가능성)는 끝 후보에서 제외한다. 계산값일 뿐이며 귀로 확인해야 한다.
    """
    mono = data.mean(axis=1)
    if rate != ANALYSIS_SR:
        # 간단한 표본률 변환(분석용): 선형 보간
        t = np.arange(0, len(mono) / rate, 1.0 / ANALYSIS_SR)
        mono = np.interp(t, np.arange(len(mono)) / rate, mono)
        rate = ANALYSIS_SR
    feats, hop = chroma_frames(mono, rate)
    if len(feats) < 16:
        return []
    fps = rate / float(hop)
    ctx = int(4 * fps)                       # 4초 문맥을 비교
    dur = len(mono) / rate
    end_lo, end_hi = int((min_len) * fps), int((dur - 8.0) * fps)
    start_hi = int(min(dur * 0.4, 40.0) * fps)
    from numpy.lib.stride_tricks import sliding_window_view
    win_c = sliding_window_view(feats[:, :12], (ctx, 12))[:, 0]   # (K, ctx, 12), 창 k = 프레임 k..k+ctx
    win_r = sliding_window_view(feats[:, 12], ctx)                 # (K, ctx)
    results = []
    for e in range(max(end_lo, ctx), max(end_lo, end_hi)):
        s_hi = min(start_hi, e - int(min_len * fps))
        if s_hi <= ctx:
            continue
        k = np.arange(0, s_hi - ctx)                               # 시작 s = k + ctx
        tail_c, tail_r = feats[e - ctx:e, :12], feats[e - ctx:e, 12]
        score = np.tensordot(win_c[k], tail_c, axes=([1, 2], [0, 1])) / ctx
        score -= np.mean(np.abs(win_r[k] - tail_r[None, :]), axis=1)
        best = np.argsort(score)[-3:]
        results.extend((float(score[b]), int(b + ctx), e) for b in best)
    results.sort(reverse=True)
    picked = []
    for score, s, e in results:
        if all(abs(s - ps) > fps * 2 or abs(e - pe) > fps * 2 for _, ps, pe in picked):
            picked.append((score, s, e))
        if len(picked) >= top:
            break
    return [(round(s / fps, 3), round(e / fps, 3), round(score, 3)) for score, s, e in picked]


def inspect(path):
    info = probe(path)
    data, rate = decode(path)
    lead, tail = edge_silence(data, rate)
    clip_samples, clip_runs = clipping(data)
    loud = loudness(path)
    rms_db = 20 * np.log10(np.sqrt(np.mean(data ** 2)) + 1e-12)
    report = dict(info)
    report.update({
        "file": os.path.relpath(path, ROOT),
        "lufs": loud.get("lufs"), "lra": loud.get("lra"), "true_peak_dbtp": loud.get("true_peak"),
        "rms_dbfs": round(float(rms_db), 2),
        "lead_silence_s": round(lead, 3), "tail_silence_s": round(tail, 3),
        "clipped_samples": clip_samples, "clip_runs": clip_runs,
        "dc_offset": round(float(np.mean(data)), 5),
        "loop_candidates": loop_candidates(data, rate),
    })
    warnings = []
    if clip_samples:
        warnings.append("클리핑 표본 %d개(%d구간)" % (clip_samples, clip_runs))
    if loud.get("true_peak") is not None and loud["true_peak"] > TRUE_PEAK_LIMIT:
        warnings.append("트루피크 %.1f dBTP > %.1f" % (loud["true_peak"], TRUE_PEAK_LIMIT))
    if lead > 1.0 or tail > 2.0:
        warnings.append("앞/뒤 무음 %.1f/%.1f초" % (lead, tail))
    if abs(report["dc_offset"]) > 0.005:
        warnings.append("DC 오프셋")
    if info["channels"] != 2:
        warnings.append("스테레오 아님(%d채널)" % info["channels"])
    report["warnings"] = warnings
    return report


# ── 처리 ────────────────────────────────────────────────────

def trim_silence(data, rate, threshold_db=SILENCE_DB, keep=0.05):
    lead, tail = edge_silence(data, rate, threshold_db)
    a = max(0, int((lead - keep) * rate))
    b = len(data) - max(0, int((tail - keep) * rate))
    return data[a:b]


def loop_crossfade(data, rate, start, end, xfade=1.5):
    """[start, end) 구간을 반복용으로 만든다.

    end 뒤의 소리(xfade초)를 구간 시작 부분에 등전력 크로스페이드로 겹친다.
    그 결과 구간 끝 → 구간 시작으로 넘어갈 때 원래 이어지던 소리가 그대로 들린다.
    반환: (인트로 + 반복 구간 배열, 반복 시작 초). Ren'Py에는 <loop 반복시작>으로 넘긴다.
    """
    s, e, n = int(start * rate), int(end * rate), int(xfade * rate)
    if e + n > len(data):
        n = len(data) - e
    if n <= 0 or e - s <= n:
        raise ValueError("크로스페이드 길이가 반복 구간이나 남은 길이보다 깁니다.")
    out = data[:e].copy()
    t = np.linspace(0, np.pi / 2, n)[:, None]
    fade_in, fade_out = np.sin(t), np.cos(t)
    out[s:s + n] = out[s:s + n] * fade_in + data[e:e + n] * fade_out
    return out, start


def fade_out(data, rate, seconds):
    n = min(len(data), int(seconds * rate))
    if n:
        data = data.copy()
        data[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None]
    return data


def gain_to_target(path, target_lufs):
    loud = loudness(path)
    if loud.get("lufs") is None:
        return 0.0, loud
    gain = target_lufs - loud["lufs"]
    tp = loud.get("true_peak")
    if tp is not None and tp + gain > TRUE_PEAK_LIMIT:
        gain = TRUE_PEAK_LIMIT - tp
    return gain, loud


# ── 매니페스트 ──────────────────────────────────────────────

def read_manifest():
    with open(MANIFEST, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def manifest_row(bgm_id):
    for row in read_manifest():
        if row["bgm_id"] == bgm_id:
            return row
    raise SystemExit("매니페스트에 없는 BGM ID: %s" % bgm_id)


def game_path(row):
    return os.path.join(ROOT, row["game_file"])


# ── 명령 ────────────────────────────────────────────────────

def cmd_inspect(args):
    for path in args.files:
        print(json.dumps(inspect(path), ensure_ascii=False, indent=2))


def cmd_prepare(args):
    manifest_row(args.bgm_id)
    src = os.path.abspath(args.original)
    if not src.startswith(os.path.join(ASSETS, "originals") + os.sep):
        raise SystemExit("원본은 AudioAssets/originals/ 아래에 먼저 보관하세요: %s" % src)
    data, rate = decode(src)
    steps = ["decode %s (%d Hz, %d ch)" % (os.path.relpath(src, ROOT), rate, data.shape[1])]
    if args.trim:
        before = len(data)
        data = trim_silence(data, rate)
        steps.append("trim %.2fs" % ((before - len(data)) / float(rate)))
    loop_start = None
    if args.loop:
        lead = 0.0
        if args.trim:
            lead_s, _ = edge_silence(decode(src)[0], rate)
            lead = max(0.0, lead_s - 0.05)
        start, end = args.loop[0] - lead, args.loop[1] - lead
        data, loop_start = loop_crossfade(data, rate, start, end, args.xfade)
        steps.append("loop %.3f-%.3f xfade %.2fs" % (start, end, args.xfade))
    if args.fade_out:
        data = fade_out(data, rate, args.fade_out)
        steps.append("fade-out %.2fs" % args.fade_out)
    out = os.path.join(ASSETS, "candidates", "%s_cand.wav" % args.bgm_id)
    write_wav(out, data, rate)
    log = {"bgm_id": args.bgm_id, "source": os.path.relpath(src, ROOT), "steps": steps,
           "loop_start_s": loop_start, "output": os.path.relpath(out, ROOT)}
    with open(out[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print(json.dumps(log, ensure_ascii=False, indent=2))
    print("다음: 귀로 확인 → 승인 시 approved/%s.wav 로 복사하고 매니페스트의 loop_start_s·처리 기록을 갱신." % args.bgm_id)


def cmd_encode(args):
    row = manifest_row(args.bgm_id)
    src = os.path.join(ASSETS, "approved", "%s.wav" % args.bgm_id)
    if not os.path.exists(src):
        raise SystemExit("승인 마스터가 없습니다: %s" % os.path.relpath(src, ROOT))
    if row.get("license_status") != "cleared" and not args.allow_uncleared:
        print("경고: license_status=%r — 출시용이 아닙니다(개발 확인용으로만 인코딩)." % row.get("license_status"))
    target = args.target_lufs if args.target_lufs is not None else float(row.get("target_lufs") or -20)
    gain, loud = gain_to_target(src, target)
    dst = game_path(row)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", "volume=%.2fdB" % gain,
         "-ar", "44100", "-ac", "2", "-c:a", "libvorbis", "-q:a", str(args.quality),
         "-map_metadata", "-1", dst])
    after = loudness(dst)
    result = {"bgm_id": args.bgm_id, "source": os.path.relpath(src, ROOT), "game_file": row["game_file"],
              "before_lufs": loud.get("lufs"), "gain_db": round(gain, 2), "after_lufs": after.get("lufs"),
              "after_true_peak": after.get("true_peak"), "size_kb": round(os.path.getsize(dst) / 1024.0, 1),
              "vorbis_q": args.quality}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["after_lufs"] is not None and abs(result["after_lufs"] - target) > 1.0:
        print("주의: 트루피크 제한 때문에 목표 음량(%.1f)에 못 미쳤습니다. 원곡 다이내믹을 확인하세요." % target)


def cmd_report(args):
    rows = read_manifest()
    print("%-14s %-6s %-5s %-5s %-5s %-5s %-10s" % ("bgm_id", "prio", "orig", "cand", "appr", "game", "license"))
    for r in rows:
        bid = r["bgm_id"]
        orig = any(f.startswith(bid + "_") or f.startswith(bid + ".")
                   for f in os.listdir(os.path.join(ASSETS, "originals")) if not f.startswith("."))
        cand = os.path.exists(os.path.join(ASSETS, "candidates", bid + "_cand.wav"))
        appr = os.path.exists(os.path.join(ASSETS, "approved", bid + ".wav"))
        game = os.path.exists(game_path(r))
        mark = lambda b: "O" if b else "-"
        print("%-14s %-6s %-5s %-5s %-5s %-5s %-10s" % (bid, r["priority"], mark(orig), mark(cand),
                                                       mark(appr), mark(game), r["license_status"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("inspect"); p.add_argument("files", nargs="+"); p.set_defaults(fn=cmd_inspect)
    p = sub.add_parser("prepare"); p.add_argument("bgm_id"); p.add_argument("original")
    p.add_argument("--trim", action="store_true"); p.add_argument("--loop", nargs=2, type=float, metavar=("START", "END"))
    p.add_argument("--xfade", type=float, default=1.5); p.add_argument("--fade-out", type=float, default=0.0)
    p.set_defaults(fn=cmd_prepare)
    p = sub.add_parser("encode"); p.add_argument("bgm_id"); p.add_argument("--target-lufs", type=float)
    p.add_argument("--quality", type=float, default=5.0); p.add_argument("--allow-uncleared", action="store_true")
    p.set_defaults(fn=cmd_encode)
    p = sub.add_parser("report"); p.set_defaults(fn=cmd_report)
    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
