"""Shared helpers for the voice tools: read the narration from a project's script.md and apply its 'say' table.

narration(script_path)  {scene number: narration text}, from each "## N." scene's '**Narration:** "..."' line
load_lex(project)       <project>/voice/pronunciation.json ('say', 'min_gap', 'azure_sub', 'azure_ipa')
apply_say(text, lex)    spells numbers and names the way a person reads them
"""
import json, os, re


def narration(script_path):
    s = open(script_path, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^## (\d+)\. .*?\n\*\*Narration:\*\* "(.*?)"\n', s, re.S | re.M):
        out[int(m.group(1))] = ' '.join(m.group(2).split())
    return out


def load_lex(project):
    p = os.path.join(project, 'voice', 'pronunciation.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'say': {}}


def apply_say(text, lex):
    for k in sorted(lex.get('say', {}), key=len, reverse=True):
        text = text.replace(k, lex['say'][k])
    return text
