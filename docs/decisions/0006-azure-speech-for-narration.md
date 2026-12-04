# ADR 0006: Azure Speech (SSML) for narration, edge-tts as fallback

**Date:** 2026-12-03 · **Status:** accepted (Mikael chose Azure Thalita by ear)

## Context
The lab narrated with edge-tts. It is free and needs no account, but it takes plain text only, so there is no
control over pauses or pronunciation. Mikael found the pauses too short in every voice.

We tried three other routes (docs/journal.md, stage 5, parts 2–4):
- one request per phrase with designed silences: choppy;
- Kokoro with phoneme input: dropped by Mikael;
- widening the gaps after synthesis: it works, but stays a patch.

## Decision
- **Engine.** Narration comes from **Azure Speech**, through its REST API and SSML. Voice
  `pt-BR-ThalitaMultilingualNeural` at +8%, free tier F0 in region brazilsouth.
- **Pauses** are `<break>` elements, with lengths from `min_gap` in the project's `voice/pronunciation.json`.
- **Pronunciation** fixes are `<sub>` and `<phoneme>` (lists `azure_sub` and `azure_ipa`).
- **Numbers** are spelled the way a person reads them (`say`).
- **The key** is a network secret of the cloud environment. The proxy adds the header, so the key is never in the
  repo, in env or in chat.
- **Word timings**, which the REST API does not return, come from Whisper word timestamps on the final audio.
- **Fallback.** edge-tts (`tools/voice.py`) stays for when Azure is not reachable: same voice, gaps widened after
  synthesis.
- **The pronunciation gate.** `tools/voice_check.py` (Whisper) diffs every narration audio against the script, word
  by word, before the voice is used.

## Consequences
- **Account.** The lab now depends on an Azure account. The whole video is about 2,900 characters; the free tier is
  500,000 a month.
- **HD voices** (`DragonHD`) cost more on paid tiers. They are not used without checking the price.
- **Choice.** Twenty pt-BR voices instead of three.

**Update (video 01 final):** the narration became the author's cloned voice (ElevenLabs, parts made by Mikael). The
edge-tts fallback (`tools/voice.py`) was removed; `tools/voice_azure.py` stays as the scripted reserve.
