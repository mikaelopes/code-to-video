"""The ticket state machine of the video pipeline (docs/pipeline/spec.md, "Ticket states").

A project's tickets are projects/NN-slug/pipeline/NN-<stage>.md. Their front matter holds the state:
    stage, id, status, blocked_by, gate, round (reviews so far), fails (failed reviews in a row)
The stage graph (blockers, and `reopen_skips`: stages whose reopening does not invalidate this one) comes from
pipeline/stages.json.

    python3 tools/pipeline_state.py board  <project>
    python3 tools/pipeline_state.py start  <project> <stage>        ready        -> in-progress
    python3 tools/pipeline_state.py submit <project> <stage>        in-progress  -> in-review
    python3 tools/pipeline_state.py review <project> <stage> pass|fail ["note"]
          pass: -> at-gate (gated stage) or done;  fail: -> in-progress, or needs-mikael on the 2nd fail in a row
    python3 tools/pipeline_state.py gate   <project> <stage> approve|reject ["Mikael's note"]
          approve: -> done;  reject: -> in-progress, and every stage downstream goes back to blocked
    python3 tools/pipeline_state.py resume <project> <stage>        needs-mikael -> in-progress (after Mikael decides)

After every change, blocked tickets whose blockers are all done become ready. The frontier is every ready ticket.
"""
import json, re, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATES = ('blocked', 'ready', 'in-progress', 'in-review', 'at-gate', 'needs-mikael', 'done')


class StateError(Exception):
    pass


def stages():
    return {s['n']: s for s in json.load(open(ROOT / 'pipeline' / 'stages.json'))['stages']}


def _parse(text):
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, v = line.split(':', 1)
        v = v.strip()
        try:
            meta[k.strip()] = json.loads(v)
        except ValueError:
            meta[k.strip()] = v
    meta.setdefault('fails', 0)
    return meta, text[m.end():]


def _render(meta, body):
    order = ['stage', 'id', 'status', 'blocked_by', 'gate', 'round', 'fails']
    lines = [f"{k}: {json.dumps(meta[k]) if isinstance(meta[k], list) else meta[k]}" for k in order if k in meta]
    return '---\n' + '\n'.join(lines) + '\n---\n' + body


class Board:
    def __init__(self, project):
        self.dir = Path(project) / 'pipeline'
        if not self.dir.is_absolute():
            self.dir = ROOT / self.dir
        self.graph = stages()
        self.t = {}
        for f in sorted(self.dir.glob('[0-9][0-9]-*.md')):
            meta, body = _parse(f.read_text())
            self.t[meta['stage']] = {'meta': meta, 'body': body, 'file': f}

    # ---- queries
    def status(self, n):
        return self.t[n]['meta']['status']

    def frontier(self):
        return [n for n in sorted(self.t) if self.status(n) == 'ready']

    def downstream(self, n):
        """Stages invalidated when stage n is reopened: those blocked by n (unless they list n in reopen_skips), and
        everything blocked by those, transitively."""
        out, todo = set(), [n]
        while todo:
            r = todo.pop()
            for m, s in self.graph.items():
                if r in s['blocked_by'] and r not in s.get('reopen_skips', []) and m not in out:
                    out.add(m); todo.append(m)
        return sorted(out)

    # ---- transitions
    def _need(self, n, *allowed):
        if self.status(n) not in allowed:
            raise StateError(f'stage {n} is {self.status(n)}, expected {" or ".join(allowed)}')

    def _set(self, n, status):
        self.t[n]['meta']['status'] = status

    def _log(self, n, section, line):
        """Append a line at the end of a section of the ticket's body."""
        body = self.t[n]['body']
        i = body.index(f'## {section}\n') + len(section) + 4
        j = body.find('\n## ', i)
        if j < 0:
            body = body.rstrip('\n') + '\n' + line + '\n'
        else:
            body = body[:j].rstrip('\n') + '\n' + line + '\n' + body[j:]
        self.t[n]['body'] = body

    def refresh(self):
        for n in sorted(self.t):
            if self.status(n) == 'blocked' and all(self.status(b) == 'done' for b in self.t[n]['meta']['blocked_by']):
                self._set(n, 'ready')

    def start(self, n):
        self._need(n, 'ready'); self._set(n, 'in-progress')

    def submit(self, n):
        self._need(n, 'in-progress'); self._set(n, 'in-review')

    def review(self, n, verdict, note=''):
        self._need(n, 'in-review')
        m = self.t[n]['meta']; m['round'] += 1
        if verdict == 'pass':
            m['fails'] = 0
            self._set(n, 'at-gate' if m['gate'] not in ('none', None) else 'done')
        elif verdict == 'fail':
            m['fails'] += 1
            self._set(n, 'needs-mikael' if m['fails'] >= 2 else 'in-progress')
        else:
            raise StateError('verdict is pass or fail')
        self._log(n, 'Review log', f"- {datetime.date.today()} · round {m['round']} · {verdict}" + (f' · {note}' if note else ''))
        self.refresh()

    def gate(self, n, decision, note=''):
        self._need(n, 'at-gate')
        if decision == 'approve':
            self._set(n, 'done')
            self._log(n, 'Gate notes', f'- {datetime.date.today()} · approved' + (f' · "{note}"' if note else ''))
        elif decision == 'reject':
            self._set(n, 'in-progress'); self.t[n]['meta']['fails'] = 0
            down = [d for d in self.downstream(n) if d in self.t]
            for d in down:
                self._set(d, 'blocked')
            self._log(n, 'Gate notes', f'- {datetime.date.today()} · rejected · "{note}" · reopened: {down or "nothing downstream"}')
        else:
            raise StateError('decision is approve or reject')
        self.refresh()

    def resume(self, n):
        self._need(n, 'needs-mikael'); self._set(n, 'in-progress'); self.t[n]['meta']['fails'] = 0

    def save(self):
        for x in self.t.values():
            x['file'].write_text(_render(x['meta'], x['body']))

    def stale(self):
        """Voice and timing stages whose voice no longer matches script.md (spec D10): a script edited outside a gate
        rejection. The fix is the same as a rejection: rebuild the voice, then the timing."""
        from stage_check import stale_voice
        if not stale_voice(self.dir.parent):
            return []
        return [n for n, x in self.t.items() if x['meta']['id'] in ('voice', 'timing') and x['meta']['status'] != 'blocked']

    def board(self):
        stale = self.stale()
        rows = [f"{n:>2}  {x['meta']['id']:<10} {x['meta']['status']:<13} blocked by {x['meta']['blocked_by'] or '-'}"
                f"{'  gate: ' + x['meta']['gate'] if x['meta']['gate'] not in ('none', None) else ''}"
                f"{'  round ' + str(x['meta']['round']) if x['meta']['round'] else ''}"
                f"{'  STALE: script changed since the voice was built' if n in stale else ''}"
                for n, x in sorted(self.t.items())]
        return '\n'.join(rows) + f"\nfrontier: {self.frontier() or 'none'}"


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    cmd, proj, rest = argv[0], argv[1], argv[2:]
    b = Board(proj)
    if cmd == 'board':
        print(b.board()); return
    n = int(rest[0])
    try:
        if cmd in ('start', 'submit', 'resume'):
            getattr(b, cmd)(n)
        elif cmd in ('review', 'gate'):
            getattr(b, cmd)(n, rest[1], rest[2] if len(rest) > 2 else '')
        else:
            raise SystemExit(__doc__)
    except StateError as e:
        raise SystemExit(f'refused: {e}')
    b.save()
    print(b.board())


if __name__ == '__main__':
    main(sys.argv[1:])
