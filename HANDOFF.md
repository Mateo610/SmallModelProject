# Handoff

**Driving now:** T01 setup, tmux session k2, window setup, started Dec 31
**Running on the 3090:** nothing

*Example: `T14 overnight scoring, tmux session k2, started Jan 5 at 9 PM, about 10 hours`*

---

Newest entry on top. Keep each one short: someone should be able to pick up from it in two minutes.

<!-- Copy this for each session:
## DATE
**Did:**
**Works / broke:** (exact error, not a summary)
**Real numbers:** (speed, memory, hours, with the file they came from)
**Decided:**
**Next:** task number and exact command
**Waiting on:** question number
-->

## Dec 30, 2026, method review, no hardware

**Did:** Checked the approach against current methods. Biggest gap: we picked bits per layer but never improved the rounding. Added AutoRound (`scripts/autoround_k2.py`) and rebuilt the candidates as a clean comparison, C0 to C4. Added a loop check (T12c), longer text for the drift test and a win check against C0.

**Works:** the full build and Sakura matchup on a tiny K2-style model. Fixed a llama.cpp quirk where the drift tool sometimes exits before writing its result.

**Not run yet:** AutoRound on the real model.

**Next:** T01.

**Waiting on:** nothing.

## Dec 30, 2026, third planning session, no hardware

**Did:** Moved everything onto Pablo and took the Windows PC out of the workflow. Added shared-folder steps to T01. `eval/bench.py` now measures how much memory a build adds, so the 3090 can show whether it fits in 8 GB.

**Decided:** Pablo only. The numbers in `PLAN.md` section 2 are approved. No set roles: whoever has time drives.

**Next:** T01.

**Waiting on:** nothing. T01 can start now.

## Dec 30, 2026, earlier planning, no hardware

**Did:** Wrote the plan, tasks, questions and starter scripts. Added unattended scoring, a smoke test, a progress check and the Sakura matchup (T12b).

**Works:** every script on a stand-in model or fake server. llama.cpp `b13810` includes K2's chat template and code to separate its thinking.

**Not run yet:** nothing has touched Pablo or the real weights. The full list is in `QUESTIONS.md` under "Not proven yet".

**Decided:** Matching Sakura's drift at the same size, from the same weights, counts as a win. Beating it is a bonus.
