"""Mechanical checks of a pipeline stage: one entry point, one PASS/FAIL line per criterion.

    python3 tools/stage_check.py <stage id> <project>      e.g.  python3 tools/stage_check.py facts projects/02-how-we-made-it

Exit code 0 when every criterion passes, 1 when any fails, 2 when the stage has no checks built yet. Judgement
criteria (does the hook work, what does a face read as) belong to reviewer agents, not here (spec D12).
Each stage's checks are a function in CHECKS returning [(criterion, ok, detail)].
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = {}   # stage id -> function(project Path) -> [(criterion, ok, detail)]; filled by later tickets


def check(stage):
    def reg(fn):
        CHECKS[stage] = fn
        return fn
    return reg


# ---------- shared readers

def norm(s):
    """Text compared for quotes: no markdown marks, straight quotes, one space, lower case."""
    s = re.sub(r'[*`_]', '', s).replace('’', "'").replace('“', '"').replace('”', '"')
    return ' '.join(s.split()).lower()


def facts(project):
    """{ID: {'fact', 'screen', 'quote', 'where'}} from every 5-column table of facts.md whose first cell is an ID."""
    out = {}
    for line in (project / 'facts.md').read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) >= 5 and re.fullmatch(r'[A-Z]+\d+', cells[0]):
            out[cells[0]] = {'fact': cells[1], 'screen': cells[2], 'quote': cells[3], 'where': cells[4]}
    return out


def location_text(where):
    """The text a fact's 'Where' points at, or None when it cannot be read by machine (a paper page)."""
    w = where.strip().strip('`')
    if w.startswith('journal:'):
        head = w.split(':', 1)[1].strip()
        j = (ROOT / 'docs' / 'journal.md').read_text()
        m = re.search(r'^(#{2,3}) ' + re.escape(head) + r'\s*$', j, re.M)
        if not m:
            return ''
        nxt = re.search(r'^#{2,%d} ' % len(m.group(1)), j[m.end():], re.M)
        return j[m.start(): m.end() + (nxt.start() if nxt else len(j))]
    if w.startswith('commit '):
        r = subprocess.run(['git', 'show', '--format=%B', w.split()[1]], cwd=ROOT, capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else ''
    if w.startswith('file '):
        p = ROOT / w.split(' ', 1)[1].strip('`')
        return p.read_text(errors='ignore') if p.is_file() else ''
    return None


def quote_parts(q):
    q = q.strip().strip('"').strip()
    return [p for p in (x.strip(' "') for x in re.split(r'…|\.\.\.', q)) if len(p) >= 3]


ID_RE = re.compile(r'\b([A-Z]{1,2})(\d+)(?:\s*[–-]\s*\1?(\d+))?\b')
NUM_RE = re.compile(r'[−-]?\d+(?:[.,]\d+)*%?')


def scenes(project):
    """[(n, title, narration, rest of the scene)] from script.md."""
    text = (project / 'script.md').read_text()
    out = []
    for m in re.finditer(r'^## (\d+)\. (.*?)\n(.*?)(?=^## \d+\. |\Z)', text, re.S | re.M):
        body = m.group(3)
        nar = re.search(r'\*\*Narration:\*\* "(.*?)"\n', body, re.S)
        out.append((int(m.group(1)), m.group(2).strip(), ' '.join(nar.group(1).split()) if nar else None,
                    body[nar.end():] if nar else body))
    return out


def cited_ids(text):
    ids = set()
    for par in re.findall(r'\(([^()]*)\)', text):
        for a, b, c in ID_RE.findall(par):
            ids.update(f'{a}{k}' for k in range(int(b), int(c) + 1)) if c else ids.add(f'{a}{b}')
    return ids


def numbers(text):
    text = re.sub(r'\([^()]*\)', ' ', text)            # fact IDs and notes in parentheses are not on screen
    return [n.replace('-', '−') if n.startswith('-') else n for n in NUM_RE.findall(text)]


def ceiling(project):
    row = next((l for l in (project / 'brief.md').read_text().splitlines() if l.startswith('| Length')), '')
    m = re.search(r'ceiling\D*?(\d+):(\d{2})', row) or re.search(r'ceiling\D*?(\d+)\s*s\b', row)
    if not m:
        return None
    return int(m.group(1)) * 60 + int(m.group(2)) if m.lastindex == 2 else int(m.group(1))


# ---------- stage 1: facts

@check('facts')
def check_facts(project):
    F = facts(project)
    res = [('facts.md has facts', bool(F), f'{len(F)} facts')]
    missing = [i for i, f in F.items() if not (f['fact'] and f['screen'] and f['quote'] and f['where'])]
    res.append(('every fact has a claim, on-screen wording, a quote and a location', not missing, ', '.join(missing)))
    bad, unchecked = [], 0
    for i, f in F.items():
        src = location_text(f['where'])
        if src is None:
            unchecked += 1
            continue
        lost = [p for p in quote_parts(f['quote']) if norm(p) not in norm(src)]
        if not src or lost or not quote_parts(f['quote']):
            bad.append(f"{i} ({f['where']}: {'location not found' if not src else 'quote not found: ' + (lost or ['empty'])[0][:40]})")
    res.append(('every quote is found word for word at its location', not bad,
                '; '.join(bad) or (f'{unchecked} page locations not machine-checkable' if unchecked else '')))
    m = re.search(r'^## Cautions.*?\n(.*?)(?=^## |\Z)', (project / 'facts.md').read_text(), re.S | re.M)
    res.append(("the source's cautions are listed", bool(m and re.search(r'^\s*(- |\| [A-Z])', m.group(1), re.M)), ''))
    return res


# ---------- stage 2: script

@check('script')
def check_script(project):
    if not (project / 'script.md').exists():
        return [('script.md exists', False, '')]
    F, S = facts(project), scenes(project)
    res = [('script.md has scenes', bool(S), f'{len(S)} scenes')]
    res.append(('every scene has a quoted narration and on-screen text',
                all(nar and 'On screen' in rest for _, _, nar, rest in S),
                ', '.join(str(n) for n, _, nar, rest in S if not (nar and 'On screen' in rest))))
    bad = []
    for n, title, nar, rest in S:
        ids = cited_ids(rest) | cited_ids(nar or '')
        unknown = [i for i in ids if i not in F]
        bad += [f'scene {n}: unknown fact {i}' for i in unknown]
        screens = ' '.join(F[i]['screen'] for i in ids if i in F).replace('-', '−')
        for num in numbers((nar or '') + ' ' + rest):
            if num.lstrip('−').rstrip('%') and num not in screens:
                bad.append(f'scene {n}: "{num}" has no fact in the scene')
    res.append(('every number has a fact ID in its scene and is written as in facts.md', not bad, '; '.join(bad[:6])))
    words = sum(len(nar.split()) for _, _, nar, _ in S if nar)
    pauses = sum(len(re.findall(r'[.?!]', nar)) * 0.7 + len(re.findall(r'[,:]', nar)) * 0.3 for _, _, nar, _ in S if nar)
    est, cap = words / 2.3 + pauses, ceiling(project)
    res.append(("estimated length within the brief's ceiling", cap is not None and est <= cap,
                f'{words} words, about {est:.0f} s' + (f', ceiling {cap} s' if cap else ', no ceiling in the brief')))
    return res


# ---------- stage 3: character

def rig_layers(rig):
    """Every layer file a rig.json names: the bases, each face, the pen."""
    out = [rig[k] for k in rig if k.startswith('base_')]
    out += list(rig.get('face', {}).get('src', {}).values())
    if 'pen' in rig:
        out.append(rig['pen']['src'])
    return out


@check('character')
def check_character(project):
    import json
    from PIL import Image
    cp = project / 'art' / 'character' / 'character.json'
    if not cp.exists():
        return [('art/character/character.json exists', False, '')]
    spec = json.load(open(cp))
    res = [('the reuse decision is recorded', spec.get('decision') in ('reuse', 'new') and bool(spec.get('decision_note')),
            spec.get('decision', ''))]
    rp = ROOT / spec.get('rig', '')
    if not rp.is_file():
        return res + [('the rig exports every layer and marks the face guard', False, f"no rig.json at {spec.get('rig')}")]
    rig = json.load(open(rp))
    W, H = rig['size']
    bad = []
    for f in rig_layers(rig):
        if not (rp.parent / f).is_file():
            bad.append(f'{f} missing')
        elif f.startswith('base_') and Image.open(rp.parent / f).size != (W, H):
            bad.append(f'{f} is not {W}x{H}')
    res.append(('the rig exports every layer', not bad and bool(rig_layers(rig)), '; '.join(bad)))
    box = rig.get('face', {}).get('box')
    guard = bool(box) and len(box) == 4 and box[2] > 0 and box[3] > 0 and box[0] + box[2] <= W and box[1] + box[3] <= H
    res.append(('the rig marks the face guard zone (face.box inside the frame)', guard, str(box)))
    poses = {(m, f) for m in [k[5:] for k in rig if k.startswith('base_')] for f in rig.get('face', {}).get('src', {})}
    miss = []
    for n in spec.get('needs', []):
        if 'pose' in n and (n['pose'].get('mood'), n['pose'].get('face')) not in poses:
            miss.append(f"scene {n['scene']}: pose {n['pose']} not in the rig")
        miss += [f"scene {n['scene']}: {f} missing" for f in n.get('files', []) if not (ROOT / f).is_file()]
        if 'pose' not in n and not n.get('files'):
            miss.append(f"scene {n['scene']}: no pose and no files")
    name = spec.get('name', '')
    need_scenes = {n['scene'] for n in spec.get('needs', [])}
    if (project / 'script.md').exists() and name:
        for n, title, nar, rest in scenes(project):
            if re.search(r'\b' + re.escape(name) + r'\b', (nar or '') + rest) and n not in need_scenes:
                miss.append(f'scene {n} shows {name} but has no need listed')
    res.append(('every scene that shows the character has its pose or art', not miss, '; '.join(miss)))
    sheet = project / 'art' / 'character' / 'sheet.jpg'
    fresh = sheet.is_file() and sheet.stat().st_mtime >= cp.stat().st_mtime
    res.append(('render sheet at phone size, newer than character.json (tools/character_sheet.py)', fresh, ''))
    return res


# ---------- stages 6 and 7: screens and colour

HEX = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\(')
MOMENTS = ('f0.3', 'f0.65', 'end')     # each shot is audited after its first entrances, mid-way and at its last frame


def theme(project):
    row = next((l for l in (project / 'brief.md').read_text().splitlines() if l.startswith('| Theme')), '')
    m = re.search(r'`([\w-]+)`', row)
    return m.group(1) if m else None


def snaps(project, cut):
    """Snap every screen of motion/scenes_<cut>.js at each of MOMENTS with the brief's theme, with audit data.
    Returns {moment: dir}; dirs are under out/audit (media, kept out of git)."""
    th = theme(project)
    out = {}
    for mo in MOMENTS:
        d = project / 'out' / 'audit' / cut / mo
        subprocess.run(['rm', '-rf', str(d)])
        r = subprocess.run(['node', str(ROOT / 'tools' / 'snap.mjs'), '--data', '/' + str((project / 'motion' / f'scenes_{cut}.js').relative_to(ROOT)),
                            '--out', str(d.relative_to(ROOT)), '--themes', th, '--t', mo, '--audit'],
                           cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f'snap failed at {mo}: {r.stderr.strip()[-400:]}')
        out[mo] = d
    return out


def audit(d, strict=False):
    """[(screen, check, issue)] from tools/audit_screens.py over one snap dir."""
    r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'audit_screens.py'), str(d)] + (['--strict-figure'] if strict else []),
                       capture_output=True, text=True)
    return [tuple(c.strip() for c in l.strip('|').split('|')[1:4]) for l in r.stdout.splitlines()
            if l.startswith('| ') and not l.startswith('| theme')]


