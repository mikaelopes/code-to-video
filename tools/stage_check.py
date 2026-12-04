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
