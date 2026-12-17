"""Source/tools/audio_pipeline.py 의 순수 계산 함수 검사(Ren'Py를 실행하지 않는다).

실행(저장소 루트): python3 -I -m unittest discover -s Source/tests -p 'test_audio_pipeline.py' -v
ffmpeg를 쓰는 함수(decode/loudness/encode)는 여기서 검사하지 않는다.
"""

import importlib.util
import os
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location(
    "audio_pipeline", os.path.join(HERE, "..", "tools", "audio_pipeline.py"))
ap = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ap)

SR = 22050


def tone_sequence(notes, beat, rate=SR):
    """반음 번호 목록을 박자 길이로 이어 붙인 스테레오 신호."""
    out = []
    for n in notes:
        t = np.arange(int(beat * rate)) / rate
        env = np.minimum(1.0, t * 40) * np.exp(-t * 3)
        out.append(0.3 * np.sin(2 * np.pi * 220 * 2 ** (n / 12.0) * t) * env)
    mono = np.concatenate(out)
    return np.stack([mono, mono], axis=1).astype(np.float32)


class AudioPipelineTest(unittest.TestCase):
    def test_edge_silence_and_trim(self):
        body = tone_sequence([0, 4, 7], 0.5)
        pad = np.zeros((SR, 2), dtype=np.float32)
        data = np.vstack([pad, body, pad, pad])
        lead, tail = ap.edge_silence(data, SR)
        self.assertAlmostEqual(lead, 1.0, delta=0.02)
        self.assertGreater(tail, 1.9)
        trimmed = ap.trim_silence(data, SR)
        self.assertLess(len(trimmed), len(body) + int(0.2 * SR))

    def test_clipping_counts_runs(self):
        data = np.zeros((100, 2), dtype=np.float32)
        data[10:13] = 1.0
        data[50] = -1.0
        samples, runs = ap.clipping(data)
        self.assertEqual(samples, 4)
        self.assertEqual(runs, 2)

    def test_loop_candidates_find_repeating_phrase(self):
        intro = tone_sequence([12, 11, 9, 7], 0.75)            # 3초 인트로
        phrase = tone_sequence([0, 4, 7, 5, 2, 9, 7, 4], 1.0)   # 8초 반복 악구
        data = np.vstack([intro] + [phrase] * 8)                # 약 67초
        cands = ap.loop_candidates(data, SR, min_len=20.0)
        self.assertTrue(cands)
        start, end, score = cands[0]
        length = end - start
        # 반복 길이는 악구 길이(8초)의 배수에 가까워야 한다.
        self.assertAlmostEqual(length / 8.0, round(length / 8.0), delta=0.06)
        self.assertGreater(score, 0.5)

    def test_loop_crossfade_shapes(self):
        data = tone_sequence([0, 2, 4, 5, 7, 9, 11, 12], 1.0)
        out, loop_start = ap.loop_crossfade(data, SR, 2.0, 6.0, xfade=0.5)
        self.assertEqual(len(out), 6 * SR)
        self.assertEqual(loop_start, 2.0)
        # 크로스페이드 구간 밖은 원본 그대로.
        np.testing.assert_array_equal(out[:2 * SR], data[:2 * SR])
        np.testing.assert_array_equal(out[int(2.5 * SR):], data[int(2.5 * SR):6 * SR])
        # 구간 시작의 첫 표본은 end 직후 표본(이음매 연속).
        np.testing.assert_allclose(out[2 * SR], data[6 * SR], atol=1e-6)
        with self.assertRaises(ValueError):
            ap.loop_crossfade(data, SR, 2.0, 2.3, xfade=0.5)

    def test_fade_out_ends_silent(self):
        data = np.ones((SR, 2), dtype=np.float32)
        out = ap.fade_out(data, SR, 0.5)
        self.assertAlmostEqual(float(out[-1, 0]), 0.0, places=5)
        self.assertEqual(float(out[0, 0]), 1.0)


if __name__ == "__main__":
    unittest.main()
