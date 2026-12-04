"""timing.py: word timings per shot, from a narration's Whisper words and the script text.

    python3 tools/timing.py projects/01-metapsi-bia --script script_lucas.md \
        --words audio/lucas_parts/12_words.json --shots motion/shots_lucas12.json --out motion/timing_lucas12.json

The script's own words (with their punctuation and spelling) get the times of the matching Whisper words. Words
Whisper split or misheard ("0" ",80", "incansada") are matched by position, and any word left without a match gets a
time interpolated between its neighbours, so every script word has a time.

shots_<cut>.json lists the shots in order (when it does not exist yet, it is written with one shot per scene): {"id": "s01", "from": "Capaz,"} or {"id": ..., "from": "mediu", "nth": 1}.
A shot starts `lead` seconds before its first word (or at 0) and ends where the next one starts; the last shot holds
`tail` seconds after the voice. Captions are split into chunks of at most `cap_words` words, breaking after
punctuation, and each chunk carries its words with times relative to the shot.
"""
import argparse, difflib, json, re
from pathlib import Path


def norm(w):
    return re.sub(r'[^\wà-ü,]', '', w.lower()).strip(',')


def script_words(path):
    t = Path(path).read_text()
    paras = [x.replace('\n', ' ') for x in re.findall(r'\*\*Narration:\*\* "(.*?)"\n\nOn screen', t, re.S)]
    return ' '.join(paras).split()


def whisper_words(path):
    out = []
    for w, s, e in json.load(open(path)):
        w = w.strip()
        if out and w.startswith(','):          # "0" ",80" -> "0,80"
            out[-1] = [out[-1][0] + w, out[-1][1], e]
        else:
            out.append([w, s, e])
    return out


def align(sw, ww):
    a, b = [norm(x) for x in sw], [norm(x[0]) for x in ww]
    times = [None] * len(sw)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                times[i1 + k] = (ww[j1 + k][1], ww[j1 + k][2])
        elif op == 'replace' and j2 > j1:      # n script words heard as m words: spread them over that span
            s, e = ww[j1][1], ww[j2 - 1][2]
            for k in range(i2 - i1):
                times[i1 + k] = (s + (e - s) * k / (i2 - i1), s + (e - s) * (k + 1) / (i2 - i1))
    for i, x in enumerate(times):              # anything still missing: between its neighbours
        if x is None:
            p = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0)
            n = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), p)
            times[i] = (p, max(p, n))
    return times


GLUE = {'é', 'de', 'da', 'do', 'a', 'o', 'as', 'os', 'na', 'no', 'num', 'com', 'e', 'em', 'que', 'pra', 'pros', 'como',
        'se', 'um', 'uma', 'ou', 'pela', 'pelo', 'sobre', 'tinha', 'mas', 'menos'}


def chunks(words, n):
    """caption lines: break after . ? ! : (or a comma once the line is long enough); at n words, stretch up to two
    words if a phrase ends there; never end a line on a small word that belongs to the next one ("de", "com", "na")
    or on a number"""
    stop = lambda w: re.search(r'[.?!:]$', w)
    out, cur, i = [], [], 0
    while i < len(words):
        cur.append(words[i]); w = words[i]['w']
        end = stop(w) and len(cur) >= 2
        comma = w.endswith(',') and len(cur) >= n - 3
        if not (end or comma) and len(cur) >= n:
            ahead = next((k for k in range(1, 3) if i + k < len(words) and (stop(words[i + k]['w']) or words[i + k]['w'].endswith(','))), None)
            if ahead and len(cur) + ahead <= n + 2:
                cur += words[i + 1:i + 1 + ahead]; i += ahead; end = True
        if end or comma or len(cur) >= n:
            carry = []
            while not end and not comma and len(cur) > 2 and (norm(cur[-1]['w']) in GLUE or cur[-1]['w'][0].isdigit()):
                carry.insert(0, cur.pop())
            out.append(cur); cur = carry
        i += 1
    if cur:
        if out and len(cur) == 1: out[-1] += cur
        else: out.append(cur)
    return out


def scene_shots(script, out):
    """Before the screens stage, one shot per script scene: id sNN-<title slug>, starting at the scene's first words."""
    text = Path(script).read_text()
    sw = script_words(script)
    shots, at = [], 0
    for m in re.finditer(r'^## (\d+)\. (.*?)\n\*\*Narration:\*\* "(.*?)"\n', text, re.S | re.M):
        first = m.group(3).split()[:3]
        i = next(i for i in range(at, len(sw)) if sw[i:i + 3] == first)
        nth = sum(1 for k in range(i) if sw[k:k + 3] == first)
        slug = re.sub(r'[^a-z0-9]+', '-', m.group(2).lower()).strip('-')[:24].strip('-')
        shots.append({'id': f's{int(m.group(1)):02d}-{slug}', 'from': ' '.join(first)} | ({'nth': nth} if nth else {}))
        at = i + 1
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(shots, open(out, 'w'), ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('--script', required=True); ap.add_argument('--words', required=True)
    ap.add_argument('--shots', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--lead', type=float, default=0.15); ap.add_argument('--tail', type=float, default=3.0)
    ap.add_argument('--cap-words', type=int, default=6)
    ap.add_argument('--grid', type=float, default=15, help='cuts land on 1/grid s (15: drawings on twos at 30 fps)')
    a = ap.parse_args()
    P = Path(a.project)
    sw, ww = script_words(P / a.script), whisper_words(P / a.words)
    times = align(sw, ww)
    if not (P / a.shots).exists():
        scene_shots(P / a.script, P / a.shots)
        print(f'{a.shots}: one shot per scene (the screens stage splits them)')
    shots = json.load(open(P / a.shots))
    starts = []
    for sh in shots:
        ph = sh['from'].split()      # a word or a phrase, exact (case and punctuation included)
        hits = [i for i in range(len(sw)) if sw[i:i + len(ph)] == ph]
        starts.append(hits[sh.get('nth', 0)])
    voice_end = ww[-1][2]
    out = []
    for k, sh in enumerate(shots):
        i0 = starts[k]; i1 = starts[k + 1] if k + 1 < len(shots) else len(sw)
        grid = lambda t: round(round(t * a.grid) / a.grid, 4)   # cuts on the drawing grid, so clips add up exactly
        t0 = 0.0 if k == 0 else grid(times[i0][0] - a.lead)
        t1 = grid(times[i1][0] - a.lead) if k + 1 < len(shots) else grid(voice_end + a.tail)
        words = [{'w': sw[i], 't': round(times[i][0] - t0, 2), 'e': round(times[i][1] - t0, 2)} for i in range(i0, i1)]
        caps = [{'words': [{'w': x['w'], 't': x['t']} for x in c], 'end': c[-1]['e']} for c in chunks(words, sh.get('cap', a.cap_words))]
        for j in range(len(caps) - 1):         # a chunk stays until the next one starts
            caps[j]['out'] = round(caps[j + 1]['words'][0]['t'] - 0.47, 2)   # gone (0.35 s fade) before the next line comes in
        out.append({'id': sh['id'], 'start': t0, 'end': t1, 'duration': round(t1 - t0, 4), 'words': words, 'captions': caps})
    json.dump({'voice': a.words, 'voice_end': voice_end, 'shots': out}, open(P / a.out, 'w'), ensure_ascii=False, indent=1)
    for s in out:
        print(f"{s['id']}  {s['start']:6.2f} – {s['end']:6.2f}  ({s['duration']:5.2f} s)  {' '.join(w['w'] for w in s['words'][:6])}…")


if __name__ == '__main__':
    main()
