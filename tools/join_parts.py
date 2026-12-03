"""join_parts.py: join per-scene narration files into one track, with one word-timing file, plus a sped-up copy.

    python3 tools/join_parts.py projects/01-metapsi-bia/audio/lucas_parts --gap 0.6 --speed 1.15

Reads NNF.mp3 and NNF_words.json (Whisper words, from voice_check-style transcription) in order, places them `gap`
seconds apart and writes full.wav, full_words.json and parts.json. With --speed, also full_fast.wav (atempo, pitch
kept) and fast_words.json (every time divided by the speed; --tag names them), so a fast cut's animation follows its voice.
"""
import argparse, json, re, subprocess
from pathlib import Path


def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dir'); ap.add_argument('--gap', type=float, default=0.6); ap.add_argument('--speed', type=float)
    ap.add_argument('--tag', default='fast', help='names of the sped-up files: full_<tag>.wav, <tag>_words.json')
    a = ap.parse_args()
    D = Path(a.dir)
    files = sorted(f for f in D.glob('*F.mp3') if re.fullmatch(r'\d+F\.mp3', f.name))
    t, words, parts = 0.0, [], []
    for f in files:
        d = dur(f)
        for w, s, e in json.load(open(D / f.name.replace('.mp3', '_words.json'))):
            words.append([w, round(s + t, 3), round(e + t, 3)])
        parts.append({'file': f.name, 'start': round(t, 3), 'duration': round(d, 3)})
        t += d + a.gap
    json.dump(words, open(D / 'full_words.json', 'w'), ensure_ascii=False)
    json.dump(parts, open(D / 'parts.json', 'w'), indent=1)
    n = len(files)
    flt = ''.join(f'[{k}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur={a.gap}[a{k}];' for k in range(n))
    flt += ''.join(f'[a{k}]' for k in range(n)) + f'concat=n={n}:v=0:a=1[o]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + sum([['-i', str(f)] for f in files], []) +
                   ['-filter_complex', flt, '-map', '[o]', str(D / 'full.wav')], check=True)
    print(f'{n} parts -> full.wav {dur(D / "full.wav"):.2f} s')
    if a.speed:
        out = D / f'full_{a.tag}.wav'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(D / 'full.wav'), '-af', f'atempo={a.speed}', str(out)], check=True)
        json.dump([[w, round(s / a.speed, 3), round(e / a.speed, 3)] for w, s, e in words], open(D / f'{a.tag}_words.json', 'w'), ensure_ascii=False)
        print(f'x{a.speed} -> {out.name} {dur(out):.2f} s')


if __name__ == '__main__':
    main()
