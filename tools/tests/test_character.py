"""The stage 3 check must catch a rig with a missing layer, a missing face guard, an uncovered scene and a stale sheet,
and character_sheet.py must compose a rig pose. Run: python3 -m pytest tools/tests -q"""
import json, os, sys, time
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import stage_check as sc  # noqa: E402
import character_sheet as cs  # noqa: E402

SCRIPT = '''## 1. Hook
**Narration:** "A Bia estuda."

On screen: Bia at her desk.

## 2. Close
**Narration:** "Fim."

On screen: credits.
'''


def make(tmp_path, monkeypatch, face_box=(4, 4, 8, 8), drop=None, needs=None, sheet=True):
    monkeypatch.setattr(sc, 'ROOT', tmp_path)
    rig_dir = tmp_path / 'rig'
    rig_dir.mkdir()
    for f in ('base_low.jpg', 'base_bright.jpg'):
        Image.new('RGB', (20, 30), 'white').save(rig_dir / f)
    for f in ('face_tired.png', 'face_smile.png', 'pen.png'):
        Image.new('RGBA', (8, 8), (0, 0, 0, 255)).save(rig_dir / f)
    if drop:
        os.remove(rig_dir / drop)
    rig = {'size': [20, 30], 'base_low': 'base_low.jpg', 'base_bright': 'base_bright.jpg',
           'face': {'box': list(face_box), 'src': {'tired': 'face_tired.png', 'smile': 'face_smile.png'}},
           'pen': {'src': 'pen.png', 'box': [10, 20, 4, 6]}}
    (rig_dir / 'rig.json').write_text(json.dumps(rig))
    p = tmp_path / 'proj'
    (p / 'art' / 'character').mkdir(parents=True)
    (p / 'script.md').write_text(SCRIPT)
    spec = {'name': 'Bia', 'decision': 'reuse', 'decision_note': 'Mikael, pilot grilling', 'rig': 'rig/rig.json',
            'needs': needs if needs is not None else [{'scene': 1, 'need': 'desk', 'pose': {'mood': 'low', 'face': 'tired'}}]}
    (p / 'art' / 'character' / 'character.json').write_text(json.dumps(spec))
    if sheet:
        time.sleep(0.01)
        Image.new('RGB', (10, 10)).save(p / 'art' / 'character' / 'sheet.jpg')
    return p


def verdicts(results):
    return {crit: ok for crit, ok, _ in results}


def test_a_complete_reuse_passes(tmp_path, monkeypatch):
    assert all(verdicts(sc.check_character(make(tmp_path, monkeypatch))).values())


def test_a_missing_layer_fails(tmp_path, monkeypatch):
    v = verdicts(sc.check_character(make(tmp_path, monkeypatch, drop='face_smile.png')))
    assert v['the rig exports every layer'] is False


def test_a_face_box_outside_the_frame_fails(tmp_path, monkeypatch):
    v = verdicts(sc.check_character(make(tmp_path, monkeypatch, face_box=(15, 4, 8, 8))))
    assert v['the rig marks the face guard zone (face.box inside the frame)'] is False


def test_a_scene_showing_the_character_without_a_need_fails(tmp_path, monkeypatch):
    v = verdicts(sc.check_character(make(tmp_path, monkeypatch, needs=[])))
    assert v['every scene that shows the character has its pose or art'] is False


def test_a_pose_the_rig_cannot_make_fails(tmp_path, monkeypatch):
    needs = [{'scene': 1, 'need': 'desk', 'pose': {'mood': 'low', 'face': 'angry'}}]
    v = verdicts(sc.check_character(make(tmp_path, monkeypatch, needs=needs)))
    assert v['every scene that shows the character has its pose or art'] is False


def test_no_sheet_fails(tmp_path, monkeypatch):
    v = verdicts(sc.check_character(make(tmp_path, monkeypatch, sheet=False)))
    assert v['render sheet at phone size, newer than character.json (tools/character_sheet.py)'] is False


def test_compose_puts_the_face_on_the_base(tmp_path, monkeypatch):
    make(tmp_path, monkeypatch)
    img = cs.compose(tmp_path / 'rig' / 'rig.json', 'low', 'tired')
    assert img.size == (20, 30)
    assert img.getpixel((6, 6)) == (0, 0, 0) and img.getpixel((1, 1)) == (255, 255, 255)
