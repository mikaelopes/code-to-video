"""sound.py: the music bed and the sound effects of a cut, generated in code, mixed under the narration.

    python3 tools/sound.py --voice projects/01-metapsi-bia/audio/lucas_parts/full.wav \
        --words projects/01-metapsi-bia/audio/lucas_parts/full_words.json \
        --events projects/01-metapsi-bia/audio/sfx_lucas.json --out projects/01-metapsi-bia/audio/mix_lucas.wav

Everything is synthesised with numpy, deterministically (fixed seeds), so a re-render gives the same sound:
- Bed: a calm pad (additive synthesis, slow chords). In the low mood it is darker, in a minor colour. From the
  mood turn it opens: brighter harmonics, a major progression and a soft plucked arpeggio. It ducks under the voice
  (word timings) and swells a little in the pauses.
- Effects, one at a time and always under the voice (MOTION.md): a paper tap when a card lands, a soft pop for
  chips, a short air whoosh for titles, ticks while a number counts and a small bell when it lands, a rising tone
  while a chart fills, a pen tick on a scale answer, the pencil on the desk, and a chime on the turn to bright.
The mix is normalised for Reels (-14 LUFS, true peak -1.5 dB) with ffmpeg loudnorm.
"""
import argparse, json, subprocess, tempfile, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def note(n):        # midi -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def env_adsr(n, a, r, sr=SR):
    e = np.ones(n)
    ia, ir = min(n // 2, int(a * sr)), min(n // 2, int(r * sr))   # a short last segment gets a shorter swell
    if ia: e[:ia] = np.linspace(0, 1, ia) ** 2
    if ir: e[-ir:] *= np.linspace(1, 0, ir) ** 2
    return e


def bandnoise(n, lo, hi, seed=0):
    """noise band-limited in the frequency domain (no scipy here)"""
    x = np.random.default_rng(seed).standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)


# ---------------------------------------------------------------- effects
def sfx_pop():
    n = int(0.09 * SR); t = np.arange(n) / SR
    f = 760 * np.exp(-t * 6)                      # 760 Hz falling
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38)
    return 0.16 * y


def sfx_land():
    n = int(0.16 * SR); t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * 150 * t * (1 - 0.3 * t)) * np.exp(-t * 30)
    paper = bandnoise(n, 900, 5000, 11) * np.exp(-t * 70)
    return 0.15 * thump + 0.07 * paper


def sfx_whoosh(d=0.42, seed=3):
    n = int(d * SR); t = np.arange(n) / SR
    parts, k = [], 6                              # a sweep from dark to airy, in short bands
    y = np.zeros(n)
    for i in range(k):
        seg = bandnoise(n, 250 + i * 450, 700 + i * 700, seed + i)
        w = np.exp(-((t / d - (i + 0.5) / k) ** 2) / 0.02)
        y += seg * w
    y *= np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return 0.05 * y / (np.abs(y).max() + 1e-9)


def sfx_bell(f0=1046.5, d=1.4, amp=0.07):
    n = int(d * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 3.2), (2.76, 0.35, 6), (5.4, 0.15, 11)))
    return amp * y * np.minimum(1, t / 0.004)


def sfx_ticks(d):
    n = int((d + 0.05) * SR); y = np.zeros(n)
    k = max(1, int(d / 0.075))
    for i in range(k):
        f = 1300 + 900 * i / k
        m = int(0.018 * SR); tt = np.arange(m) / SR
        s = int(i * 0.075 * SR)
        y[s:s + m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 260) * (0.35 + 0.65 * i / k)
    return 0.05 * y


def sfx_rise(d):
    n = int(d * SR); t = np.arange(n) / SR
    f = 330 * 2 ** (t / d)                        # one octave up over the fill
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return 0.035 * y * np.sin(np.pi * t / d) ** 0.7


def sfx_tick():
    n = int(0.04 * SR); t = np.arange(n) / SR
    return 0.11 * (np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 180) + 0.5 * bandnoise(n, 2000, 7000, 5) * np.exp(-t * 300))


