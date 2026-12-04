"""Mechanical checks of a pipeline stage: one entry point, one PASS/FAIL line per criterion.

    python3 tools/stage_check.py <stage id> <project>      e.g.  python3 tools/stage_check.py facts projects/02-como-fizemos

Exit code 0 when every criterion passes, 1 when any fails, 2 when the stage has no checks built yet. Judgement
criteria (does the hook work, what does a face read as) belong to reviewer agents, not here (spec D12).
Each stage's checks are a function in CHECKS returning [(criterion, ok, detail)].
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = {}   # stage id -> function(project Path) -> [(criterion, ok, detail)]; filled by later tickets


def check(stage):
    def reg(fn):
        CHECKS[stage] = fn
        return fn
    return reg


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
