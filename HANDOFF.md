# Handoff

Newest entry on top. Keep each one short: someone should be able to pick up from it in two minutes.

<!-- Copy this for each session:
## DATE, who, which machine
**Did:**
**Works / broke:** (exact error, not a summary)
**Real numbers:** (speed, memory, hours, with the file they came from)
**Decided:**
**Next:** task number and exact command
**Waiting on:** question number or person
-->

## Dec 30, 2026, third planning session, no hardware

**Did:** Moved everything onto Pablo and took the Windows PC out of the workflow. Added shared-folder steps to T01. `eval/bench.py` now measures how much memory a build adds, so the 3090 can show whether it fits in 8 GB.

**Decided:** Pablo only. M approved the numbers in `PLAN.md` section 2.

**Next:** T01.

**Waiting on:** Q11 (does P have `sudo`?) and Q12 (is P a collaborator on GitHub?) for T01. Q2 (P's yes on the numbers) before Gate 2.

## Dec 30, 2026, second planning session, no hardware

**Did:** Added the Sakura matchup (`scripts/vs_sakura.sh`, task T12b) and an optional `DEEP=1` mode for extra scoring runs. Tested on a stand-in model only.

**Decided:** Matching Sakura's drift at the same size, from the same weights, counts as a win. Beating it is a bonus. P has his own account on Pablo.

**Next:** T01 on Pablo and T04 on the Windows PC. Nothing is blocking either one.

**Waiting on:** Q2, a final yes from both on the numbers in `PLAN.md` section 2, before Gate 2.

## Dec 30, 2026, planning session, no hardware

**Did:** Added `CLAUDE.md`, `TASKS.md`, `QUESTIONS.md` and this file. Added unattended scoring (`scripts/score_build.sh`), a smoke test (`eval/smoke.py`) and a progress check (`scripts/status.py`). `same_weights.py` can now tell retrained weights from a different file layout.

**Works:** every new script on a stand-in model or fake server, including when a model fails to load. llama.cpp `b13810` includes K2's chat template and code to separate its thinking.

**Not run yet:** nothing has touched Pablo, the Windows PC or the real weights. The full list is in `QUESTIONS.md` under "Not proven yet".

**Next:** T01 on Pablo and T04 on the Windows PC. They don't depend on each other.

**Waiting on:** Q1 (P's access to Pablo) if P is running T01. Q2 (P agrees to the win rules) before Gate 2.
