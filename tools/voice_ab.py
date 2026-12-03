"""A/B of narration engines for one scene: edge-tts as it is, edge-tts phrased, and Kokoro phrased.

Reads the scene's narration from script.md and <project>/voice/pronunciation.json:
  say    text rewrites for every engine (numbers spoken in full)
  ipa    phonemes per word, Kokoro only (edge-tts accepts plain text, no SSML)
  fix    regex repairs on espeak-ng phonemes (e.g. the schwa espeak puts after a tap r: "parə-te")
  pause  silence between phrases, by the punctuation that ends the phrase; a longer one before a turn ("E se...")

"Phrased" means one synthesis per phrase, then the phrases joined with designed silences, instead of one long
request whose pauses the engine picks. Writes <project>/audio/ab/sNN_<variant>.mp3 (media, gitignored) and
sNN_<variant>.json with the phrase starts and, for edge, word timings.

python3 tools/voice_ab.py projects/01-metapsi-bia --scenes 2,7 [--kokoro-voices pm_alex,pm_santa] [--speed 1.05]
"""
import argparse, asyncio, json, os, re, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from voice import narration, VOICE, RATE   # same script reader, voice and rate as the main track

SR = 24000
KOKORO_DIR = os.environ.get('KOKORO_DIR', '/home/user/models/kokoro')


def load_lex(project):
    return json.load(open(os.path.join(project, 'voice', 'pronunciation.json'), encoding='utf-8'))


def apply_say(text, lex):
    for k in sorted(lex['say'], key=len, reverse=True):
        text = text.replace(k, lex['say'][k])
    return text


def phrases(text, lex):
    """[(phrase, pause_after)]: split after , : . ? ! and give each split its silence."""
    p = lex['pause']
    parts = re.findall(r'[^,:.?!]+[,:.?!]*', text)
    out = []
    for i, ph in enumerate(parts):
        ph = ph.strip()
        if not ph:
            continue
        end = ph[-1]
        gap = {',': p['comma'], ':': p['colon'], '?': p['question'], '!': p['sentence']}.get(end, p['sentence'])
        nxt = parts[i + 1].strip() if i + 1 < len(parts) else ''
        if end in '.?!' and any(nxt.startswith(w) for w in p['turn_words']):
            gap = p['turn']
        out.append((ph, gap if nxt else 0.0))
    return out


def to_pcm(mp3):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def trim(a, thr=0.008, pad=0.02):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a, 0.0
    s = max(0, idx[0] - int(pad * SR)); e = min(len(a), idx[-1] + int(pad * SR))
    return a[s:e], s / SR


def write_mp3(a, path):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    '-c:a', 'libmp3lame', '-b:a', '96k', path], input=a.astype(np.float32).tobytes(), check=True)


async def edge_one(text, proxy):
    import edge_tts
    c = edge_tts.Communicate(text, VOICE, rate=RATE, proxy=proxy, boundary='WordBoundary')
    buf, words = bytearray(), []
    async for ch in c.stream():
        if ch['type'] == 'audio':
            buf += ch['data']
        elif ch['type'] == 'WordBoundary':
            words.append({'w': ch['text'], 't': ch['offset'] / 1e7, 'd': ch['duration'] / 1e7})
    tmp = '/tmp/_edge_phrase.mp3'
    open(tmp, 'wb').write(buf)
    return to_pcm(tmp), words


def join(chunks):
    """chunks: [(pcm, gap_after, words_or_None, lead_trimmed, text)] -> audio, phrase/word log"""
    out, log, words, t = [], [], [], 0.0
    for pcm, gap, ws, lead, txt in chunks:
        log.append({'phrase': txt, 't': round(t, 3), 'd': round(len(pcm) / SR, 3)})
        for w in ws or []:
            words.append({'w': w['w'], 't': round(t + w['t'] - lead, 3), 'd': round(w['d'], 3)})
        out += [pcm, np.zeros(int(gap * SR), np.float32)]
        t += len(pcm) / SR + gap
    return np.concatenate(out), log, words


