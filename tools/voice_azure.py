"""Narration with Azure Speech (REST, SSML): exact pauses and per-word pronunciation, which edge-tts cannot take.

Script reader and 'say' table from tools/script_text.py. Each , : . ? ! becomes an SSML <break> of the 'min_gap' length
from <project>/voice/pronunciation.json (a turn such as "E se..." gets the longest). Words listed under 'azure_sub'
are read as their alias (<sub>), words under 'azure_ipa' by their IPA (<phoneme>).

The key is never in code or in env: the session's network proxy adds the Ocp-Apim-Subscription-Key header for the
region's host. Free tier F0: 0.5 M characters a month; the whole video is about 2,900.

python3 tools/voice_azure.py projects/01-metapsi-bia --scenes 2,7 [--voice pt-BR-ThalitaMultilingualNeural] [--out DIR]
"""
import argparse, json, os, re, sys, urllib.request
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(__file__))
from script_text import narration, load_lex, apply_say

REGION = 'brazilsouth'
VOICE = 'pt-BR-ThalitaMultilingualNeural'
TURNS = ('E se', 'Mas', 'Agora', 'Então', 'De volta', 'Um:', 'Dois:', 'Três:', 'Quatro')


def break_kind(mark, rest):
    """The min_gap key of a pause: the mark, or 'turn' when a sentence ends before a turn such as "Mas"."""
    kind = {',': 'comma', ':': 'colon', ';': 'colon', '?': 'question'}.get(mark, 'sentence')
    return 'turn' if kind in ('sentence', 'question') and rest.startswith(TURNS) else kind


def ssml(text, voice, lex, rate):
    gap = lex['min_gap']
    sub = lex.get('azure_sub', {}); ipa = lex.get('azure_ipa', {})
    toks = re.findall(r"[\wÀ-ÿ'-]+|[,:;.?!]|[^\s\wÀ-ÿ]", text)
    out = []
    for i, t in enumerate(toks):
        if t in ipa:
            out.append(f'<phoneme alphabet="ipa" ph="{escape(ipa[t])}">{escape(t)}</phoneme>')
        elif t in sub:
            out.append(f'<sub alias="{escape(sub[t])}">{escape(t)}</sub>')
        elif t in ',:;.?!':
            kind = break_kind(t, ' '.join(toks[i + 1:i + 3]))
            out[-1] += escape(t)
            if i + 1 < len(toks):
                out.append(f'<break time="{int(gap[kind] * 1000)}ms"/>')
        else:
            out.append(escape(t))
    body = ' '.join(out)
    return (f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="pt-BR">'
            f'<voice name="{voice}"><prosody rate="{rate}">{body}</prosody></voice></speak>')


def synth(doc, path):
    req = urllib.request.Request(f'https://{REGION}.tts.speech.microsoft.com/cognitiveservices/v1', data=doc.encode('utf-8'),
                                 headers={'Content-Type': 'application/ssml+xml', 'User-Agent': 'code-to-video',
                                          'X-Microsoft-OutputFormat': 'audio-24khz-96kbitrate-mono-mp3'})
    with urllib.request.urlopen(req, timeout=120) as r:
        open(path, 'wb').write(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('--scenes', required=True)
    ap.add_argument('--voice', default=VOICE); ap.add_argument('--rate', default='+8%')
    ap.add_argument('--out')
    ap.add_argument('--script', default='script.md', help='script file inside the project')
    a = ap.parse_args()
    lex = load_lex(a.project)
    texts = narration(os.path.join(a.project, a.script))
    out = a.out or os.path.join(a.project, 'audio'); os.makedirs(out, exist_ok=True)
    tag = a.voice.replace('pt-BR-', '').replace(':', '_')
    for n in [int(x) for x in a.scenes.split(',')]:
        doc = ssml(apply_say(texts[n], lex), a.voice, lex, a.rate)
        path = os.path.join(out, f's{n:02d}_azure_{tag}.mp3')
        synth(doc, path)
        open(path[:-4] + '.ssml', 'w', encoding='utf-8').write(doc)
        print(path)


if __name__ == '__main__':
    main()