def cuts(project):
    """Cuts that render: a scenes_<cut>.js with its timing_<cut>.json (a scenes file without one is a base others link to)."""
    M = project / 'motion'
    return sorted(c for c in (f.stem[len('scenes_'):] for f in M.glob('scenes_*.js')) if (M / f'timing_{c}.json').exists())


def unsourced_numbers(texts, on_screen):
    """Numbers in rendered text runs that are not written so in facts.md's On screen column. A citation line (type
    'source': volume, page, article id) is not a claim. Unlike the script, parentheses on screen are text."""
    out = set()
    for tx in texts:
        if tx.get('type') == 'source':
            continue
        full = tx.get('full', tx.get('text', ''))
        for n in NUM_RE.findall(full):
            n = n.replace('-', '−') if n.startswith('-') else n
            if n not in on_screen:
                out.add(f'"{n}" in "{full[:50]}"')
    return out


def colour_values(src):
    """Colour values written in a scenes file outside comments (they belong in the theme file)."""
    src = re.sub(r'/\*.*?\*/', '', src, flags=re.S)        # block comments may span lines
    return HEX.findall(re.sub(r'(?<!:)//.*', '', src))      # line comments end at the line (not 'http://')


@check('screens')
def check_screens(project):
    import json
    cs = cuts(project)
    if not cs:
        return [('motion/scenes_<cut>.js exists', False, '')]
    if not theme(project):
        return [("the brief names a theme (`id` in its Theme row)", False, '')]
    F = facts(project)
    on_screen = ' '.join(f['screen'] for f in F.values()).replace('-', '−')
    res = []
    for cut in cs:
        T = json.load(open(project / 'motion' / f'timing_{cut}.json'))
        try:
            dirs = snaps(project, cut)
        except RuntimeError as e:
            res.append((f'{cut}: every screen renders', False, str(e)))
            continue
        ids = sorted(p.stem[:-len('.audit')] for p in (dirs['end'] / theme(project)).glob('*.audit.json'))
        want = sorted(s['id'] for s in T['shots'])
        res.append((f'{cut}: one screen per shot of timing_{cut}.json', ids == want, f'screens {ids}, shots {want}' if ids != want else f'{len(ids)} screens'))
        issues = [f'{mo} {s}: {c}: {i}' for mo, d in dirs.items() for s, c, i in audit(d) if not c.endswith('(warning)')]
        res.append((f'{cut}: audit 0 issues at 3 moments per shot', not issues, '; '.join(issues[:6]) + (f' (+{len(issues) - 6})' if len(issues) > 6 else '')))
        bad = set()
        for d in dirs.values():
            for a in (d / theme(project)).glob('*.audit.json'):
                bad |= {f'{a.stem[:-6]}: {x}' for x in unsourced_numbers(json.load(open(a))['texts'], on_screen)}
        res.append((f'{cut}: every on-screen number matches facts.md', not bad, '; '.join(sorted(bad))))
    return res



