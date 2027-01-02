# Tasks

Work top to bottom. `python scripts/status.py` shows what's really finished on each machine.

**No task belongs to anyone.** Whoever has time takes the next open one.
**Boxes:** `[ ]` open, `[~]` in progress, `[x]` done. If you stop partway, leave it at `[~]` and write where you got to in `HANDOFF.md`.
**Times** are guesses until we've run each step once. Replace them with real ones.
**Where:** 🐧 Pablo, 💻 any computer, no graphics card needed.

## Overview

| | Task | Where | Needs | Hands-on | Runs for |
|---|---|---|---|---|---|
| [x] | **T01** Set up Pablo | 🐧 | | 15 min | 30 min |
| [ ] | **T02** Get GPQA access | 💻 | | 5 min | |
| [x] | **T03** Download models, run Gate 1 check | 🐧 | T01 | 5 min | 8 min |
| [x] | **T05** Smoke test the real model | 🐧 | T03 | 10 min | 1 min |
| [x] | 🚦 **Gate 1:** which weights? | 💻 | T03 | 10 min | |
| [~] | **T06** Download the tests | 🐧 | T02 | 2 min | 5 min |
| [~] | **T07** Run the pilot | 🐧 | T05, T06 | 5 min | 1–2 hr |
| [~] | **T08** Mark the pilot | 🐧 | T07 | 5 min | 5 min |
| [ ] | **T09** Check 30 answers by hand | 💻 | T08 | 45 min | |
| | 🚦 **Gate 2:** is the test usable? | 💻 | T09 | 15 min | |
| [x] | **T10** Make calibration text | 🐧 | T06, Gate 1 | 5 min | 1 hr |
| [x] | **T11** Build the candidates | 🐧 | T10 | 5 min | 2–5 hr |
| [x] | **T12** Measure drift | 🐧 | T11 | 5 min | 1 hr |
| [x] | **T12b** Sakura matchup | 🐧 | T11 | 5 min | 2–4 hr |
| [x] | **T12c** Loop check | 🐧 | T12 | 10 min | 1–2 hr |
| [x] | **T13** Speed-test candidates | 🐧 | T11 | 5 min | 15 min |
| | 🚦 **Gate 4:** pick our build | 💻 | T12, T12c, T13 | 15 min | |
| [ ] | **T14** Score the baselines | 🐧 | Gate 2, T11 | 5 min | 2–3 nights |
| | 🚦 **Gate 3:** is there a real gap? | 💻 | T14 | 15 min | |
| [ ] | **T16** Score our build and C0 | 🐧 | Gates 3, 4 | 5 min | 1 night |
| [ ] | **T17** Recompute the results separately | 💻 | T16 | 30 min | |
| [ ] | **T18** Memory and speed test | 🐧 | Gate 4 | 5 min | 30 min |
| [ ] | **T19** Write the Hugging Face page | 💻 | T17, T18 | 1 hr | |
| [ ] | **T20** Put results in the repo | 💻 | T17, T18 | 45 min | |
| [ ] | **T21** Write the LinkedIn post | 💻 | T17 | 30 min | |
| [ ] | **T22** Clean install test | 💻 | T19 | 20 min | |
| [ ] | **T23** Optional: one run on a real 8 GB card | 8 GB PC | T19 | 30 min | 10 min |
| | 🚦 **Gate 5:** ready to post? | 💻 | All | 15 min | |

T04 and T15 were dropped with the Windows PC. Gate 4 can come before Gate 3. Building happens by day and scoring by night.

**No GPQA yet? Run this.** It does everything that doesn't need GPQA: T07 on MBPP and IFEval, then T10, T11, T12 and T12b. It takes roughly 7–12 hours. If one step fails, the steps that don't depend on it still run.
```bash
systemctl --user stop pablo-swap pablo-tts; scripts/overnight.sh; systemctl --user start pablo-swap pablo-tts
```
The last lines say `ok` or `FAILED` for each step. They're also saved in `results/logs/overnight.txt`. Safe to rerun: finished work is kept.

**Can happen at the same time:** T09 while Pablo builds. Drafts of T19 and T21 any time, with blanks for numbers.

---

## Setup

