# Notes for the retro (ticket 08)

- 2026-12-04, stage 2: the hook-reviewer failed the script twice while fidelity and tone passed. Mikael: check whether
  its rules are calibrated for a 60 s video (decision at needs-mikael: round 3 applies the hook reviewer's rewrites).
- Stage 2: the scriptwriter does not make the Azure audio preview for the gate; the orchestrator does. Say so in the
  skill and the stage data.
- Custom agents in .claude/agents/ were not registered as subagent types in a session that created them; the
  orchestrator dispatched general-purpose agents pointed at the agent file. Check after a restart.
- Length estimate runs long: check_script said about 65 s for round 3; the Azure Thalita preview (rate +8%, 0.4 s between scenes) is 57.3 s. Calibrate words/2.3 + pauses against real previews.
- Script gate, first visit: Mikael asked for "o autor" in place of his name. The swap made scene 2 ambiguous ("o autor"
  over Prof. Lucas's credit, and facts.md calls him "the author" in T7 and V7). Only the fidelity reviewer caught it. Rule
  to consider: a person named only by role is anchored on first use ("o autor deste vídeo").
- Round 5 re-ran only the reviewer that failed, because the fix only removed words. Decide whether the skill allows that
  and say so.
- Gate answer "B" (approve with the reviewers' optional edits): the orchestrator applied four wording edits, re-ran both
  checks and approved without another review round. Decide whether that is allowed for wording-only edits, and say so
  in the skill.
- Stage 4: Azure Thalita reads "IA" as "inteligência artificial" (about 1.3 s, where "i-á" takes about 0.3 s), so the
  caption and the voice disagreed. The Whisper check caught it, and `azure_sub {"IA": "i á"}` fixed it. Consider making
  it a lab-wide default in the pronunciation template.
- Stage 4: Whisper word times drift by up to 0.5 s between runs. The same 1 s break measured 0.96 s, then 0.42 s.
  Pauses are now measured in the audio (silencedetect), and Whisper only places them. Whisper's spellings also vary
  per run (cutovê-los, cutover los), so heard_as takes a list.
- Stage 4: the names Whisper misheard ("Claude" as "clode") went away once the script's names were passed to it as
  vocabulary.
- Stage 3: the orchestrator's own look at the sheet caught something no check or reviewer covers: a reused still (video
  01's cover) carries a number that is not in this video's facts. Consider having check_script, or a stage 6 check,
  list the text inside reused stills.
- Stage 3: a reviewer dispatch failed once on a usage limit (HTTP 429). Retrying worked. The skill should say: retry once,
  then stop and tell Mikael.
- Stage 6, round 1: all three reviewers failed it, each on its own axis, and the check passed. The audit cannot see
  whether a still shows what its card claims (s05b: legible text under "difícil de ler"), and it does not compare type
  sizes with MOTION §3. Consider a type-size check from the audit's sizes against the §3 table.
- Stage 6: the visual reviewer quoted sizes "at phone scale" against the 30 px minimum, which is measured in the 1080
  frame. Say in visual-reviewer.md which scale the type minimums use.
- Stage 7: the audit's figure test flags a swipe that is laid out but not painted yet (the s05a snapshot at 65%). Make
  the audit skip a layer whose paint opacity is under its threshold, as it already does for text.
- Stage 7: the live picker is still video 01's (its screens.json). A per-project picker built from the project's own
  screens would make the gate's fine tuning concrete.
- Stage 6 on video 01: the screens check flags "2022" (the paper's year is in the facts header, not in a fact row).
  Older videos are not re-checked, but the facts template should say that a year shown on screen needs a row.
- Build ticket 07 said "no effect while the voice speaks"; MOTION §6 says effects sit "under the voice". The written
  rule won: the check keeps effects 6 dB under the voice's speech level (pilot: 6.9 dB). Align spec.md with MOTION.
- render_cut.sh's duration estimate uses 0.25 s a frame; measure the pilot's real time and update SEC_PER_FRAME.
- Stage 9: the audit at 30%, 65% and the end could not see dead stretches (a page holding only its caption for 2 s
  before the first entrance). Add a check from the snaps or the scenes: the longest time from a shot's start, or from
  a layer leaving, to the next entrance.
- Stage 9's fixes land in stage 6's file. Stage 9 has no creator, so the orchestrator sent them to the scene director;
  say so in the skill.