@check('colour')
def check_colour(project):
    import json
    th = theme(project)
    res = [('the theme named in the brief exists in kit/themes', bool(th) and (ROOT / 'kit' / 'themes' / f'{th}.json').is_file(), th or 'no theme')]
    if not res[0][1]:
        return res
    reasons_file = project / 'motion' / 'figure_reasons.json'
    reasons = json.load(open(reasons_file)) if reasons_file.exists() else {}
    for cut in cuts(project):
        src = (project / 'motion' / f'scenes_{cut}.js').read_text()
        hexes = colour_values(src)
        res.append((f'{cut}: the palette lives in the theme file (no colour values in the scenes)', not hexes, ', '.join(hexes[:5])))
        dirs = snaps(project, cut)
        found = [(mo, s, c, i) for mo, d in dirs.items() for s, c, i in audit(d, strict=True)]
        contrast = [f'{mo} {s}: {i}' for mo, s, c, i in found if c == 'contrast']
        res.append((f'{cut}: text contrast 4.5:1 (3:1 large)', not contrast, '; '.join(contrast[:6])))
        fig = sorted({f'{s}: {i}' for mo, s, c, i in found if c == 'figure' and s not in reasons})
        res.append((f'{cut}: figure/ground passes or each flag has a reason (motion/figure_reasons.json)', not fig, '; '.join(fig[:6])))
    return res