class KokoroPh:
    def __init__(self, lex):
        from kokoro_onnx import Kokoro
        self.k = Kokoro(os.path.join(KOKORO_DIR, 'kokoro-v1.0.onnx'), os.path.join(KOKORO_DIR, 'voices-v1.0.bin'))
        self.lex = lex
        # Kokoro's non-English voices were trained on misaki's EspeakG2P output: espeak-ng with tie marks, then
        # affricates and diphthongs merged into one symbol. kokoro-onnx's own tokenizer skips the merge, so its
        # "dʒ" or "eɪ" are two symbols the model rarely saw. Phonemize the way training did.
        import espeakng_loader, phonemizer
        from phonemizer.backend.espeak.wrapper import EspeakWrapper
        EspeakWrapper.set_library(espeakng_loader.get_library_path())
        EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
        self.be = phonemizer.backend.EspeakBackend(language='pt-br', preserve_punctuation=True, with_stress=True,
                                                   tie='^', language_switch='remove-flags')

    E2M = sorted({'a^ɪ': 'I', 'a^ʊ': 'W', 'd^z': 'ʣ', 'd^ʒ': 'ʤ', 'e^ɪ': 'A', 'o^ʊ': 'O', 'ə^ʊ': 'Q', 's^s': 'S',
                  't^s': 'ʦ', 't^ʃ': 'ʧ', 'ɔ^ɪ': 'Y'}.items())

    def g2p(self, text):
        ps = self.be.phonemize([text])[0].strip()
        for a, b in self.E2M:
            ps = ps.replace(a, b)
        ps = ps.replace('^', '').replace('-', '')
        return ''.join(c for c in ps if c in self.k.tokenizer.vocab)

    def phonemes(self, text):
        ipa = {w.lower(): v for w, v in self.lex['ipa'].items()}
        out, plain = [], []
        def flush():
            if plain:
                out.append(self.g2p(' '.join(plain)))
                plain.clear()
        for tok in re.findall(r"[\wÀ-ÿ']+|[^\w\s]", text):
            if tok.lower() in ipa:
                flush(); out.append(ipa[tok.lower()])
            elif re.match(r'[^\w\s]', tok) and not re.match(r"'", tok):
                flush(); out.append(tok)
            else:
                plain.append(tok)
        flush()
        ph = ' '.join(out)
        ph = re.sub(r' ([,.:;?!])', r'\1', ph)
        for a, b in self.lex['fix']:
            ph = re.sub(a, b, ph)
        return ph

    def say(self, text, voice, speed):
        ph = self.phonemes(text)
        a, _ = self.k.create(ph, voice=voice, speed=speed, lang='pt-br', is_phonemes=True)
        return a.astype(np.float32), ph


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--scenes', required=True)
    ap.add_argument('--kokoro-voices', default='pm_alex,pm_santa')
    ap.add_argument('--speed', type=float, default=1.05)
    a = ap.parse_args()
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    lex = load_lex(a.project)
    texts = narration(os.path.join(a.project, 'script.md'))
    out = os.path.join(a.project, 'audio', 'ab'); os.makedirs(out, exist_ok=True)
    kk = KokoroPh(lex)
    for n in [int(x) for x in a.scenes.split(',')]:
        text = apply_say(texts[n], lex)
        phs = phrases(text, lex)
        res = {}
        # A0: edge-tts, whole scene in one request (numbers spelled out, so only the pauses differ from A1)
        pcm, ws = asyncio.run(edge_one(text, proxy)); pcm, lead = trim(pcm)
        res['edge_whole'] = join([(pcm, 0, ws, lead, text)])
        # A1: edge-tts, one request per phrase, designed pauses
        ch = []
        for ph, gap in phs:
            pcm, ws = asyncio.run(edge_one(ph, proxy)); pcm, lead = trim(pcm)
            ch.append((pcm, gap, ws, lead, ph))
        res['edge_phrased'] = join(ch)
        # K: Kokoro per phrase, corrected phonemes, same pauses
        for v in a.kokoro_voices.split(','):
            ch, phon = [], []
            for ph, gap in phs:
                pcm, p = kk.say(ph, v, a.speed); pcm, lead = trim(pcm)
                ch.append((pcm, gap, None, lead, ph)); phon.append(p)
            audio, log, _ = join(ch)
            for l, p in zip(log, phon):
                l['phonemes'] = p
            res[f'kokoro_{v}'] = (audio, log, [])
        for name, (audio, log, words) in res.items():
            write_mp3(audio, os.path.join(out, f's{n:02d}_{name}.mp3'))
            json.dump({'scene': n, 'variant': name, 'duration': round(len(audio) / SR, 3), 'phrases': log,
                       'words': words}, open(os.path.join(out, f's{n:02d}_{name}.json'), 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1)
            print(f's{n:02d} {name:18s} {len(audio) / SR:5.1f}s')


if __name__ == '__main__':
    main()