def sfx_tap():
    n = int(0.05 * SR); t = np.arange(n) / SR
    return 0.06 * (np.sin(2 * np.pi * 320 * t) * np.exp(-t * 90) + 0.6 * bandnoise(n, 2500, 8000, 9) * np.exp(-t * 400))


def sfx_turn():
    y = np.zeros(int(2.4 * SR))
    for i, m in enumerate((72, 76, 79, 84)):      # C major, rising, soft
        b = sfx_bell(note(m), 2.0, 0.045)
        s = int(i * 0.12 * SR); y[s:s + len(b)] += b
    return y


# ---------------------------------------------------------------- bed
LOW = [(45, [57, 60, 64, 67, 71]), (41, [57, 60, 64, 65, 69]), (48, [55, 60, 64, 67, 71]), (43, [55, 59, 62, 67, 69])]   # Am9 Fmaj7 Cmaj7 G6
HIGH = [(41, [60, 65, 69, 72, 76]), (48, [60, 64, 67, 72, 74]), (43, [62, 67, 71, 74, 79]), (45, [60, 64, 69, 72, 76])]  # Fmaj9 Cadd9 G Am


def pad_voice(freq, n, bright, phase_seed):
    t = np.arange(n) / SR
    r = np.random.default_rng(phase_seed)
    y = np.zeros(n)
    for h in range(1, 8):
        a = (1 / h ** 1.6) * (bright ** max(0, h - 2) if h > 2 else 1)
        if a < 1e-3: continue
        for det in (-0.004, 0.004):               # two slightly detuned copies: slow beating, no filter needed
            y += a * np.sin(2 * np.pi * freq * h * (1 + det) * t + r.uniform(0, 6.28))
    return y


def bed_env(duration, moods, chord_len=6.0):
    """the bed, chord by chord, each with its own swell, crossfading into the next"""
    n = int(duration * SR); L = np.zeros(n); R = np.zeros(n)
    turn = next((m['at'] for m in moods if m.get('at') is not None and m['to'] == 'bright'), duration + 1)
    c0, k = 0.0, 0
    while c0 < duration:
        bright = c0 + chord_len / 2 >= turn
        root, notes = (HIGH if bright else LOW)[k % 4]
        s = int(c0 * SR); e = min(n, int((c0 + chord_len + 2.6) * SR)); m = e - s
        env = env_adsr(m, 2.2, 2.6)
        bass = pad_voice(note(root), m, 0.2, k) * 0.28
        L[s:e] += bass * env; R[s:e] += bass * env
        for j, nn in enumerate(notes):
            v = pad_voice(note(nn), m, 0.5 if bright else 0.3, 100 + 10 * k + j) * 0.16 * env
            pan = 0.2 + 0.6 * j / (len(notes) - 1)
            L[s:e] += v * (1 - pan); R[s:e] += v * pan
        if bright:   # a soft plucked arpeggio over the bright part, 8th notes at 76 bpm
            step = 60 / 76 / 2
            for i in range(int(chord_len / step)):
                nn = notes[[0, 2, 4, 2, 1, 3, 4, 3][i % 8]] + 12
                p = sfx_bell(note(nn), 1.1, 0.022)
                a = s + int(i * step * SR)
                if a + len(p) < n: L[a:a + len(p)] += p * 0.8; R[a:a + len(p)] += p
        c0 += chord_len; k += 1
    g = np.max(np.abs(np.stack([L, R]))) + 1e-9
    return L / g, R / g


