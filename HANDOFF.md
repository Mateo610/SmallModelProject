# Handoff

**Driving now:** nobody
**Running on the 3090:** nothing. `pablo-swap` and `pablo-tts` were stopped for the tests. They can run until the next job, then stop them again.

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

## Jan 2, 2027, START HERE: what's left before Gate 2

Nothing needs the 3090 right now. The builds, drift, speed and loop checks are done. `c3` leads, but it isn't picked until Gate 4.

**A person has to:**
1. Get GPQA access (T02). Accept the terms on the website, then run `hf auth login` on Pablo with the same account.
2. Answer Q11: accept the MBPP cut-offs, or change the test?
3. Check answers by hand (T09). The MBPP and IFEval part (20 answers) doesn't need GPQA. Claude can show them one at a time, but a person decides if the marker got each one right.

**Once GPQA access works** (in `tmux`, `.venv` active):
```bash
systemctl --user stop pablo-swap pablo-tts
python eval/get_data.py && python calib/make_text.py --check
PILOT=1 scripts/score_build.sh original=models/source/k2-main-bf16.gguf official-q4=models/ifm/K2-Horizon-4B-Q4_K_M.gguf
python eval/mark.py --pilot && bash eval/mark_mbpp.sh --pilot && python eval/mark.py --pilot
python eval/health.py --pilot
```
It keeps the finished answers and adds only GPQA. If `--check` finds an overlap, stop and see T06.

**Then:** the last 10 of T09, Gate 2 (ask first), and T14 overnight. Use `health.py`'s new hours estimate to plan it.

**Worth knowing:** in the 24,576 pilot, the original and the official Q4 each got 62 of 80 right (MBPP 33 and 29, IFEval 29 and 33). That's far too few to conclude anything, but the gap may be small in our tests (C2, Gate 3).

## Jan 2, 2027, pilot rerun at 24,576 tokens, stopped before Gate 2

**Did:** read the cut-off answers from the first pilot, raised `max_tokens` from 16,384 to 24,576, reran MBPP and IFEval, and marked them. The first pilot is kept in `results/pilot_16k/` (Pablo only) and `results/scores_pilot_16k/`.

**Works / broke:** IFEval now passes for both builds. **MBPP still fails the 5% cut-off limit for both.**

**Real numbers** (`python eval/health.py --pilot`, 40 answers per row, so one answer is 2.5%):

| Build | Test | Readable | Cut off at 16,384 | Cut off at 24,576 | Avg tokens now | OK now? |
|---|---|---|---|---|---|---|
| original | MBPP | 100% | 4 of 40 | 3 of 40 | 2,794 | NO |
| original | IFEval | 100% | 0 of 40 | 1 of 40 | 1,720 | yes |
| official-q4 | MBPP | 100% | 6 of 40 | 6 of 40 | 4,891 | NO |
| official-q4 | IFEval | 100% | 4 of 40 | 2 of 40 | 2,294 | yes |

It estimates 16 GPU hours for all 8 scoring runs, without GPQA.

**Loops or just long?** Measured by how much of the last 1,500 words repeats, then read by eye.

| Build | Test | First pilot | Rerun |
|---|---|---|---|
| original | MBPP | 4 long | 3 long |
| original | IFEval | none cut off | 1 long |
| official-q4 | MBPP | 6 long | 1 loop (122), 5 long |
| official-q4 | IFEval | 4 loops | 2 loops |

- The long MBPP answers mostly can't work out what the question wants from its wording and examples, and keep trying theories. Questions 31, 122 and 218 cut off both builds in both pilots.
- The original never looped. The official Q4 did, but it was made from older weights, so this doesn't prove that shrinking the model caused it.
- The same seeds gave different answers in the two pilots, so some of the change between them is chance.

**Shared context:** the 81,920 tokens shared by 8 questions filled up. The server paused 7 official Q4 answers and recomputed them. None failed, and every cut-off reached the full 24,576 (`results/logs/server_official-q4.log`). It only costs time.

**Decided:** `max_tokens` is 24,576 (`PLAN.md` section 14). Gate 2 isn't passed and nothing is locked.

**Next:** answer Q11, then T09.

