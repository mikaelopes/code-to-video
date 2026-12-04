"""The stage 8 and 9 checks must catch effects over the voice, a file off the reel spec and a file without faststart
(a test of the test). Run: python3 -m pytest tools/tests -q"""
import json, struct, sys, wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import stage_check as sc  # noqa: E402

SR = 8000


def write(path, x):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


def stems(tmp_path, fx_level):
    """2 s of 'voice' (a tone at 0.3 for the first second, said as one word) and one effect at 0.5 s."""
    t = np.arange(2 * SR) / SR
    voice = np.where(t < 1, 0.3 * np.sin(2 * np.pi * 220 * t), 0)
    fx = np.zeros_like(t); fx[int(0.5 * SR):int(0.6 * SR)] = fx_level * np.sin(2 * np.pi * 880 * t[:int(0.1 * SR)])
    write(tmp_path / 'voice.wav', voice); write(tmp_path / 'sfx.wav', fx)
    (tmp_path / 'words.json').write_text(json.dumps([['palavra', 0.0, 1.0]]))
    return tmp_path


def test_a_quiet_effect_under_the_voice_passes(tmp_path):
    p = stems(tmp_path, 0.05)                  # about 15.6 dB under the voice
    assert sc.fx_margin(p, p / 'words.json') >= sc.FX_UNDER_DB


def test_an_effect_as_loud_as_the_voice_fails(tmp_path):
    p = stems(tmp_path, 0.3)
    assert sc.fx_margin(p, p / 'words.json') < sc.FX_UNDER_DB


GOOD = {'streams': [dict(sc.REEL, codec_type='video'), {'codec_type': 'audio', 'codec_name': 'aac'}]}


def test_the_reel_spec_passes_and_catches_a_wrong_pixel_format():
    assert sc.reel_spec(GOOD) == []
    bad = {'streams': [dict(sc.REEL, codec_type='video', pix_fmt='yuv444p'), GOOD['streams'][1]]}
    assert sc.reel_spec(bad) == ['pix_fmt yuv444p (want yuv420p)']


def atoms(path, order):
    with open(path, 'wb') as f:
        for kind in order:
            f.write(struct.pack('>I4s', 16, kind.encode()) + b'\0' * 8)
    return path


def test_faststart_needs_moov_before_mdat(tmp_path):
    assert sc.faststart(atoms(tmp_path / 'a.mp4', ['ftyp', 'moov', 'mdat'])) is True
    assert sc.faststart(atoms(tmp_path / 'b.mp4', ['ftyp', 'mdat', 'moov'])) is False
