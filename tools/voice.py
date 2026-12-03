"""Narration with edge-tts, plus word timings, per scene of a project's script.md.

The narration text is read from script.md itself (the "**Narration:** "..."" line of each "## N." scene), so the voice
can never drift from the approved script. For each scene it writes, in <project>/audio/:
  sNN.mp3          the voice (media: kept out of git)
  sNN.words.json   [{"w": "Ela", "t": 0.10, "d": 0.21}, ...]  word start and duration in seconds (committed)
and, with --preview, preview.mp3: the scenes back to back with 0.6 s between them.

python3 tools/voice.py projects/01-metapsi-bia --scenes 1,2,5,7,9 [--preview]

Voice and rate come from MOTION.md: pt-BR-AntonioNeural at +8%. edge-tts (aiohttp) ignores HTTPS_PROXY, so the
proxy is passed explicitly (see docs/journal.md, session 1).
"""
import argparse, asyncio, json, os, re, subprocess, sys
import edge_tts

VOICE, RATE = 'pt-BR-AntonioNeural', '+8%'


def narration(script_path):
    s = open(script_path, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^## (\d+)\. .*?\n\*\*Narration:\*\* "(.*?)"\n', s, re.S | re.M):
        out[int(m.group(1))] = ' '.join(m.group(2).split())
    return out


async def synth(text, mp3, proxy):
    c = edge_tts.Communicate(text, VOICE, rate=RATE, proxy=proxy, boundary='WordBoundary')
    words = []
    with open(mp3, 'wb') as f:
        async for chunk in c.stream():
            if chunk['type'] == 'audio':
                f.write(chunk['data'])
            elif chunk['type'] == 'WordBoundary':   # offsets in 100 ns ticks
                words.append({'w': chunk['text'], 't': round(chunk['offset'] / 1e7, 3), 'd': round(chunk['duration'] / 1e7, 3)})
    return words


def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--scenes', required=True)
    ap.add_argument('--preview', action='store_true')
    a = ap.parse_args()
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    texts = narration(os.path.join(a.project, 'script.md'))
    out = os.path.join(a.project, 'audio')
    os.makedirs(out, exist_ok=True)
    made = []
    for n in [int(x) for x in a.scenes.split(',')]:
        if n not in texts:
            sys.exit(f'scene {n}: no narration line in script.md')
        mp3 = os.path.join(out, f's{n:02d}.mp3')
        words = asyncio.run(synth(texts[n], mp3, proxy))
        json.dump({'scene': n, 'voice': VOICE, 'rate': RATE, 'text': texts[n], 'duration': round(duration(mp3), 3),
                   'words': words}, open(os.path.join(out, f's{n:02d}.words.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print(f's{n:02d}: {len(words)} words, {duration(mp3):.1f}s')
        made.append(mp3)
    if a.preview:
        lst = os.path.join(out, 'preview.txt')
        sil = os.path.join(out, 'gap.mp3')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', '0.6',
                        '-c:a', 'libmp3lame', '-b:a', '48k', sil], check=True)
        with open(lst, 'w') as f:
            for m in made:
                f.write(f"file '{os.path.abspath(m)}'\nfile '{os.path.abspath(sil)}'\n")
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c:a', 'libmp3lame',
                        '-b:a', '96k', os.path.join(out, 'preview.mp3')], check=True)
        os.remove(lst); os.remove(sil)
        print('preview ->', os.path.join(out, 'preview.mp3'), f"{duration(os.path.join(out, 'preview.mp3')):.1f}s")


if __name__ == '__main__':
    main()