# ---------- stage 8: sound

FX_UNDER_DB = 6.0      # effects stay this far under the voice's speech level while it speaks (MOTION §6: "under the voice")


def loudness(wav):
    """(integrated LUFS, true peak dBTP) of a file, measured by ffmpeg's loudnorm."""
    import json
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(wav), '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    return float(m['input_i']), float(m['input_tp'])


def fx_margin(stems, words, win=0.05):
    """dB between the voice's speech level (median of its windows inside words) and the loudest effects window inside
    words. None when no effect plays during a word."""
    import json, wave
    import numpy as np

    def rd(f):
        w = wave.open(str(f))
        return np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768, w.getframerate()
    (v, sr), (s, _) = rd(stems / 'voice.wav'), rd(stems / 'sfx.wav')
    W = int(win * sr); n = min(len(v), len(s)) // W
    db = lambda x: 20 * np.log10(np.sqrt((x[:n * W].reshape(n, W) ** 2).mean(1)) + 1e-9)
    dv, ds = db(v), db(s)
    act = np.zeros(n, bool)
    for _, a, b in json.load(open(words)):
        act[int(a / win):int(b / win) + 1] = True
    act = act[:n]
    fx = act & (ds > -60)
    if not fx.any():
        return None
    return float(np.median(dv[act]) - ds[fx].max())


