"""Scaffold a video project from pipeline/templates and pipeline/stages.json.

    python3 tools/new_project.py 02 how-we-made-it --title "Como fizemos" --source "this repository: docs/journal.md, docs/decisions/, git log"

Creates projects/NN-slug/ with brief.md, facts.md, the nine stage tickets in pipeline/ (stage 1 ready, the rest
blocked), and empty art/, audio/, motion/, out/, voice/ folders. Refuses to touch a folder that already exists.
"""
import argparse, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TPL = ROOT / 'pipeline' / 'templates'


def fill(text, **kv):
    for k, v in kv.items():
        text = text.replace('{' + k + '}', str(v))
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('nn'); ap.add_argument('slug')
    ap.add_argument('--title', required=True); ap.add_argument('--source', required=True)
    a = ap.parse_args()
    nn = f'{int(a.nn):02d}'
    proj = Path('projects') / f'{nn}-{a.slug}'
    d = ROOT / proj
    if d.exists():
        raise SystemExit(f'{proj} already exists')
    for sub in ('art', 'audio', 'motion', 'out', 'voice', 'pipeline'):
        (d / sub).mkdir(parents=True)
    for sub in ('art', 'audio', 'motion', 'out'):
        (d / sub / '.gitkeep').touch()
    (d / 'brief.md').write_text(fill((TPL / 'brief.md').read_text(), nn=nn, title=a.title, source=a.source))
    (d / 'facts.md').write_text(fill((TPL / 'facts.md').read_text(), nn=nn, source=a.source))
    (d / 'voice' / 'pronunciation.json').write_text(json.dumps({
        '_doc': "'say' spells numbers and names for the voice; 'min_gap' is the shortest silence after each mark (tools/voice_azure.py).",
        'say': {}, 'min_gap': {'comma': 0.28, 'colon': 0.5, 'sentence': 0.7, 'question': 0.8, 'turn': 1.0}}, indent=2, ensure_ascii=False) + '\n')
    tpl = (TPL / 'ticket.md').read_text()
    for s in json.load(open(ROOT / 'pipeline' / 'stages.json'))['stages']:
        t = fill(tpl, n=s['n'], nn=f"{s['n']:02d}", id=s['id'], title=s['title'], deliver=s['deliver'],
                 status='ready' if not s['blocked_by'] else 'blocked',
                 blocked_by=json.dumps(s['blocked_by']), gate=s['gate'] or 'none',
                 creator=s['creator'] or 'none (scripts)', reviewers=', '.join(s['reviewers']) or 'none (check only)',
                 criteria='\n'.join(f'- [ ] {c}' for c in s['criteria']), project=proj.as_posix())
        (d / 'pipeline' / f"{s['n']:02d}-{s['id']}.md").write_text(t)
    print(f'{proj}: brief, facts, 9 tickets (stage 1 ready)')


if __name__ == '__main__':
    main()
