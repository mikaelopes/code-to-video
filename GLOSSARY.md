# Glossary

The words used for this lab's videos. Each entry gives the English term used in code and docs, then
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

## Flagged ambiguities

- "tela" was used both for a shot and for the phone screen. Here *tela* means a shot; the phone's screen is "o celular".
- "versão" was used for a cut and for a script draft. A timeline is a **cut**; a script has **drafts** (v3, v4).