@check('sound')
def check_sound(project):
    mixes = sorted((project / 'audio').glob('mix_*.wav'))
    if not mixes:
        return [('audio/mix_<cut>.wav exists (tools/sound.py)', False, '')]
    res = [('the voice was built from the current script (D10)', not stale_voice(project), '')]
    for mix in mixes:
        cut = mix.stem[4:]
        i, tp = loudness(mix)
        res.append((f'{cut}: -14 LUFS, true peak -1.5 dB', abs(i + 14) <= 1 and tp <= -1.3, f'{i} LUFS, {tp} dBTP'))
        stems = project / 'audio' / f'stems_{cut}'
        if not (stems / 'sfx.wav').exists():
            res.append((f'{cut}: effects stay under the voice', False, f'no stems: run tools/sound.py with --stems {stems.relative_to(project)}'))
            continue
        m = fx_margin(stems, project / 'voice' / 'words.json')
        res.append((f'{cut}: effects stay under the voice ({FX_UNDER_DB:.0f} dB below its speech level while it speaks)',
                    m is None or m >= FX_UNDER_DB, 'no effect during a word' if m is None else f'{m:.1f} dB'))
        scenes, sfx = project / 'motion' / f'scenes_{cut}.js', project / 'audio' / f'sfx_{cut}.json'
        fresh = sfx.exists() and sfx.stat().st_mtime >= scenes.stat().st_mtime and mix.stat().st_mtime >= sfx.stat().st_mtime
        res.append((f'{cut}: effects read from the current screens, mix newer than them', fresh, ''))
    return res


# ---------- stage 9: render

REEL = {'codec_name': 'h264', 'profile': 'High', 'pix_fmt': 'yuv420p', 'color_range': 'tv', 'color_space': 'bt709',
        'width': 1080, 'height': 1920, 'r_frame_rate': '30/1'}


def probe(mp4):
    import json
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(mp4)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def faststart(mp4):
    """True when the moov atom comes before mdat (the file plays while it downloads)."""
    import struct
    with open(mp4, 'rb') as f:
        while True:
            head = f.read(8)
            if len(head) < 8:
                return False
            size, kind = struct.unpack('>I4s', head)
            if kind == b'moov':
                return True
            if kind == b'mdat':
                return False
            if size == 1:
                size = struct.unpack('>Q', f.read(8))[0] - 8
            f.seek(size - 8, 1)


def reel_spec(info):
    """[mismatch] between an ffprobe result and the reel spec in MOTION.md."""
    v = next((s for s in info['streams'] if s['codec_type'] == 'video'), {})
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), {})
    bad = [f'{k} {v.get(k)} (want {want})' for k, want in REEL.items() if v.get(k) != want]
    if a.get('codec_name') != 'aac':
        bad.append(f"audio {a.get('codec_name')} (want aac)")
    return bad


@check('render')
def check_render(project):
    import json
    res = []
    for cut in cuts(project):
        mp4s = sorted((project / 'out').glob(f'*/video*_{cut}_preview.mp4'), key=lambda f: f.stat().st_mtime)
        if not mp4s:
            res.append((f'{cut}: out/<dir>/videoNN_{cut}_preview.mp4 exists (tools/render_cut.sh)', False, ''))
            continue
        mp4 = mp4s[-1]                      # the newest render of this cut (OUTDIR may name the folder after a theme)
        info = probe(mp4)
        bad = reel_spec(info) + ([] if faststart(mp4) else ['moov after mdat (no faststart)'])
        res.append((f'{cut}: ffprobe matches the reel spec (H.264 High, yuv420p, tv range, bt709, AAC, faststart)', not bad, '; '.join(bad)))
        T = json.load(open(project / 'motion' / f'timing_{cut}.json'))
        want = T['shots'][-1]['end']
        got = float(info['format']['duration'])
        res.append((f'{cut}: length = voice length (the timing: voice plus its tail)', abs(got - want) <= 0.1, f'{got:.2f} s, timing {want:.2f} s'))
        strip = mp4.parent / 'strip.jpg'
        res.append((f'{cut}: frame strip written (tools/frame_strip.py), newer than the video', strip.exists() and strip.stat().st_mtime >= mp4.stat().st_mtime, ''))
    return res or [('a cut to render', False, '')]


# ---------- stage 4: voice

