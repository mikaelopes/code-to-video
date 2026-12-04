"""Tests for the ticket state machine (tools/pipeline_state.py). Run: python3 -m pytest tools/tests -q"""
import subprocess, sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
from pipeline_state import Board, StateError  # noqa: E402


@pytest.fixture
def proj(tmp_path, monkeypatch):
    """A fresh project scaffolded by new_project.py inside a temp copy of the repo layout."""
    root = tmp_path / 'repo'
    (root / 'tools').mkdir(parents=True)
    for p in ('new_project.py',):
        (root / 'tools' / p).write_text((TOOLS / p).read_text())
    (root / 'pipeline').symlink_to(TOOLS.parent / 'pipeline')
    subprocess.run([sys.executable, str(root / 'tools' / 'new_project.py'), '42', 'test', '--title', 'T', '--source', 'S'],
                   cwd=root, check=True, capture_output=True)
    return root / 'projects' / '42-test'


def walk_to_done(b, n):
    """Take a ready stage through start, submit, a passing review and, if gated, approval."""
    b.start(n); b.submit(n); b.review(n, 'pass')
    if b.status(n) == 'at-gate':
        b.gate(n, 'approve')


def test_new_project_starts_with_stage_1_on_the_frontier(proj):
    b = Board(proj)
    assert len(b.t) == 9
    assert b.frontier() == [1]
    assert all(b.status(n) == 'blocked' for n in range(2, 10))


def test_frontier_opens_in_parallel_after_the_script_gate(proj):
    b = Board(proj)
    walk_to_done(b, 1)
    assert b.frontier() == [2]
    b.start(2); b.submit(2); b.review(2, 'pass')
    assert b.status(2) == 'at-gate' and b.frontier() == []
    b.gate(2, 'approve')
    assert b.frontier() == [3, 4]          # character and voice together (D9)
    walk_to_done(b, 3); walk_to_done(b, 4); walk_to_done(b, 5)
    walk_to_done(b, 6)
    assert b.frontier() == [7, 8]          # colour and sound together (D9)


def test_second_failed_review_in_a_row_stops_for_mikael(proj):
    b = Board(proj)
    b.start(1); b.submit(1); b.review(1, 'fail', 'fact A3 has no quote')
    assert b.status(1) == 'in-progress'
    b.submit(1); b.review(1, 'fail')
    assert b.status(1) == 'needs-mikael'
    b.resume(1)
    assert b.status(1) == 'in-progress'


def test_a_pass_resets_the_fail_count(proj):
    b = Board(proj)
    b.start(1); b.submit(1); b.review(1, 'fail'); b.submit(1); b.review(1, 'pass')
    assert b.t[1]['meta']['fails'] == 0
    b.start(2); b.submit(2); b.review(2, 'fail')
    assert b.status(2) == 'in-progress'   # one fail on stage 2, and stage 1's fail does not count


def test_rejecting_the_script_reopens_voice_timing_screens_and_sound_but_not_the_character(proj):
    b = Board(proj)
    for n in (1, 2, 3, 4, 5, 6):
        walk_to_done(b, n)
    assert b.downstream(2) == [4, 5, 6, 7, 8, 9]
    # reopen the script: it must be at the gate to be rejected
    b.t[2]['meta']['status'] = 'at-gate'
    b.gate(2, 'reject', 'o gancho está fraco')
    assert b.status(2) == 'in-progress'
    assert b.status(3) == 'done'
    assert [b.status(n) for n in (4, 5, 6, 7, 8, 9)] == ['blocked'] * 6
    assert 'o gancho está fraco' in b.t[2]['body']


def test_transitions_refuse_the_wrong_state(proj):
    b = Board(proj)
    with pytest.raises(StateError):
        b.start(2)                         # blocked
    with pytest.raises(StateError):
        b.review(1, 'pass')                # not in review
    with pytest.raises(StateError):
        b.gate(1, 'approve')               # not at a gate


def test_state_and_logs_survive_a_save(proj):
    b = Board(proj)
    b.start(1); b.submit(1); b.review(1, 'fail', 'missing quote'); b.save()
    b2 = Board(proj)
    assert b2.status(1) == 'in-progress'
    assert b2.t[1]['meta']['round'] == 1 and b2.t[1]['meta']['fails'] == 1
    assert 'round 1 · fail · missing quote' in b2.t[1]['body']
    assert b2.t[1]['body'].index('missing quote') < b2.t[1]['body'].index('## Gate notes')


def test_the_board_flags_a_voice_built_from_an_older_script(proj):
    b = Board(proj)
    for n in (1, 2):
        walk_to_done(b, n)
    (proj / 'script.md').write_text('# v1\n')
    (proj / 'voice' / 'manifest.json').write_text('{"script_sha1": "an older script"}')
    assert b.stale() == [4]                   # voice is ready; timing is still blocked, so nothing to flag there
    assert 'STALE' in b.board().splitlines()[3]
