"""ADR 0002: file names, ids and docs are English; pt-BR is only for video content.

Scans every tracked path, and the non-content text of the repo's own docs and config, for common Portuguese words. Text inside double quotes or backticks is skipped: that is
where content examples ("Mas…", "caso ilustrativo") live. Run: python3 -m pytest tools/tests -q
"""
import re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PT = re.compile(r'(?<![\w-])(não|nao|são|para|uma|como|fizemos|produzir|seletor|cores|telas?|cenas?|quadro|nossas?|'
                r'ficam|mídia|artefatos|terceiros|roteiro|legenda|fundo|cartão|resultado|copiar|faixa|vídeo)(?![\w-])', re.I)
SCANNED = ('.gitignore', 'README.md', 'docs/decisions/', 'docs/kit.md')
# project content (brief, facts, script) and GLOSSARY.md's pt-BR terms are pt-BR by design and not scanned
CONTENT = re.compile(r'"[^"\n]*"|`[^`\n]*`|“[^”\n]*”')


def tracked():
    return subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()


def test_paths_are_english():
    bad = [p for p in tracked() if PT.search(p.replace('/', ' ').replace('_', ' ').replace('.', ' '))]
    assert not bad, f'Portuguese in tracked paths: {bad}'


def test_repo_text_is_english():
    bad = []
    for p in tracked():
        if p.startswith(SCANNED) and p.endswith(('.md', '.json', '.gitignore')):
            for i, line in enumerate((ROOT / p).read_text().splitlines(), 1):
                m = PT.search(CONTENT.sub(' ', line))
                if m:
                    bad.append(f'{p}:{i}: {m.group(0)}')
    assert not bad, 'Portuguese outside quotes in repo text:\n' + '\n'.join(bad)
