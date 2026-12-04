"""Stage 4 (voice): narrate every scene of the script, hear it back with Whisper, and join the scenes into one track.

    python3 tools/voice_build.py projects/02-how-we-made-it [--voice ...] [--rate +8%] [--gap 0.6] [--speed 1.2]

For each scene of script.md:
- Azure synthesis (tools/voice_azure.py: the 'say', 'azure_sub' and 'azure_ipa' rewrites, and min_gap pauses);
- Whisper with word times;
- a word-by-word comparison with the script.

The scenes are joined `gap` seconds apart (tools/join_parts.py). With --speed, the track is sped up (pitch kept) and
the word times scaled.

Writes, in the project:
- audio/voice/NNF.mp3, full.wav (and full_<speed>.wav): media, kept out of git;
- voice/words.json: Whisper words of the final track, [[word, start, end]];
- voice/manifest.json: the script's sha1, voice, rate, gap, speed, length, and per scene the duration, the Whisper
  differences and the measured pause after each mark. stage_check.py voice reads it;
- voice/whisper_report.md: the same, for Mikael at the voice gate.
It logs the length in the stage 4 ticket's review log.

Whisper is given the script's names as vocabulary (capitalised words inside a sentence). Hearings that are Whisper's
spelling, not the voice's mistake, are accepted in pronunciation.json under 'heard_as' once Mikael has listened:
{"cotovelos": ["cutovê-los"]} means hearing "cutovê-los" where the script says "cotovelos" is not an error. Needs faster-whisper
and the Azure key on the network proxy (see voice_azure.py).
"""
import argparse, datetime, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from script_text import narration, load_lex, apply_say
import voice_azure
from voice_check import norm, pcm16k

ROOT = Path(__file__).resolve().parent.parent


def script_sha(project):
    return hashlib.sha1((project / 'script.md').read_bytes()).hexdigest()


def heard(text, lex):
    """Whisper's text with accepted mishearings mapped back to the script word."""
    for word, forms in lex.get('heard_as', {}).items():
        for form in [forms] if isinstance(forms, str) else forms:
            text = re.sub(r'(?<![\wÀ-ÿ])' + re.escape(form) + r'(?![\wÀ-ÿ])', word, text, flags=re.I)
    return text


def differences(ref_text, hyp_text, lex):
    import difflib
    say = lex.get('say', {})
    ref, hyp = norm(ref_text, say), norm(heard(hyp_text, lex), say)
    ops = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False).get_opcodes()
    return [[' '.join(ref[i1:i2]), ' '.join(hyp[j1:j2])] for op, i1, i2, j1, j2 in ops if op != 'equal']


def silences(audio, floor_db=-40, shortest=0.12):
    """[(start, end)] of the silences inside an audio file (ffmpeg silencedetect)."""
    r = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(audio), '-af', f'silencedetect=noise={floor_db}dB:d={shortest}',
                        '-f', 'null', '-'], capture_output=True, text=True)
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r.stderr)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)]
    return list(zip(st, en))


def pauses(text, words, audio):
    """The silence after each mark of the narration (the scene's last word excluded), measured in the audio. Whisper's
    word times only say where in the audio each mark falls (they drift too much to measure a pause by): each mark takes
    the longest unused silence starting within 0.6 s of its word's end. No silence there means a gap of 0."""
    from timing import align
    sw = text.split()
    times = align(sw, words)
    sil = [s for s in silences(audio) if s[0] > 0.05]
    used, out = set(), []
    for i, w in enumerate(sw[:-1]):
        m = re.search(r'[,:;.?!]$', w)
        if not m:
            continue
        near = [k for k, (a, b) in enumerate(sil) if k not in used and abs(a - times[i][1]) <= 0.6]
        k = max(near, key=lambda k: sil[k][1] - sil[k][0], default=None)
        if k is not None:
            used.add(k)
        out.append({'after': w, 'kind': voice_azure.break_kind(m.group(0), ' '.join(sw[i + 1:i + 3])),
                    'gap': round(sil[k][1] - sil[k][0], 3) if k is not None else 0.0})
    return out


def vocabulary(texts, lex):
    """Names Whisper should know: capitalised words that do not start a sentence, plus the 'say' keys."""
    names = set()
    for t in texts.values():
        for prev, w in zip([''] + t.split(), t.split()):
            w = w.strip(',.:;?!"')
            if w[:1].isupper() and prev and not re.search(r'[.?!:]$', prev):
                names.add(w)
    return 'Vocabulário: ' + ', '.join(sorted(names)) + '.'