### T01 Set up Pablo 🐧
**First, make one shared folder.** This needs `sudo`. Pick a spot on the big drive with 150 GB free.
```bash
sudo groupadd -f k2
sudo usermod -aG k2 FIRST_USERNAME; sudo usermod -aG k2 SECOND_USERNAME     # then both log out and back in
sudo install -d -g k2 -m 2775 /srv/k2
```
**Each of us, once, from our own account:**
```bash
echo 'umask 002' >> ~/.bashrc && source ~/.bashrc                  # so you can both edit the files
git config --global --add safe.directory /srv/k2/SmallModelProject
git config --global user.name "Your Name"; git config --global user.email "your GitHub email"
```
**Then whoever is driving sets up the project:**
```bash
cd /srv/k2 && git clone -c core.sharedRepository=group https://github.com/Mateo610/SmallModelProject && cd SmallModelProject
nvidia-smi                      # is anything else using the card?
tmux new -s k2
scripts/setup_pablo.sh
source .venv/bin/activate       # needed in every new terminal
python tests/test_marking.py
```
**Done when:** setup prints `Done` and the test prints `All checks passed`.

| If | Then |
|---|---|
| `Missing: nvcc` | It may just not be on your `PATH`: try `/usr/local/cuda/bin`. Otherwise install the CUDA toolkit, which needs `sudo`. |
| `CUDA Toolkit not found`, but `nvcc` is installed | `nvcc` is probably a symlink outside the toolkit, such as in `~/.local/bin`. Run `PATH=/usr/local/cuda/bin:$PATH cmake --fresh -S llama.cpp -B llama.cpp/build -DGGML_CUDA=ON`, then setup again with the same `PATH`. |
| `Permission denied` in the shared folder | Log out and back in, then check that `id` lists `k2` |
| Can't push to GitHub | Log in on Pablo with your own GitHub account: `gh auth login`, or a personal access token |
| Docker warning | Add your user to the `docker` group, then log out and in. Needed by T08. |
| Build runs out of memory | `cmake --build llama.cpp/build -j 4` with the same targets |
| Disk warning | Free up space before T03. The project needs about 150 GB. |

### T02 Get GPQA access 💻
1. Accept the terms at https://huggingface.co/datasets/Idavidrein/gpqa. A person has to do this.
2. On Pablo: `hf auth login`. The person pastes the token. It never goes in chat, a file or Git.

**Done when:** `hf auth whoami` shows the right account.

### T03 Download models and run the Gate 1 check 🐧
```bash
scripts/download.sh
git add manifest.csv results/gate1.txt && git commit -m "Gate 1 check" && git pull --rebase && git push
```
**Done when:** `results/gate1.txt` has two lines.

| If | Then |
|---|---|
| Download stops | Run it again. It picks up where it left off. |
| Converter doesn't know the model | Check that `llama.cpp` is at the version in `config.env` |
| A file name isn't found | The publisher renamed it. Look at the repo's file list and fix `download.sh`. |

### T05 Smoke test the real model 🐧
The first time anything touches the real weights. **Don't skip it.**
```bash
scripts/serve.sh models/source/k2-main-bf16.gguf     # window 1
python eval/smoke.py                                 # window 2
nvidia-smi                                           # note the memory used
```
Repeat with `models/ifm/K2-Horizon-4B-Q4_K_M.gguf`.

**Done when:** both print `Smoke test passed`. Write the speed and memory in `HANDOFF.md`.

| If | Then |
|---|---|
| Out of memory | `CTX=65536 scripts/serve.sh ...`. Use the same value for every build. Log it as a decision. |
| "No separate thinking" | Stop. IFEval scores would be wrong. Check the llama.cpp version first. |
| Gibberish | The conversion is suspect. Try IFM's own BF16 file. If that works, the converter is the problem. |

### 🚦 Gate 1: which weights do we build from?

| `results/gate1.txt`, IFM line | Do this |
|---|---|
| `DIFFERENT TRAINING` (expected) | Leave `SOURCE` alone. Show the official Q4 and Sakura as "older weights". |
| `SAME WEIGHTS` | Leave `SOURCE` alone. The official Q4 and Sakura are direct rivals, so add them to T12. T12b still runs. |
| `DIFFERENT LAYOUT` | We can't tell yet. Compare the tensor names and formats before deciding. |

Bartowski's line decides whether his builds go in T12: only if it says `SAME WEIGHTS`.

---

## Pilot