**Waiting on:** Q11, and T02 for GPQA. Once GPQA is in, run its part of the pilot too.

## Jan 2, 2027, speed tests and loop checks done

**Did:** T13 for all six builds, T12c for `original`, `c3` and `c2` (the two lowest drift).

**Works / broke:** everything passed. All six builds say `"fits_8gb": true`. Neither candidate is more than 2 points above the original's cut-off rate.

**Real numbers, speed** (`results/bench/`, 8,192 context):

| Build | Tokens/sec | Card memory used |
|---|---|---|
| `plain-q4` | 178.9 | 4,178 MiB |
| `c0` | 178.8 | 4,178 MiB |
| `c2` | 178.5 | 4,178 MiB |
| `c1` | 176.2 | 4,262 MiB |
| `c4` | 176.2 | 4,264 MiB |
| `c3` | 176.0 | 4,262 MiB |

**Real numbers, loop check** (`results/loopcheck/`, 16,384 token limit):

| Build | Cut off | Average length | Longest 10% start at |
|---|---|---|---|
| `original` | 1 of 134 | 1,129 | 2,113 |
| `c3` | 1 of 134 | 1,310 | 2,536 |
| `c2` | 0 of 134 | 1,184 | 1,940 |

`c3`'s answers averaged 16% longer than the original's. One run each, so it may be chance.

**Decided:** nothing. Gate 4 is still open, and the C17 overlap check has to come first.

**Next:** decide on `max_tokens` (entry below), rerun the pilot, then T09.

**Waiting on:** T02 for GPQA, and the `max_tokens` decision.

## Jan 2, 2027, overnight rerun finished

**Did:** `c2`, `c3`, their drift, the Sakura matchup (T12b), and marked the MBPP and IFEval pilot (T08).

**Works / broke:** every overnight step says `ok`. The AutoRound fix holds on the real model. The pilot **fails the cut-off check**: the limit is 5% per test, and only the original on IFEval passes.

**Real numbers, drift** (lower is better):

| Comparison | Build | Mean drift | ± |
|---|---|---|---|
| Ours (`results/drift/table.md`) | `c3` | 0.00806 | 0.00032 |
| | `c2` | 0.01055 | 0.00025 |
| | `c4` | 0.01274 | 0.00050 |
| | `c1` | 0.01280 | 0.00052 |
| | bartowski Q4_K_S | 0.01611 | 0.00029 |
| | `c0` | 0.01791 | 0.00038 |
| | bartowski IQ4_XS | 0.02191 | 0.00069 |
| | `plain-q4` | 0.05779 | 0.00106 |
| Sakura's size (`results/drift_sakura/table.md`) | `c3` | 0.01020 | 0.00018 |
| | `c4` | 0.01509 | 0.00034 |
| | `c1` | 0.01647 | 0.00074 |
| | Sakura | 0.01976 | 0.00045 |

`c3` beats Sakura on drift by the rule in T12b. C18 applies: our tuning and drift text come from the same prompt sets. Drift isn't a test score.

**Real numbers, pilot** (`python eval/health.py --pilot`, 40 answers per row, so one answer is 2.5%):

| Build | Test | Readable | Cut off | Avg tokens | OK? |
|---|---|---|---|---|---|
| official-q4 | MBPP | 100% | 15% | 3,396 | NO |
| official-q4 | IFEval | 100% | 10% | 3,071 | NO |
| original | MBPP | 100% | 10% | 2,481 | NO |
| original | IFEval | 100% | 0% | 1,082 | yes |

It estimates 13 GPU hours for all 8 scoring runs, without GPQA.

**Also noticed:** `c0.gguf` is 192 bytes bigger than `plain-q4.gguf`, the size limit for the builds.

**Decided:** nothing. `eval/settings.json` is unchanged.

**Next:** the team decides whether to raise `max_tokens` to 24,576, as `PLAN.md` Gate 2 and C1 say, and rerun the pilot. Then T09.

**Waiting on:** T02 for GPQA, and the `max_tokens` decision.

## Jan 2, 2027, first overnight run

**Did:** calibration text, `plain-q4`, `c0`, `c1`, `c4` and their drift, plus bartowski's two builds.

