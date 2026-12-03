"""Narration with edge-tts, plus word timings, per scene of a project's script.md.

The narration text is read from script.md itself (the "**Narration:** "..."" line of each "## N." scene), so the voice
can never drift from the approved script. Numbers are spelled out with the 'say' table of
<project>/voice/pronunciation.json. For each scene it writes, in <project>/audio/:
  sNN.mp3          the voice (media: kept out of git)
  sNN.words.json   [{"w": "Ela", "t": 0.10, "d": 0.21}, ...]  word start and duration in seconds (committed)
and, with --preview, preview.mp3: the scenes back to back with 0.6 s between them.

Pauses: the scene is synthesised in one request, which keeps the intonation fluid (one request per phrase sounded
choppy, see docs/journal.md). The engine's pauses are short, so afterwards each punctuation boundary is widened to
at least 'min_gap' seconds by inserting silence in the gap the voice already leaves there. Word timings are shifted to
match. edge-tts takes no SSML, so this is the only control over pauses it allows.

python3 tools/voice.py projects/01-metapsi-bia --scenes 1,2,5,7,9 [--preview] [--voice NAME] [--out DIR]

Voice and rate come from MOTION.md. edge-tts (aiohttp) ignores HTTPS_PROXY, so the proxy is passed explicitly.
"""
import argparse, asyncio, difflib, json, os, re, subprocess, sys
import numpy as np

VOICE, RATE = 'pt-BR-ThalitaMultilingualNeural', '+8%'
SR = 24000


def narration(script_path):
    s = open(script_path, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^## (\d+)\. .*?\n\*\*Narration:\*\* "(.*?)"\n', s, re.S | re.M):
        out[int(m.group(1))] = ' '.join(m.group(2).split())
    return out


def load_lex(project):
    p = os.path.join(project, 'voice', 'pronunciation.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'say': {}}


def apply_say(text, lex):
    for k in sorted(lex.get('say', {}), key=len, reverse=True):
        text = text.replace(k, lex['say'][k])
    return text


async def synth(text, voice, proxy):
    import edge_tts
    c = edge_tts.Communicate(text, voice, rate=RATE, proxy=proxy, boundary='WordBoundary')
    buf, words = bytearray(), []
    async for chunk in c.stream():
        if chunk['type'] == 'audio':
            buf += chunk['data']
        elif chunk['type'] == 'WordBoundary':   # offsets in 100 ns ticks
            words.append({'w': chunk['text'], 't': chunk['offset'] / 1e7, 'd': chunk['duration'] / 1e7})
    return bytes(buf), words


def decode(mp3_bytes):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       input=mp3_bytes, capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def encode(a, path):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    '-c:a', 'libmp3lame', '-b:a', '96k', path], input=a.astype(np.float32).tobytes(), check=True)


def boundaries(text, words, min_gap):
    """[(index of the word after the boundary, wanted gap)] for each , : . ? ! in the text."""
    toks = re.findall(r"[\wÀ-ÿ'-]+|[,:;.?!…]", text)
    tw = [t for t in toks if re.match(r"[\wÀ-ÿ]", t)]
    norm = lambda s: re.sub(r"[^\wà-ÿ]", '', s.lower())
    sm = difflib.SequenceMatcher(a=[norm(t) for t in tw], b=[norm(w['w']) for w in words], autojunk=False)
    tmap = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            tmap[blk.a + k] = blk.b + k
    turns = ('E se', 'Mas', 'Agora', 'Então', 'De volta', 'Um:', 'Dois:', 'Três:')
    out, wi = [], 0
    for i, t in enumerate(toks):
        if re.match(r"[\wÀ-ÿ]", t):
            wi += 1
            continue
        if wi >= len(tw) or wi not in tmap or (wi - 1) not in tmap:
            continue
        rest = ' '.join(toks[i + 1:i + 3])
        kind = {',': 'comma', ':': 'colon', ';': 'colon', '?': 'question'}.get(t, 'sentence')
        if kind in ('sentence', 'question') and rest.startswith(turns):
            kind = 'turn'
        out.append((tmap[wi], min_gap[kind]))
    return out


def stretch(audio, words, bnds):
    """Insert silence mid-gap so each boundary's gap is at least the wanted length."""
    cuts = []
    for wi, want in bnds:
        prev_end = words[wi - 1]['t'] + words[wi - 1]['d']
        nxt = words[wi]['t']
        add = want - (nxt - prev_end)
        if add > 0.01:
            cuts.append(((prev_end + nxt) / 2, add))
    pieces, last, shift, new_words = [], 0, 0.0, []
    cuts.sort()
    ci = 0
    for w in words:
        while ci < len(cuts) and cuts[ci][0] <= w['t']:
            at, add = cuts[ci]
            s = int(at * SR)
            pieces += [audio[last:s], np.zeros(int(add * SR), np.float32)]
            last, shift, ci = s, shift + add, ci + 1
        new_words.append({'w': w['w'], 't': round(w['t'] + shift, 3), 'd': round(w['d'], 3)})
    pieces.append(audio[last:])
    return np.concatenate(pieces), new_words, len(cuts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--scenes', required=True)
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--voice', default=VOICE)
    ap.add_argument('--out', help='output folder (default <project>/audio)')
    ap.add_argument('--no-stretch', action='store_true', help="keep the engine's own pauses")
    a = ap.parse_args()
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    lex = load_lex(a.project)
    texts = narration(os.path.join(a.project, 'script.md'))
    out = a.out or os.path.join(a.project, 'audio')
    os.makedirs(out, exist_ok=True)
    made = []
    for n in [int(x) for x in a.scenes.split(',')]:
        if n not in texts:
            sys.exit(f'scene {n}: no narration line in script.md')
        spoken = apply_say(texts[n], lex)
        raw, words = asyncio.run(synth(spoken, a.voice, proxy))
        audio, added = decode(raw), 0
        if not a.no_stretch and 'min_gap' in lex:
            audio, words, added = stretch(audio, words, boundaries(spoken, words, lex['min_gap']))
        else:
            words = [{'w': w['w'], 't': round(w['t'], 3), 'd': round(w['d'], 3)} for w in words]
        mp3 = os.path.join(out, f's{n:02d}.mp3')
        encode(audio, mp3)
        dur = round(len(audio) / SR, 3)
        json.dump({'scene': n, 'voice': a.voice, 'rate': RATE, 'text': texts[n], 'spoken': spoken, 'duration': dur,
                   'min_gap': None if a.no_stretch else lex.get('min_gap'), 'words': words},
                  open(os.path.join(out, f's{n:02d}.words.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f's{n:02d}: {len(words)} words, {dur:.1f}s, {added} pauses widened')
        made.append(mp3)
    if a.preview:
        gap = np.zeros(int(0.6 * SR), np.float32)
        allp = []
        for m in made:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-i', m, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                               capture_output=True, check=True)
            allp += [np.frombuffer(r.stdout, np.float32), gap]
        encode(np.concatenate(allp), os.path.join(out, 'preview.mp3'))
        print('preview ->', os.path.join(out, 'preview.mp3'))


if __name__ == '__main__':
    main()