### T06 Download the tests 🐧
```bash
python eval/get_data.py
```
**Done when:** it prints 500, 541 and 198 questions with no "check this".
**If GPQA fails:** T02 isn't finished for the account logged in on Pablo. Carry on with `scripts/overnight.sh` (see the top).
**If T10 ran before GPQA arrived:** run `python calib/make_text.py --check` once you have it. If it finds an overlap, delete `calib/*.txt` and `models/ours/`, then redo T10 to T12.

### T07 Run the pilot 🐧
```bash
PILOT=1 scripts/score_build.sh original=models/source/k2-main-bf16.gguf official-q4=models/ifm/K2-Horizon-4B-Q4_K_M.gguf
```
**Done when:** it prints `All done.`
**Started without GPQA?** Run the same command once GPQA is downloaded. It keeps the finished answers and adds only GPQA.

### T08 Mark the pilot 🐧
```bash
python eval/mark.py --pilot && bash eval/mark_mbpp.sh --pilot && python eval/mark.py --pilot
python eval/health.py --pilot
```
**Done when:** there's a table with a yes or no on every row. Paste it into `HANDOFF.md`.

### T09 Check 30 answers by hand 💻
Pick 10 per test from `results/pilot/original/`, a mix of right and wrong. For each one, did the marker get it right?

No GPQA yet? Do the 20 from MBPP and IFEval now and the last 10 later.

**Done when:** all 30 are checked. **Any marking mistake must be fixed before Gate 2.** Don't paste GPQA text into the repo.

### 🚦 Gate 2: is the test usable?

| Check | Pass | If not |
|---|---|---|
| Readable answers | 95% or more per test | Fix `eval/questions.py`, delete the pilot folders, redo T07 |
| Cut-off answers | 5% or fewer per test | Raised to 24,576 on Jan 2. MBPP still fails, see Q11 |
| Total time | 72 hours or less | Use the cut list in `PLAN.md` |

**After this gate, the settings, prompts and win rules are locked.**

---

## Build

### T10 Make calibration text 🐧
```bash
scripts/serve.sh models/source/k2-main-bf16.gguf --special    # window 1
python calib/make_text.py                                     # window 2
```
**Done when:** `calib/calib.txt` exists, and each type reports at least 18,500 held-out tokens. Stop the server, then commit `calib/prompts.json`.
**If there are too few tokens:** run it again with `--heldout 40` (the most the code prompts allow).

### T11 Build the candidates 🐧
```bash
scripts/build_candidates.sh
```
**Done when:** the last lines list `plain-q4` and `c0` to `c4`, with none of them above `plain-q4` in MiB. Commit `manifest.csv` and `results/build/`.

| If | Then |
|---|---|
| It stops partway | Run it again. Finished builds are kept. |
| c2 or c3 runs out of GPU memory | `AR_ARGS="--batch-size 2" scripts/build_candidates.sh` |
| c2 or c3 fails another way | `ONLY="c0 c1 c4" scripts/build_candidates.sh` and carry on. Paste the log into `HANDOFF.md`. |
| The matrix step is very slow | `PROBE_CHUNKS=2 scripts/build_candidates.sh`. Log it as a decision. |

**Worth one more try if c3 wins:** `rm models/ours/c3.gguf`, then `AR_ARGS="--iters 1000 --nsamples 256" ONLY=c3 scripts/build_candidates.sh`. More steps take longer but may round better. This is our one extra recipe round.

### T12 Measure drift 🐧
```bash
scripts/drift.sh models/ours/plain-q4.gguf models/ours/c[0-4].gguf
# Gate 1 said SAME WEIGHTS for bartowski, so his builds are in:
scripts/drift.sh models/bartowski/K2-Horizon-3.7B-IQ4_XS.gguf models/bartowski/K2-Horizon-3.7B-Q4_K_S.gguf
```
**Done when:** `results/drift/table.md` lists every build. Commit it.
**Sanity check:** `plain-q4` should be the worst or close to it. If a custom build is far worse, something broke in T11.

### T12b Sakura matchup 🐧
```bash
scripts/vs_sakura.sh
```
Rebuilds the weights Sakura started from, checks that they're identical, builds our versions no bigger than Sakura's file, and measures them all.

**Done when:** `results/drift_sakura/table.md` lists Sakura, `c1`, `c3` and `c4`. Commit it.

| `c3` drift compared with Sakura's | Result |
|---|---|
| Lower by more than both ± values added together | Beat it. Bonus. |
| No more than 10% higher | Matched it. **That's our win.** |
| More than 10% higher | Missed. Report it, then use the one extra recipe round to improve. |

