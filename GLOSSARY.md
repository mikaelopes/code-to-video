# Glossary

The words agents and people use for this lab's videos. Each entry gives the English term used in code and docs, then
the pt-BR word Mikael uses in chat. There are no implementation details here: values live in MOTION.md, the kit and
each brief.

## The video

**Video**:
One finished piece, made in one project folder `projects/NN-slug/`.

**Cut** (*corte*):
One version of a video's timeline: a voice track plus the shots timed to it (`lucas12` = the author's voice at 1.2x).
A video can have several cuts; one is final.
_Avoid_: version, edit

**Scene** (*cena*):
A numbered part of the script ("## 3."), one idea told by the narration.

**Shot** (*tela*):
One kit screen shown on the timeline (`s05-quarter`). A scene has one or more shots.
_Avoid_: slide, frame (a frame is one image of the video)

**Hook** (*gancho*):
The first 3–5 s, which must carry the promise of the video.

**Cover** (*capa*):
The still thumbnail. Its title and theme line match the opening shots.

## The look

**Theme**:
A palette and its painted page assets (`kit/themes/<id>.json`). A video uses one theme, named in its brief.

**Mood**:
The low or bright state of a theme. The **turn** (*virada*) is the crossfade from low to bright.

**Statement card** (*cartão de afirmação*):
The one dark card per shot that carries a conclusion, the paper or a help line (`surfaceDark`).

**Swipe** (*marca-texto*):
The painted stroke behind a marked word of a title.

**Stamp** (*carimbo*):
A small slanted label on the art, such as "caso ilustrativo".

**Still caption** (*legenda parada*):
A caption line shown whole from its first word and cut straight to the next line, with no word highlight.

**Safe zone** (*zona segura*):
The part of the frame that animated content keeps to, so an opened Reel's buttons and text do not cover it.

**Face guard**:
The area of a character's face that no text or shape may cover.

**Rig**:
A character exported as layers (base per mood, faces per expression, props) so the kit can animate it.

## Truth

**Fact** (*fato*):
One sourced statement in a video's `facts.md`, with an ID (A1, H1…), the source location (page, journal section or
commit) and a literal quote. Every number on screen or in the voice has a fact ID.

**Source**:
What a video explains: a paper, or for a process video, this repository.

## The flow

**Stage** (*etapa*):
One of the nine steps from topic to final mp4 (`docs/pipeline/spec.md`).

**Ticket** (*tarefa*):
A stage's unit of work in `projects/NN-slug/pipeline/`, with its blockers, acceptance criteria, status and review log.

**Blocked by**:
The tickets that must be done before a ticket can start.

**Frontier**:
Every ticket that is ready now (all its blockers done). The orchestrator starts all of them.

**Gate** (*ponto de parada*, ⏸):
A stop where Mikael decides on something he can see or hear. There are five: script, character, voice, screens +
colour, final.

**Creator**:
An agent that makes a stage's delivery.

**Reviewer**:
An agent that judges a delivery. Reviews have two axes:
- **Standards**: does it follow MOTION.md, the brand and this glossary?
- **Fidelity**: does it match the brief, the facts and the approved script?

**Check**:
A script that tests a stage's mechanical criteria and prints PASS or FAIL. A check, not an agent, owns anything a
machine can decide.

**Round**:
One review of a delivery. Two failed rounds in a row stop the flow for Mikael.

**Retro**:
The look back after a video: what should become a check, and what should become a rule.

## Flagged ambiguities

- "tela" was used both for a shot and for the phone screen. Here *tela* means a shot; the phone's screen is "o celular".
- "versão" was used for a cut and for a script draft. A timeline is a **cut**; a script has **drafts** (v3, v4).