# ---------------------------------------------------------------- mix
def read_wav_mono(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def voice_activity(words, n, pad=0.18):
    a = np.zeros(n)
    for _, s, e in words:
        a[max(0, int((s - pad) * SR)):min(n, int((e + pad) * SR))] = 1
    k = int(0.25 * SR)                            # smooth 0.25 s so the bed breathes, not pumps
    c = np.convolve(a, np.ones(k) / k, mode='same')
    return np.clip(c, 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', required=True); ap.add_argument('--words', required=True)
    ap.add_argument('--events', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--bed-db', type=float, default=-15.0, help='bed level in the pauses, relative to full scale')
    ap.add_argument('--duck-db', type=float, default=-6.0, help='extra bed reduction under the voice')
    ap.add_argument('--no-sfx', action='store_true'); ap.add_argument('--no-bed', action='store_true')
    ap.add_argument('--stems', help='also write voice.wav, bed.wav and sfx.wav (mono, at their level in the mix, before\n'
                    'loudnorm) into this folder, for tools/stage_check.py sound')
    a = ap.parse_args()
    E = json.load(open(a.events)); words = json.load(open(a.words))
    dur = E['duration']; n = int(dur * SR)
    v = read_wav_mono(a.voice)[:n]; v = np.pad(v, (0, n - len(v)))
    v = v / (np.abs(v).max() + 1e-9) * 0.9
    act = voice_activity(words, n)
    bright_w = np.zeros(n)
    for m in E['moods']:
        if m['to'] == 'bright':
            s = int((m.get('at', m['start'])) * SR)
            ramp = int(m.get('dur', 0.01) * SR) or 1
            bright_w[s:s + ramp] = np.linspace(0, 1, min(ramp, n - s))
            bright_w[s + ramp:] = 1
            break
    Lb = Rb = np.zeros(n)
    if not a.no_bed:
        Lb, Rb = bed_env(dur, E['moods'])
        g = 10 ** (a.bed_db / 20) * 10 ** ((a.duck_db * act) / 20) * (1 + 0.4 * bright_w)
        fade = np.minimum(1, np.arange(n) / (1.5 * SR)) * np.minimum(1, (n - np.arange(n)) / (2.5 * SR))
        Lb, Rb = Lb * g * fade, Rb * g * fade
    Ls, Rs = np.zeros(n), np.zeros(n)
    if not a.no_sfx:
        last = -9
        make = {'pop': sfx_pop, 'land': sfx_land, 'whoosh': sfx_whoosh, 'mark': sfx_tick, 'tap': sfx_tap, 'turn': sfx_turn}
        for e in E['events']:
            k, t = e['kind'], e['t']
            if k == 'cut': continue                         # the cut is carried by what comes in after it
            if k not in ('turn',) and t - last < 0.14: continue   # never two at once
            parts = []
            if k == 'count': parts = [(0, sfx_ticks(e['dur'])), (e['dur'], sfx_bell(1318.5, 1.3, 0.06))]
            elif k == 'fill': parts = [(0, sfx_rise(e['dur'])), (e['dur'], sfx_bell(1046.5, 1.2, 0.05))]
            else: parts = [(0, make[k]())]
            for off, y in parts:
                s = int((t + off) * SR)
                if s >= n: continue
                if s < 0: y, s = y[-s:], 0                 # an entrance anchored just before 0 s
                y = y[:n - s]
                pan = 0.5 if k in ('turn', 'count', 'fill') else 0.42 + 0.16 * ((int(t * 10) % 3) / 2)
                Ls[s:s + len(y)] += y * (1 - pan) * 2; Rs[s:s + len(y)] += y * pan * 2
            last = t
        sg = 10 ** ((-3.0 * act) / 20)                       # effects step back a little under the voice
        Ls, Rs = Ls * sg, Rs * sg
    L = v + Lb + Ls; R = v + Rb + Rs
    st = np.stack([L, R], 1)
    scale = 1 / max(1.0, np.abs(st).max() / 0.98)
    st *= scale
    if a.stems:
        import os
        os.makedirs(a.stems, exist_ok=True)
        for name, x in (('voice', v), ('bed', (Lb + Rb) / 2), ('sfx', (Ls + Rs) / 2)):
            with wave.open(os.path.join(a.stems, name + '.wav'), 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
                w.writeframes((np.clip(x * scale, -1, 1) * 32767).astype('<i2').tobytes())
    with tempfile.NamedTemporaryFile(suffix='.wav') as tmp:
        with wave.open(tmp.name, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((st * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp.name, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), a.out], check=True)
    print(f'mix -> {a.out} ({dur:.1f} s)')


if __name__ == '__main__':
    main()
