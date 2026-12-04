"""The stage 1 and 2 checks must catch known-bad facts and scripts (a test of the test). Run: python3 -m pytest tools/tests -q"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import stage_check as sc  # noqa: E402

HEAD = '| ID | Fact | On screen (pt-BR) | Source says | Where |\n|---|---|---|---|---|\n'
GOOD_ROW = '| T1 | The repo has a README | o projeto tem um README | "A personal learning lab on AI-assisted video production" | file README.md |\n'
CAUTION = '\n## Cautions from the source\n\n- Made in two days by one person (journal: Next step).\n'


def make(tmp_path, facts_rows, script=None, ceiling='ceiling 60 s'):
    p = tmp_path / 'proj'
    p.mkdir()
    (p / 'facts.md').write_text('# facts\n\n' + HEAD + facts_rows + CAUTION)
    (p / 'brief.md').write_text(f'| Length | target ~45 s, {ceiling} |\n')
    if script is not None:
        (p / 'script.md').write_text(script)
    return p


def verdicts(results):
    return {crit: ok for crit, ok, _ in results}


def test_good_facts_pass(tmp_path):
    assert all(verdicts(sc.check_facts(make(tmp_path, GOOD_ROW))).values())


def test_a_quote_that_is_not_at_its_location_fails(tmp_path):
    row = '| T2 | Invented | inventado | "a sentence nobody ever wrote here" | file README.md |\n'
    v = verdicts(sc.check_facts(make(tmp_path, GOOD_ROW + row)))
    assert v['every quote is found word for word at its location'] is False


def test_a_fact_without_a_quote_fails(tmp_path):
    row = '| T3 | No quote | sem citação |  | file README.md |\n'
    assert verdicts(sc.check_facts(make(tmp_path, row)))['every fact has a claim, on-screen wording, a quote and a location'] is False


def test_a_missing_commit_fails(tmp_path):
    row = '| T4 | Ghost commit | commit | "anything" | commit 0000000 |\n'
    assert verdicts(sc.check_facts(make(tmp_path, row)))['every quote is found word for word at its location'] is False


ROW_428 = '| A1 | 428 teens | 428 adolescentes | "428 adolescents" | p. 1 |\n'
SCRIPT = '''# Script

## 1. Hook
**Narration:** "Um estudo com 428 adolescentes mostrou isso."

On screen: chip "428 adolescentes" {cite}.
'''


def test_a_number_with_its_fact_passes(tmp_path):
    p = make(tmp_path, ROW_428, SCRIPT.format(cite='(A1)'))
    assert all(verdicts(sc.check_script(p)).values())


def test_a_number_without_a_fact_in_its_scene_fails(tmp_path):
    p = make(tmp_path, ROW_428, SCRIPT.format(cite=''))
    assert verdicts(sc.check_script(p))['every number has a fact ID in its scene and is written as in facts.md'] is False


def test_a_rounded_number_fails(tmp_path):
    row = '| A3 | Mean age 14.88 | idade média 14,88 | "M = 14.88" | p. 3 |\n'
    script = '## 1. Age\n**Narration:** "A idade média era 15 anos."\n\nOn screen: "15 anos" (A3)\n'
    assert verdicts(sc.check_script(make(tmp_path, row, script)))['every number has a fact ID in its scene and is written as in facts.md'] is False


def test_a_script_over_the_ceiling_fails(tmp_path):
    long = ' '.join(['palavra'] * 200)
    script = f'## 1. Long\n**Narration:** "{long}."\n\nOn screen: nothing\n'
    assert verdicts(sc.check_script(make(tmp_path, GOOD_ROW, script)))["estimated length within the brief's ceiling"] is False


def test_a_brief_without_a_ceiling_fails(tmp_path):
    script = '## 1. Short\n**Narration:** "Oi."\n\nOn screen: nothing\n'
    assert verdicts(sc.check_script(make(tmp_path, GOOD_ROW, script, ceiling='')))["estimated length within the brief's ceiling"] is False


def test_an_on_screen_number_not_in_facts_is_flagged():
    texts = [{'full': '428 adolescentes', 'type': 'card'}, {'full': 'Paidéia (2022)', 'type': 'card'},
             {'full': 'Paidéia, 32, e3203', 'type': 'source'}]
    bad = sc.unsourced_numbers(texts, '428 adolescentes · idade 14,88')
    assert bad == {'"2022" in "Paidéia (2022)"'}       # parentheses count on screen; a citation line does not


def test_colour_values_in_a_scenes_file_are_found_outside_comments():
    src = "// accent #ff0000 is in the theme\n{ type: 'card', color: 'highlight' }, { type: 'chip', color: '#e0c' }"
    assert sc.colour_values(src) == ['#e0c']