FUNCTION_WORDS = {'a', 'o', 'as', 'os', 'um', 'uma', 'uns', 'umas', 'e', 'é', 'de', 'da', 'do', 'das', 'dos', 'em', 'na',
                  'no', 'nas', 'nos', 'num', 'numa', 'com', 'que', 'se', 'pra', 'para', 'pro', 'por', 'pela', 'pelo',
                  'ou', 'mas', 'ao', 'à', 'aos', 'lá', 'aí', 'já'}
PAUSE_SLACK = 0.02     # silencedetect's resolution, in seconds


def script_sha1(project):
    import hashlib
    return hashlib.sha1((project / 'script.md').read_bytes()).hexdigest()


def stale_voice(project):
    """True when the script changed after the voice was built (spec D10), None when there is no voice yet."""
    m = project / 'voice' / 'manifest.json'
    if not m.exists():
        return None
    import json
    return json.load(open(m))['script_sha1'] != script_sha1(project)


def accepted(ref, hyp, heard_as):
    """A Whisper difference that is not a voice error: only function words, or a hearing listed under heard_as."""
    if all(w in FUNCTION_WORDS for w in (ref + ' ' + hyp).split()):
        return True
    forms = heard_as.get(ref) or heard_as.get(ref.capitalize()) or []
    forms = [forms] if isinstance(forms, str) else forms
    return any(' '.join(re.findall(r'[\wà-ÿ]+', f.lower())) == hyp for f in forms)


@check('voice')
def check_voice(project):
    import json
    mp = project / 'voice' / 'manifest.json'
    if not mp.exists():
        return [('voice/manifest.json exists (tools/voice_build.py)', False, '')]
    m = json.load(open(mp))
    lex = json.load(open(project / 'voice' / 'pronunciation.json', encoding='utf-8'))
    res = [('the voice was built from the current script (D10)', not stale_voice(project),
            'script.md changed since: rebuild the voice' if stale_voice(project) else '')]
    errs = [f"scene {s['n']}: \"{r}\" heard \"{h}\"" for s in m['scenes'] for r, h in s['differences']
            if not accepted(r, h, lex.get('heard_as', {}))]
    res.append(('Whisper: 0 errors in content words', not errs, '; '.join(errs)))
    gap = lex['min_gap']
    short = [f"scene {s['n']} after \"{p['after']}\": {p['gap']} s < {gap[p['kind']]} s" for s in m['scenes'] for p in s['pauses']
             if p['gap'] < gap[p['kind']] - PAUSE_SLACK]
    res.append(('pauses follow min_gap', not short, '; '.join(short)))
    ticket = next((project / 'pipeline').glob('04-*.md'), None)
    logged = bool(ticket and re.search(r'length [\d.]+ s', ticket.read_text()))
    res.append(('length logged in this ticket', logged, f"{m['length_s']} s"))
    return res


# ---------- stage 5: timing

@check('timing')
def check_timing(project):
    import json
    sys.path.insert(0, str(ROOT / 'tools'))
    from timing import script_words
    files = sorted((project / 'motion').glob('timing_*.json'))
    if not files:
        return [('motion/timing_<cut>.json exists (tools/timing.py)', False, '')]
    sw = script_words(project / 'script.md')
    res = [('the voice was built from the current script (D10)', not stale_voice(project),
            'script.md changed since: rebuild the voice, then the timing' if stale_voice(project) else '')]
    for f in files:
        T = json.load(open(f))
        words = [w for s in T['shots'] for w in s['words']]
        timed = len(words) == len(sw) and [w['w'] for w in words] == sw and all(
            isinstance(w.get('t'), (int, float)) and w['e'] >= w['t'] for w in words)
        res.append((f'{f.name}: every script word has a time', timed, f'{len(words)} timed, script has {len(sw)}'))
        bad = []
        for s in T['shots']:
            for c in s['captions']:
                last = c['words'][-1]['w']
                core = re.sub(r'[^\wà-ÿ]', '', last.lower())
                if core == 'de' or (re.match(r'[\d]', last) and not re.search(r'[.?!:,]$', last)):
                    bad.append(f"{s['id']}: ...{' '.join(w['w'] for w in c['words'][-3:])}")
        res.append((f"{f.name}: no caption line ends on 'de' or a number", not bad, '; '.join(bad)))
    return res


def run(stage, project):
    if stage not in CHECKS:
        print(f'{stage}: no checks built yet')
        return 2
    results = CHECKS[stage](Path(project) if Path(project).is_absolute() else ROOT / project)
    for crit, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {crit}" + (f'  ({detail})' if detail else ''))
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.exit(run(sys.argv[1], sys.argv[2]))
