# Spec: a video pipeline run by agents

Status: draft for Mikael's approval. Decisions from two grilling rounds (2026-12-04), shaped on
[mattpocock/skills](https://github.com/mattpocock/skills) (`grilling`, `to-spec`, `to-tickets`, `implement-spec`,
`code-review`, `retro`, `writing-for-agents`).

## Problem

Video 01 took about 56 commits over two days. The path from the paper to the final cut is in `docs/journal.md`, and
it ran through one long conversation. The steps that went back and forth most were the script, the colour and the
character, and each was unblocked by Mikael looking at something concrete. The mechanical checks (accessibility audit,
face guard, figure/ground, Whisper diff) caught real bugs many times.

We want the same process as a repeatable flow for any video of the lab:
- an orchestrator works a task graph;
- creator agents start from a fresh context and are given pointers only;
- reviewers judge each delivery on two separate axes;
- the flow stops only where Mikael's eye or ear decides.

## Decisions

| # | Decision |
|---|---|
| D1 | Creators and reviewers are **subagents** in `.claude/agents/` (versioned). The orchestrator is a user-invoked skill, **`/produzir-video`**. Every subagent starts with a fresh context and gets **context pointers** (paths to brief, facts, script, MOTION.md, the ticket), never a summary. |
| D2 | A video's tasks are **tickets** in `projects/NN-slug/pipeline/NN-stage.md`, each with *blocked by*, acceptance criteria, status, a review log and a round counter. |
| D3 | **Five gates** (⏸): script, character, voice, screens + colour, final. Everything else moves on its own when the reviewers pass. |
| D4 | Default narrator: **Azure Thalita** (`tools/voice_azure.py`, SSML pauses). ElevenLabs is an optional swap, tested after the first version if needed. Out of scope for now. |
| D5 | The flow is **generic**. Lab-wide look and rules live in `MOTION.md`; each video's choices (palette, voice, title, sensitive-topic rules such as the CVV 188 card) live in its `brief.md`. |
| D6 | A **`GLOSSARY.md`** gives agents and people one vocabulary. |
| D7 | Every video ends with a **retro**: mechanical mistakes become automatic checks; judgement calls become rules in `MOTION.md` or a reviewer's brief. |
| D8 | A reviewer fails a delivery → the creator fixes it → review again. After **2 failed rounds in a row** the orchestrator stops and asks Mikael. |
| D9 | **Parallel where the graph allows**: after the script gate, character and voice run together; after screens, colour and sound run together. |
| D10 | **A rejection at a gate reopens that stage** with Mikael's note, and every stage downstream of it goes back to *blocked*. A script change invalidates voice, timing, screens and sound, not the character. |
| D11 | **Character reuse**: stage 3 first asks "reuse an existing character or make a new one?". On reuse it only checks whether the script needs new expressions or poses. |
| D12 | **Cost**: mechanical checks are scripts, not agents. Judgement reviewers run on Sonnet. Creators run on the default model. |
| D13 | `MOTION.md` is split: lab-wide rules stay (type, timing, motion, never-list, still captions, the measured safe zone); video 01's choices move to its `brief.md`. |
| D14 | **Pilot**: a ~60 s video, "como fizemos o vídeo do zero com ferramentas de IA". Its source is this repository: `docs/journal.md`, the ADRs and the git log. Its facts cite a journal section or a commit instead of a page. |

## Stages, agents and checks

| Stage | Creator agent | Check script (mechanical) | Reviewer agents (judgement, Sonnet) | Blocked by | Gate |
|---|---|---|---|---|---|
| 1. Topic and facts | `researcher` | `check_facts`: every fact has ID, source location and a literal quote | `fidelity-reviewer` | none | |
| 2. Script | `scriptwriter` | `check_script`: every number has a fact ID; estimated length within the brief's ceiling | `fidelity-reviewer`, `hook-reviewer`, `tone-reviewer` | 1 | ⏸ script + Azure audio preview |
| 3. Character | `illustrator` (claude-drawing, rig) | rig exports every layer; face guard present | `visual-reviewer` ("what does this read as?", joints at phone size) | 2 | ⏸ render sheet |
| 4. Voice | (script: `voice_azure.py`) | `voice_check.py`: 0 errors in content words; `min_gap` respected; length logged | none | 2 | ⏸ the whole mp3 + Whisper report |
| 5. Timing | (script: `timing.py`) | every script word has a time; no caption line ends on "de" or a number | none | 4 | |
| 6. Screens | `scene-director` | audit at 3 moments per shot: 0 issues; every on-screen number matches `facts.md` | `standards-reviewer`, `fidelity-reviewer`, `visual-reviewer` | 3, 5 | |
| 7. Colour | `colorist` (theme from the brief; live picker at the gate) | WCAG 4.5:1 for text; figure/ground passes or each flag is justified | `standards-reviewer` | 6 | ⏸ with screens: contact sheet + live picker |
| 8. Sound | (scripts: `sound_events.mjs`, `sound.py`) | -14 LUFS, true peak -1.5 dB; no effect while the voice speaks | none | 6 | |
| 9. Production | (script: render) | ffprobe matches the reel spec (H.264 High, yuv420p, tv range, bt709, AAC, faststart); length = voice length; frame strip made | `standards-reviewer` (frame strip against MOTION.md) | 7, 8 | ⏸ mp4 + frame strip |

**Two axes.** Reviews are split as in `code-review`, so one axis cannot mask the other:
- **Standards**: MOTION.md, brand.md, GLOSSARY.md and the audit. The `standards-reviewer` covers this axis.
- **Fidelity**: the brief, the facts and the approved script. The `fidelity-reviewer` covers this axis.

Stage-specific critics (hook, tone, visual) report alongside. The orchestrator shows the reports side by side and does
not rerank them across axes.

## Ticket states

`blocked` → `ready` (all blockers done) → `in-progress` → `in-review` → `done`, or `at-gate` → `done` for gated stages.

From review, a failure goes back to `in-progress` and the round counter goes up. A second failure in a row moves the
ticket to `needs-mikael`. A rejection at a gate moves the ticket back to `in-progress` with the note, and every ticket
downstream of it goes back to `blocked`. The **frontier** is every `ready` ticket; the orchestrator dispatches all of
them at once.

## Files

```
GLOSSARY.md                          vocabulary (D6)
MOTION.md                            lab-wide look and rules (D13)
.claude/agents/<name>.md             creators and reviewers (D1), versioned
.claude/skills/produzir-video/       orchestrator skill (versioned through a .gitignore exception;
                                     third-party skills stay out, ADR 0001)
pipeline/stages.json                 the nine stages: blockers, creator, reviewers, gate, criteria (single source)
pipeline/templates/                  brief.md, facts.md and the ticket template filled from stages.json
tools/new_project.py                 scaffolds projects/NN-slug from the templates
tools/stage_check.py <stage> <proj>  runs the mechanical checks of a stage, prints PASS/FAIL per criterion
projects/NN-slug/pipeline/           the video's tickets, review logs and gate notes
```

The render is project-agnostic (`tools/render_cut.sh`, PROJECT/CUT/THEME/AUDIO); video 01 keeps a thin wrapper with
its defaults and re-renders identically through it.

## Out of scope

- ElevenLabs narration (D4).
- 3D.
- Publishing (Instagram, Release): Mikael does it by hand.
- Re-running video 01 through the flow.

## Done when

- The pilot video exists, made through `/produzir-video` from scaffold to final mp4.
- It stopped at each of the five gates.
- Every ticket closed with its review log.
- A retro was run at the end.
