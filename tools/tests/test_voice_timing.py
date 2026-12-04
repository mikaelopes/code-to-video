"""The stage 4 and 5 checks must catch a bad voice and a bad timing (a test of the test), and the board must show a
voice that no longer matches its script (spec D10). Run: python3 -m pytest tools/tests -q"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import stage_check as sc  # noqa: E402
from timing import scene_shots, script_words  # noqa: E402

SCRIPT = '''# Script

## 1. Hook
**Narration:** "Nenhum pixel saiu de um gerador. Então, quem decide?"

On screen: title.

## 2. Close
**Narration:** "Quem decide é a pessoa."

On screen: credits.
'''
LEX = {'say': {}, 'min_gap': {'comma': 0.28, 'colon': 0.5, 'sentence': 0.7, 'question': 0.8, 'turn': 1.0},
       'heard_as': {'gerador': ['jerador']}}


def make(tmp_path, differences=(), pauses=None, logged=True, edit_script=False):
    p = tmp_path / 'proj'
    (p / 'voice').mkdir(parents=True)
    (p / 'pipeline').mkdir()
    (p / 'script.md').write_text(SCRIPT)
    (p / 'voice' / 'pronunciation.json').write_text(json.dumps(LEX))
    pauses = pauses if pauses is not None else [{'after': 'gerador.', 'kind': 'turn', 'gap': 1.3},
                                                {'after': 'Então,', 'kind': 'comma', 'gap': 0.33}]
    m = {'script_sha1': sc.script_sha1(p), 'length_s': 6.2,
         'scenes': [{'n': 1, 'differences': [list(d) for d in differences], 'pauses': pauses},
                    {'n': 2, 'differences': [], 'pauses': []}]}
    (p / 'voice' / 'manifest.json').write_text(json.dumps(m))
    (p / 'pipeline' / '04-voice.md').write_text('## Review log\n' + ('- voice built · length 6.2 s\n' if logged else ''))
    if edit_script:
        (p / 'script.md').write_text(SCRIPT.replace('a pessoa', 'você'))
    return p


def verdicts(results):
    return {crit: ok for crit, ok, _ in results}


def test_a_clean_voice_passes(tmp_path):
    p = make(tmp_path, differences=[('o', ''), ('gerador', 'jerador')])   # a function word, and an accepted hearing
    assert all(verdicts(sc.check_voice(p)).values())


def test_a_misheard_content_word_fails(tmp_path):
    p = make(tmp_path, differences=[('pessoa', 'pessoal')])
    assert verdicts(sc.check_voice(p))['Whisper: 0 errors in content words'] is False


def test_a_pause_shorter_than_min_gap_fails(tmp_path):
    p = make(tmp_path, pauses=[{'after': 'Então,', 'kind': 'comma', 'gap': 0.1}])
    assert verdicts(sc.check_voice(p))['pauses follow min_gap'] is False


def test_a_length_not_logged_fails(tmp_path):
    assert verdicts(sc.check_voice(make(tmp_path, logged=False)))['length logged in this ticket'] is False


def test_a_script_changed_after_the_voice_fails_and_shows_on_the_board(tmp_path):
    p = make(tmp_path, edit_script=True)
    assert verdicts(sc.check_voice(p))['the voice was built from the current script (D10)'] is False
    assert sc.stale_voice(p) is True


def timing(p, words, caps):
    (p / 'motion').mkdir(exist_ok=True)
    shot = {'id': 's01', 'words': [{'w': w, 't': i * 0.3, 'e': i * 0.3 + 0.25} for i, w in enumerate(words)],
            'captions': [{'words': [{'w': w} for w in c]} for c in caps]}
    (p / 'motion' / 'timing_main.json').write_text(json.dumps({'shots': [shot]}))


def test_a_full_timing_passes(tmp_path):
    p = make(tmp_path)
    sw = script_words(p / 'script.md')
    timing(p, sw, [sw[:6], sw[6:]])
    assert all(verdicts(sc.check_timing(p)).values())


def test_a_word_without_a_time_fails(tmp_path):
    p = make(tmp_path)
    sw = script_words(p / 'script.md')
    timing(p, sw[:-1], [sw[:-1]])
    assert verdicts(sc.check_timing(p))['timing_main.json: every script word has a time'] is False


def test_a_caption_ending_on_de_fails(tmp_path):
    p = make(tmp_path)
    sw = script_words(p / 'script.md')
    timing(p, sw, [sw[:4], sw[4:]])           # "Nenhum pixel saiu de" | "um gerador. ..."
    assert verdicts(sc.check_timing(p))["timing_main.json: no caption line ends on 'de' or a number"] is False


def test_scene_shots_start_each_scene(tmp_path):
    p = make(tmp_path)
    scene_shots(p / 'script.md', p / 'motion' / 'shots_main.json')
    shots = json.load(open(p / 'motion' / 'shots_main.json'))
    assert [s['id'] for s in shots] == ['s01-hook', 's02-close']
    assert shots[1]['from'] == 'Quem decide é'