`c3` is our entry. Don't switch to another because it scored better. Report all of them.

**Optional, only if Pablo has spare time:** `DEEP=1 scripts/score_build.sh sakura=... sakura-c3=models/vs_sakura/c3.gguf` runs 4,113 questions per build instead of 1,635. In our simulation, that raises the chance of proving a real 2-point lead from about 43% to 76%.

### T12c Loop check 🐧
For the original and the best two candidates, one at a time:
```bash
scripts/serve.sh models/ours/c3.gguf               # window 1
python eval/loopcheck.py --build c3                # window 2
```
**Done when:** the table lists all three. Commit `results/loopcheck/`.
**Fail:** a candidate's cut-off rate is more than 2 points above the original's. Take the next best one instead.

### T13 Speed-test the candidates 🐧
With nothing else on the 3090:
```bash
for b in plain-q4 c0 c1 c2 c3 c4; do python eval/bench.py --model models/ours/$b.gguf --ctx 8192 --machine pablo; done
```
**Done when:** each build has a file in `results/bench/` with `"fits_8gb": true`. Commit them.

### 🚦 Gate 4: pick our build
Lowest mean drift at or under the size limit that also passes the loop check. If two are within each other's ± range, take the faster one. Then:
```bash
cp models/ours/WINNER.gguf models/ours/ours.gguf && python scripts/manifest.py
```
Log the winner and its SHA-256 in `PLAN.md` section 14.

---

## Scoring

### T14 Score the baselines 🐧
Start it in `tmux` and leave it running. The most important builds go first.
```bash
scripts/score_build.sh \
  original=models/source/k2-main-bf16.gguf \
  plain-q4=models/ours/plain-q4.gguf \
  original-again=models/source/k2-main-bf16.gguf \
  bartowski=models/bartowski/K2-Horizon-3.7B-Q4_K_S.gguf \
  official-q4=models/ifm/K2-Horizon-4B-Q4_K_M.gguf \
  sakura=models/sakura/Sakura-K2-Horizon-3.7B-2.77GiB.gguf
```
We use bartowski's Q4_K_S because it drifted less than his IQ4_XS in T12.

**Need the card during the day?** Press Ctrl+C. Run the same command later to carry on.
**Every morning:** copy `results/raw/` to a second machine. It isn't in Git.
**Done when:** it prints `All done.` Then mark and score:
```bash
python eval/mark.py && bash eval/mark_mbpp.sh && python eval/mark.py
python eval/health.py
python eval/score.py
python eval/score.py --baseline original
```

### 🚦 Gate 3: is there a real gap?
Look at `original` in the first table.
- **Better:** carry on.
- **Tie:** drop win check 5. Lead with drift, size and speed, and say the gap didn't show up in our tests.

### T16 Score our build and C0 🐧
```bash
scripts/score_build.sh ours=models/ours/ours.gguf c0=models/ours/c0.gguf
```
If C0 won Gate 4, score `ours` only. Then mark and score as in T14.

**Done when:** the final table is in `PLAN.md` section 9.

### T17 Recompute the results separately 💻
Pull `results/scores/` into a fresh clone, run `python eval/score.py`, and compare. Best done by whichever of us didn't run T16, if there's time.

**Done when:** both tables match exactly.

### T18 Memory and speed test 🐧
Commands are in `PLAN.md` section 10.

**Done when:** the table there is filled in from the files in `results/bench/`.

---

## Publish

### T19 Write the Hugging Face page 💻
Short, with the data first: one results table, one speed table, one command that works, credit to IFM under Apache 2.0. Upload as **private** until Gate 5.

### T20 Put results in the repo 💻
README results table, `results/scores/`, drift table, build logs. Search for GPQA text before pushing.

### T21 Write the LinkedIn post 💻
One table, three sentences. Use only claims allowed by `PLAN.md` section 11.

### T22 Clean install test 💻
In a new folder, follow the Hugging Face page exactly as a stranger would.

**Done when:** the model answers a question using only what's on that page.

### T23 Optional: one run on a real 8 GB card
Worth 30 minutes near the end. It turns "uses X GB" into "tested on an 8 GB card". On a Windows PC with an 8 GB card:
```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_windows.ps1
```
Then run the command it prints, with our finished model in place of the official one.

### 🚦 Gate 5: ready to post?
Checklist in `PLAN.md` section 11. Once the team says go, make the model public and post.