**Works / broke:** learned rounding crashed on layer 1 of 36: `TypeError: argument of type 'NoneType' is not iterable`. AutoRound expects a list of shared layers and K2 leaves it empty. Reproduced on the toy model and fixed in `scripts/autoround_k2.py`. Not rerun on the real model yet. `c2`, `c3` and the Sakura matchup are still missing because of it.

**Real numbers** (`results/drift/table.md`, lower is better): `c4` 0.01274, `c1` 0.01280 (a tie), bartowski Q4_K_S 0.01611, `c0` 0.01791, bartowski IQ4_XS 0.02191, `plain-q4` 0.05779.

**Next:** run the same overnight command again. It keeps what's finished and does `c2`, `c3`, drift and the Sakura matchup.

**Waiting on:** T02 for GPQA. The pilot's result isn't in the repo: check `results/logs/overnight.txt`.

## Jan 2, 2027, working around GPQA, no hardware

**Did:** GPQA access is stuck on a Hugging Face login, so I added `scripts/overnight.sh`. It runs everything that doesn't need GPQA: the pilot on MBPP and IFEval, then T10, T11, T12 and T12b. Every build now uses the same chat template (C16).

**Works / broke:** the whole script passes on tiny stand-in models, including a rerun after a forced failure. It also turned up a bug: `c3` would have gone over Sakura's file size because its chat template is longer. Fixed by leaving 64 KB of room.

**Not run yet:** any of it on the real model.

**Next:** in `tmux`, with `.venv` active: `systemctl --user stop pablo-swap pablo-tts; scripts/overnight.sh; systemctl --user start pablo-swap pablo-tts`. Then mark the pilot (T08).

**Waiting on:** T02. Once GPQA is in: `python eval/get_data.py`, `python calib/make_text.py --check`, then T07 again.

## Dec 31, 2026, T05 done, T06 partly done

**Did:** Smoke test on the full-size model and the official Q4. Downloaded MBPP and IFEval.

**Works / broke:** both print `Smoke test passed`, with thinking kept apart from answers. T06 stops at GPQA: `Dataset 'Idavidrein/gpqa' is a gated dataset on the Hub`. The Hugging Face account on Pablo hasn't been given access yet.

**Real numbers** (`results/logs/t05.log`, default context of 81,920, one question at a time):

| Build | Card memory in use | Speed |
|---|---|---|
| Full size | 20,480 MiB | 87 tokens/sec |
| Official Q4 | 14,696 MiB | 199 tokens/sec |

**Decided:** we can stop the other programs on the card when a job needs it: `systemctl --user stop pablo-swap pablo-tts`. Start them again after with `start`. Stopping only the process may let it reload mid-job.

**Next:** T02 step 1, accept the GPQA terms with the account logged in on Pablo. Then `python eval/get_data.py`, then T07.

**Waiting on:** T02. Check C16 before T07.

## Dec 31, 2026, T01 and T03 on Pablo

**Did:** Finished T01 (llama.cpp `b13810` with CUDA, three Python environments) and T03 (all models downloaded, IFM's current weights converted, Gate 1 check run). T03 didn't need T02, so I removed that from the task table.

**Works / broke:** `All checks passed` on the marking test. The first build stopped with `CUDA Toolkit not found`, because `nvcc` was a symlink outside the toolkit. Fix is in the T01 table. The converter also warns `Unknown RoPE type: default`. That's harmless: our file's RoPE settings match bartowski's.

**Real numbers:** `results/gate1.txt`: IFM's GGUF is `DIFFERENT TRAINING` (327 of 327 tensors, typical change 2.921%). Bartowski's is `SAME WEIGHTS`. File sizes are in `manifest.csv`. T03 took about 8 minutes.

**Decided:** Gate 1 passed, approved by the team. `SOURCE` stays as it is. Official Q4 and Sakura are "older weights". Bartowski's IQ4_XS and Q4_K_S are in T12.

**Next:** T05: `scripts/serve.sh models/source/k2-main-bf16.gguf`. T02 can happen any time.

**Waiting on:** nothing for T05. Check C16 (chat templates differ between files) before T07.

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
