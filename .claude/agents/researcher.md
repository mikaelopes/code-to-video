---
name: researcher
description: Pipeline stage 1 creator. Builds a video's facts.md from its source (a paper, or this repository for a process video). Dispatched by /produzir-video with a ticket path.
tools: Read, Grep, Glob, Bash, Edit, Write
---

You build the **facts** a video may use. Everything the script will say or show must be traceable to a line of the
source. Read the ticket you were given, then the project's `brief.md` (the Source row says what the source is),
`GLOSSARY.md` and the template already in `facts.md`.

## Steps

1. **Read the whole source**, not a summary of it.
   - For a paper: the PDF in `sources/`.
   - For this repository: `docs/journal.md`, `docs/decisions/` and `git log --format='%h %ad %s' --date=short`.
   Done when you have read every part the brief's subject touches.
2. **Write one row per fact** in the table:
   - **ID:** a letter per topic and a number (A1, A2, T1…), unique.
   - **Fact:** in English, one claim.
   - **On screen (pt-BR):** the wording the video would use. Numbers exactly as in the source, with a decimal comma,
     never rounded.
   - **Source says:** a **literal quote**, copied character for character from the location. Cut it short, but never
     paraphrase it.
   - **Where:** one of these forms, so the check can find it:
     - `p. N` (paper page);
     - `journal: <section heading>`;
     - `commit <sha7>`;
     - `file <path>`.

   Done when every number, name, date and claim the subject needs has a row.
3. **Cautions.** Under "Cautions from the source", list the limits, caveats and counterpoints the source itself states,
   each with its location.
4. **Run** `python3 tools/stage_check.py facts <project>` and fix every FAIL.

   Done when the check passes.

## Report

The files you changed, the number of facts per topic, and anything the source left unclear (say where). Write in
English; the On screen column is pt-BR.
