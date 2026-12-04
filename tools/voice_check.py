"""Pronunciation check: transcribe narration audio with Whisper and compare it with the script, word by word.

A word Whisper hears differently is a word a listener may hear differently too. It is a flag for the ear, not a
verdict: Whisper also errs on names and on numbers. Both sides are normalised (lower case, no punctuation, and the
'say' rewrites of <project>/voice/pronunciation.json, so "0,72" and "zero vírgula setenta e dois" match).

python3 tools/voice_check.py projects/01-metapsi-bia --scene 2 audio/ab/s02_*.mp3
Needs faster-whisper; the 'small' model (~480 MB) downloads on first use.
"""
import argparse, difflib, json, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from script_text import narration


def norm(text, say):
    for k in sorted(say, key=len, reverse=True):
        text = text.replace(k, say[k])
    text = text.lower().replace('pra ', 'para ').replace('pros ', 'para os ')
    digits = ['zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez']
    return [digits[int(w)] if w.isdigit() and int(w) <= 10 else w for w in re.findall(r"[\wà-ÿ]+", text)]


def pcm16k(path):
    # decoded by ffmpeg, not faster-whisper's PyAV (its av version rejects faster-whisper's open() arguments)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('--scene', type=int, required=True); ap.add_argument('audio', nargs='+')
    ap.add_argument('--model', default='small')
    ap.add_argument('--verbose', action='store_true', help='print the full transcription')
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    m = WhisperModel(a.model, device='cpu', compute_type='int8')
    say = json.load(open(os.path.join(a.project, 'voice', 'pronunciation.json'), encoding='utf-8'))['say']
    ref = norm(narration(os.path.join(a.project, 'script.md'))[a.scene], say)
    for path in a.audio:
        segs, _ = m.transcribe(pcm16k(path), language='pt', beam_size=5, temperature=0)
        heard = ' '.join(s.text for s in segs)
        hyp = norm(heard, say)
        sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
        diffs = [(' '.join(ref[i1:i2]), ' '.join(hyp[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
        errs = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal')
        if a.verbose:
            print('  heard:', heard.strip())
        print(f'{os.path.basename(path):34s} WER {errs / len(ref):5.1%}  ' + ('; '.join(f'"{r}" -> "{h}"' for r, h in diffs) or 'all words match'))


if __name__ == '__main__':
    main()