def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--voice', default=voice_azure.VOICE); ap.add_argument('--rate', default='+8%')
    ap.add_argument('--gap', type=float, default=0.6); ap.add_argument('--speed', type=float)
    ap.add_argument('--model', default='small')
    a = ap.parse_args()
    P = Path(a.project) if Path(a.project).is_absolute() else ROOT / a.project
    lex = load_lex(P)
    texts = narration(P / 'script.md')
    A = P / 'audio' / 'voice'
    shutil.rmtree(A, ignore_errors=True); A.mkdir(parents=True)
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device='cpu', compute_type='int8')
    prompt = vocabulary(texts, lex)
    print(prompt)
    scenes = []
    for n in sorted(texts):
        mp3 = A / f'{n:02d}F.mp3'
        voice_azure.synth(voice_azure.ssml(apply_say(texts[n], lex), a.voice, lex, a.rate), mp3)
        segs, _ = model.transcribe(pcm16k(str(mp3)), language='pt', beam_size=5, temperature=0, word_timestamps=True,
                                   initial_prompt=prompt)
        segs = list(segs)
        words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
        json.dump(words, open(A / f'{n:02d}F_words.json', 'w'), ensure_ascii=False)
        scenes.append({'n': n, 'duration': round(dur(mp3), 3), 'heard': ' '.join(s.text.strip() for s in segs),
                       'differences': differences(texts[n], ' '.join(s.text for s in segs), lex),
                       'pauses': pauses(texts[n], words, mp3)})
        print(f"scene {n}: {scenes[-1]['duration']:.1f} s, {len(scenes[-1]['differences'])} differences")
    cmd = [sys.executable, str(ROOT / 'tools' / 'join_parts.py'), str(A), '--gap', str(a.gap)]
    if a.speed:
        cmd += ['--speed', str(a.speed), '--tag', f'x{a.speed}']
    subprocess.run(cmd, check=True)
    track = A / (f'full_x{a.speed}.wav' if a.speed else 'full.wav')
    words_src = A / (f'x{a.speed}_words.json' if a.speed else 'full_words.json')
    V = P / 'voice'; V.mkdir(exist_ok=True)
    shutil.copy(words_src, V / 'words.json')
    length = round(dur(track), 2)
    manifest = {'script_sha1': script_sha(P), 'voice': a.voice, 'rate': a.rate, 'gap': a.gap, 'speed': a.speed,
                'track': str(track.relative_to(P)), 'words': 'voice/words.json', 'length_s': length, 'scenes': scenes}
    json.dump(manifest, open(V / 'manifest.json', 'w'), ensure_ascii=False, indent=1)
    write_report(V / 'whisper_report.md', manifest, lex)
    sys.path.insert(0, str(ROOT / 'tools'))
    from pipeline_state import Board
    b = Board(P)
    b._log(4, 'Review log', f'- {datetime.date.today()} · voice built · length {length} s · {a.voice} {a.rate}'
           + (f' x{a.speed}' if a.speed else '') + ' · voice/whisper_report.md')
    b.save()
    print(f'{track.relative_to(P)}: {length} s')


def write_report(path, m, lex):
    gap = lex['min_gap']
    lines = [f"# Whisper report", '',
             f"{m['voice']}, rate {m['rate']}" + (f", sped up x{m['speed']}" if m['speed'] else '')
             + f", {m['gap']} s between scenes: **{m['length_s']} s**. Script sha1 `{m['script_sha1'][:10]}`.", '',
             '| Scene | Length | Whisper differences (script → heard) | Shortest pause vs min_gap |', '|---|---|---|---|']
    for s in m['scenes']:
        diffs = '; '.join(f'"{r}" → "{h}"' for r, h in s['differences']) or 'none'
        short = min(s['pauses'], key=lambda p: p['gap'] - gap[p['kind']], default=None)
        pz = f"after \"{short['after']}\": {short['gap']} s ({short['kind']} {gap[short['kind']]} s)" if short else '-'
        lines.append(f"| {s['n']} | {s['duration']} s | {diffs} | {pz} |")
    lines += ['', 'Heard, per scene:', ''] + [f"{s['n']}. {s['heard']}" for s in m['scenes']]
    path.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
