"""퇴근 후, 우리 — 공통 모티프 A의 참고용 MIDI를 만든다(표준 라이브러리만 사용).

이 MIDI는 작곡·검수 참고용이다. 기본 악기 음원으로 렌더링해 BGM으로 쓰지 않는다.
사용법(저장소 루트): python3 -I Source/tools/make_motif_midi.py
결과: AudioAssets/midi/motif_A_*.mid
"""

import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "AudioAssets", "midi")
TPQ = 480  # 4분음표 틱

# (음 이름, 길이[4분음표 단위]). 'R'은 쉼표. 조성: D장조, 84 BPM, 4/4.
# 마디 1~4 제시(반종지), 5~8 응답(완전종지). 핵심 동기: 1-3-5-6 상행 뒤 6→5 '한숨'.
MOTIF_A = [
    ("D4", 0.5), ("F#4", 0.5), ("A4", 1), ("B4", 1.5), ("A4", 0.5),     # 1
    ("A4", 3), ("F#4", 1),                                              # 2
    ("G4", 1), ("F#4", 1), ("E4", 1), ("D4", 1),                        # 3
    ("E4", 4),                                                          # 4 (반종지)
    ("D4", 0.5), ("F#4", 0.5), ("A4", 1), ("B4", 1.5), ("A4", 0.5),     # 5
    ("D5", 2), ("C#5", 1), ("B4", 1),                                   # 6 (정점: '우리')
    ("A4", 1), ("F#4", 1), ("G4", 1), ("E4", 1),                        # 7
    ("D4", 4),                                                          # 8 (완전종지)
]
# 화성(마디마다 한 개, 근음 아래 옥타브 + 화음). 참고용 보이싱.
CHORDS_A = [
    ["D3", "F#3", "A3", "C#4"], ["B2", "D3", "F#3", "A3"], ["G2", "B2", "D3", "F#3"], ["A2", "C#3", "E3", "G3"],
    ["D3", "F#3", "A3", "C#4"], ["B2", "D3", "F#3", "A3"], ["E3", "G3", "B3", "D4"], ["D3", "F#3", "A3", "E4"],
]

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def midi_num(name):
    pitch, octave = name[:-1], int(name[-1])
    return 12 * (octave + 1) + NOTE[pitch]


def vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(out)


def track(events):
    """events: [(절대틱, 바이트)] → MTrk 청크."""
    events.sort(key=lambda e: (e[0], e[1][0] & 0xF0 == 0x90))
    data, last = b"", 0
    for tick, msg in events:
        data += vlq(tick - last) + msg
        last = tick
    data += vlq(0) + b"\xFF\x2F\x00"
    return b"MTrk" + struct.pack(">I", len(data)) + data


def melody_events(notes, channel=0, vel=88, transpose=0, scale=1.0):
    ev, t = [], 0
    for name, beats in notes:
        dur = int(beats * scale * TPQ)
        if name != "R":
            n = midi_num(name) + transpose
            ev.append((t, bytes([0x90 | channel, n, vel])))
            ev.append((t + dur - 10, bytes([0x80 | channel, n, 0])))
        t += dur
    return ev


def chord_events(chords, channel=1, vel=60, transpose=0, beats=4):
    ev = []
    for i, chord in enumerate(chords):
        t = i * beats * TPQ
        for name in chord:
            n = midi_num(name) + transpose
            ev.append((t, bytes([0x90 | channel, n, vel])))
            ev.append((t + beats * TPQ - 10, bytes([0x80 | channel, n, 0])))
    return ev


def write(path, bpm, tracks, numerator=4):
    tempo = int(60_000_000 / bpm)
    meta = [(0, b"\xFF\x51\x03" + tempo.to_bytes(3, "big")),
            (0, bytes([0xFF, 0x58, 0x04, numerator, 2, 24, 8]))]
    chunks = [track(meta)] + [track(t) for t in tracks]
    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(chunks), TPQ)
    with open(path, "wb") as f:
        f.write(header + b"".join(chunks))


def main():
    os.makedirs(OUT, exist_ok=True)
    # 기준: 메인 타이틀(D장조 84)
    write(os.path.join(OUT, "motif_A_main_Dmaj_84.mid"), 84,
          [melody_events(MOTIF_A), chord_events(CHORDS_A)])
    # 리아 변주 참고: G장조로 이조(+5), 112 BPM
    write(os.path.join(OUT, "motif_A_ria_Gmaj_112.mid"), 112,
          [melody_events(MOTIF_A, transpose=5), chord_events(CHORDS_A, transpose=5)])
    # 갈등 변주 참고: B단조(나란한조) — 6도 도약 뒤 더 깊게 떨어지는 선율
    minor = [("B3", 0.5), ("D4", 0.5), ("F#4", 1), ("G4", 1.5), ("F#4", 0.5),
             ("F#4", 2), ("D4", 1), ("C#4", 1),
             ("D4", 1), ("C#4", 1), ("B3", 1), ("A#3", 1),
             ("B3", 4)]
    minor_chords = [["B2", "D3", "F#3", "A3"], ["G2", "B2", "D3", "F#3"], ["E2", "G2", "B2", "D3"], ["F#2", "A#2", "C#3", "E3"]]
    write(os.path.join(OUT, "motif_A_conflict_Bmin_64.mid"), 64,
          [melody_events(minor, vel=72), chord_events(minor_chords, vel=50)])
    # 유진 3/4 변주 참고: 4분음표 길이를 3박 마디에 맞춰 재배치하지 않고 박만 바꾼 스케치
    write(os.path.join(OUT, "motif_A_yujin_Emaj_waltz96.mid"), 96,
          [melody_events(MOTIF_A[:5], transpose=2, scale=0.75)], numerator=3)
    for name in sorted(os.listdir(OUT)):
        if name.endswith(".mid"):
            print(os.path.join("AudioAssets", "midi", name))


if __name__ == "__main__":
    main()
