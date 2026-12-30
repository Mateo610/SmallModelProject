# K2-Horizon-3.7B: Build Plan

**Goal:** a 4-bit K2-Horizon-3.7B that is no bigger than the official one, scores better, holds its own against Sakura, and runs on an 8 GB card.
**We ship:** one Hugging Face model, this repo, one LinkedIn post.

| | |
|---|---|
| **Day 1** | The day T01 runs on Pablo: ______ |
| **Publish** | Day 14 (Jan 12, 2027 if we start Dec 30) |
| **Now** | Phase 1: setup |
| **Next gate** | Gate 1: which weights do we build from? |

**M** = Matt, on Pablo. **P** = partner, on the Windows PC.

---

## How to use this plan

This file holds the goal, the rules and the gates. The day-to-day work lives in:

| File | For |
|---|---|
| [TASKS.md](TASKS.md) | What to do next, command by command |
| [QUESTIONS.md](QUESTIONS.md) | Open questions, concerns, and what isn't proven yet |
| [HANDOFF.md](HANDOFF.md) | What happened last session |
| [CLAUDE.md](CLAUDE.md) | How a Claude session picks up the work |

Pablo needs about 100 GB free. Stop other models on the 3090 before building or scoring.

---

## 1. The two machines

| | Pablo | Windows PC |
|---|---|---|
| Card | RTX 3090, 24 GB | RTX 3070 Ti, 8 GB |
| RAM | 64 GB | 32 GB |
| Runs | Original model, calibration, builds, drift, main scoring | Speed and memory tests, overflow scoring |
| llama.cpp | Built from source, `b13810` | Ready-made download, `b13810` |

**We run in tandem. We don't pool the cards.** The biggest file is 10.1 GB, so it already fits on the 3090. Pooling would send data over the network for every word and slow both machines down.

**How to split the work**
- P can also log in to Pablo over Tailscale to run scoring, so neither of us is a bottleneck.
- The original (10.1 GB) can't run fully on the 3070 Ti. All 4-bit builds can.
- **Overflow scoring:** if Pablo falls behind, the 3070 Ti takes GPQA runs 2 and 3 for the 4-bit builds.

**Before using overflow, prove the machines agree:**

- [ ] **P** Score `plain-q4` on IFEval on the 3070 Ti, saved as `plain-q4-win`
- [ ] **M** Compare it with Pablo's `plain-q4` IFEval score. Allow overflow only if they're within 2 points.

```powershell
# Windows: server in one window (use the llama-server.exe path that setup printed)
llama-server.exe -m models\ours\plain-q4.gguf -ngl all -fit off -c 20480 -np 2 -kvu
# scoring in another
.venv\Scripts\python.exe eval\run.py --build plain-q4-win --tests ifeval --machine win3070ti --concurrency 2
```

Copy finished files from `results\raw\` to the same folder on Pablo. They stay out of Git.

---

## 2. What counts as a win

Locked at Gate 2, before any full scoring run. No changes after we see scores.

| # | Check | Pass | Type |
|---|---|---|---|
| 1 | Size | No bigger than plain Q4_K_M (weights ≤ 2,999.44 MiB) | Must |
| 2 | Better than plain Q4 | Higher 3-test mean, and the 95% interval excludes zero | Must |
| 3 | No big regression | IFEval no more than 2 points below plain Q4 | Must |
| 4 | Runs on 8 GB | Full 8K context on the 3070 Ti with no memory errors | Must |
| 5 | Half the gap recovered | `(ours − Q4) / (original − Q4) ≥ 50%` | Target |
| 6 | **Match Sakura** | Same weights, no bigger than Sakura's file: our drift is no more than 10% above Sakura's. Lower is a bonus. | Main target |
| 7 | Speed | At least 90% of plain Q4 on the 3070 Ti | Target |
| 8 | Test scores against other people's builds | Report win, tie or loss | Report only |

**Drift** = how far a build's predictions move from the original (mean KL divergence). Lower is better.
**Plain Q4** = IFM's 4-bit recipe, applied to the weights we build from. If Gate 1 says "same", it's the same recipe as the official file.

**Why the Sakura matchup is separate:** Sakura was made from IFM's GGUF, which is probably the older model. `scripts/vs_sakura.sh` runs our method on those same weights at Sakura's file size, so only the method differs. Our entry, `sakura-size`, was chosen before seeing results. Our main release still uses the newest weights.

**If we miss, we publish anyway.** Real task scores for these builds are useful either way.

### Changes from the original spec

| Spec | Now | Why |
|---|---|---|
| GPQA + BBH + IFEval | GPQA + **MBPP** + IFEval | On the spec's mix, official Q5_K_M (62.2) beats the original (61.3). On ours the original leads at 78.8. |
| Must clearly beat the best existing build | Must clearly beat plain Q4, and match Sakura on drift | Drift can show small differences. Test scores can't: a real 1-point lead over Sakura shows up clearly only about 14% of the time. |
| 4K context, 8K stretch | 8K, 32K stretch | IFM recommends at least 32,768 output tokens. |
| Hand-made recipes | 2 automatic + 1 hand-made | llama.cpp can now pick each layer's precision to hit a size. |

- [ ] M agrees
- [ ] P agrees

---

## 3. What we're up against

**IFM's published scores**

| Build | Size | GPQA | MBPP | IFEval | Mean of 3 |
|---|---|---|---|---|---|
| Original | 10.1 GB | 68.6 | 84.2 | 83.7 | **78.8** |
| Official Q4_K_M | 3.16 GB | 58.5 | 77.6 | 80.4 | **72.2** |
| Half recovered | same | | | | **75.5** |

**Sakura's drift measurements**

| Build | Size | English | Generated text |
|---|---|---|---|
| Official Q4_K_M | 2.94 GiB | 0.0435 | 0.0678 |
| Stock IQ4_XS | 2.70 GiB | 0.0231 | 0.0320 |
| Sakura | 2.77 GiB | 0.0199 | 0.0283 |

Beating the official file on drift is easy, since a smaller stock file already does. **What nobody we found has published is real task scores for the small builds.** That's our contribution.

---

## 4. Schedule

| Days | Phase | Pablo | Windows PC | Ends with |
|---|---|---|---|---|
| 1–2 | 1. Setup | Download, convert, compare weights | Setup, first speed test | **Gate 1** |
| 2–3 | 2. Pilot | 40 questions per test | Check answers by hand | **Gate 2** |
| 4–8 | 3. Build | Daytime: build and measure drift | Speed-test each candidate | **Gate 4** |
| 4–8 | 4. Baselines | Nights: score existing builds | Overflow scoring | **Gate 3** |
| 9–11 | 5. Final scoring | Score our build and C0 | Overflow scoring | Results table |
| 12 | 6. 8 GB test | Idle | Full speed and memory test | Speed table |
| 13–14 | 7. Publish | Upload | Clean install test | **Gate 5** |

If we lose a day, everything slides by a day. The order doesn't change.

---

## 5. Phase 1: Setup (Days 1–2)

- [ ] **M** `scripts/setup_pablo.sh`
- [ ] **M** `scripts/download.sh`
- [ ] **M** Commit `manifest.csv` (sizes and SHA-256 of every file)
- [ ] **P** `scripts\setup_windows.ps1`
- [ ] **P** First `bench.py` run on the official Q4
- [ ] **Both** `python tests/test_marking.py` prints "All checks passed"

### Gate 1: which weights do we build from?

IFM retrained this model to stop runaway answers and made that the main version on **Oct 1**. The official GGUF files show no model uploads after about **Sept 22** (last checked from a Nov 15 copy of the page). **We expect them to be the older weights.** `download.sh` checks this for us.

| IFM's GGUF vs. current weights | Do this |
|---|---|
| **DIFFERENT TRAINING** (expected) | Keep `SOURCE` in `config.env` as it is. Our own `plain-q4` is the baseline. Show the official Q4 and Sakura as "older weights". |
| **SAME WEIGHTS** | Nothing changes, and the official Q4 and Sakura become direct comparisons. |

If bartowski's file says SAME WEIGHTS, his builds are direct competitors. **Measure drift only for builds that match our source weights.**

- [ ] Gate 1 passed. IFM: ______ bartowski: ______

---

## 6. Phase 2: Pilot (Days 2–3)

| Test | Questions | Runs | Measures |
|---|---|---|---|
| GPQA-Diamond | 198 | 3 | Hard science |
| MBPP | 500 | 1 | Python coding |
| IFEval (strict, per prompt) | 541 | 1 | Following instructions |

We use our own small runner instead of `lm-eval`. Its default limits cut this model off mid-thought, and it doesn't save whether an answer was cut off. We still use its official IFEval checker.

- [ ] **M** `python eval/get_data.py`
- [ ] **M** Pilot the original and the official Q4:

```bash
PILOT=1 scripts/score_build.sh original=models/source/k2-main-bf16.gguf official-q4=models/ifm/K2-Horizon-4B-Q4_K_M.gguf
```

- [ ] **M** Mark it (MBPP runs model-written code, so it runs in a Docker container with no network):

```bash
python eval/mark.py --pilot && bash eval/mark_mbpp.sh --pilot && python eval/mark.py --pilot
python eval/health.py --pilot
```

- [ ] **P** Read 10 answers per test and check they were marked correctly

### Gate 2: is the test usable?

| Check | Pass | If not |
|---|---|---|
| Readable answers | ≥ 95% per test | Fix `eval/questions.py`, rerun |
| Cut-off answers | ≤ 5% per test | Raise `max_tokens` in `eval/settings.json` to 24,576, rerun |
| Total scoring time | ≤ 72 GPU hours | Use overflow, then the cut list |

**Our guess before the pilot:** 8 runs × 8M tokens = 44 hours at 400 tokens/sec, or 71 at 250.
**Cut list, in order:** Sakura, official Q4, `original-again` (GPQA only), GPQA from 3 runs to 2.

- [ ] Gate 2 passed. Tokens/sec: ______ Total hours: ______
- [ ] `eval/settings.json` and section 2 are now locked

---

## 7. Phase 3: Build (Days 4–8, daytime)

- [ ] **M** Make the calibration text from the original model's own answers:

```bash
scripts/serve.sh models/source/k2-main-bf16.gguf --special    # window 1
python calib/make_text.py                                     # window 2
```

It uses GSM8K, HumanEval and Dolly prompts, and drops any that overlap with our three tests.

- [ ] **M** Stop the server, then build everything: `scripts/build_candidates.sh`

| | Build | How | Weights |
|---|---|---|---|
| | `plain-q4` | IFM's recipe. Sets the size limit. | 2,999.44 MiB |
| C0 | Control | Same recipe + importance matrix | 2,999.44 MiB |
| C1 | Auto, estimated | llama.cpp picks precision from the weights | At the limit |
| C2 | Auto, measured | llama.cpp damages one tensor at a time and measures the harm | At the limit |
| C3 | Hand-made | Embeddings at 3-bit, attention at 5- and 6-bit | 2,997.98 MiB |

**C0 matters most.** If nothing beats it, the importance matrix did the work, and we say so.

- [ ] **M** Measure drift (needs about 13 GB of disk):

```bash
scripts/drift.sh models/ours/plain-q4.gguf models/ours/c[0-3].gguf
# bartowski's builds too, but only if Gate 1 says his weights match ours
scripts/drift.sh models/bartowski/K2-Horizon-3.7B-IQ4_XS.gguf models/bartowski/K2-Horizon-3.7B-Q4_K_S.gguf
```

- [ ] **P** Speed-test each candidate on the 3070 Ti
- [ ] Optional: one more round of recipes, before Day 8 only

### Gate 4: pick one

1. Lowest mean drift in `results/drift/table.md`, at or under the size limit.
2. If two are within each other's ± range, take the faster one on the 3070 Ti.
3. **Never pick using test scores.**

- [ ] Gate 4 passed. Winner: ______ SHA-256: ______

---

## 8. Phase 4: Baselines (Days 4–8, overnight)

`scripts/score_build.sh` runs the whole list unattended (T14 in `TASKS.md`). It's safe to stop and restart.

| Order | Build name | Model | Why | Done |
|---|---|---|---|---|
| 1 | `original` | Our source file | The ceiling | [ ] |
| 2 | `plain-q4` | `models/ours/plain-q4.gguf` | The baseline | [ ] |
| 3 | `original-again` | Same as 1, with different random seeds | Our noise level | [ ] |
| 4 | `bartowski` | IQ4_XS or Q4_K_S, whichever drifts less | Best community build | [ ] |
| 5 | `official-q4` | IFM's Q4_K_M | What people download today | [ ] |
| 6 | `sakura` | Sakura 2.77 GiB | Closest rival | [ ] |

`plain-q4` needs `build_candidates.sh` to finish first.

```bash
python eval/mark.py && bash eval/mark_mbpp.sh && python eval/mark.py
python eval/score.py                         # everything vs. plain-q4
python eval/score.py --baseline original     # original-again row = noise
```

### Gate 3: is there a real gap?

| `original` vs. `plain-q4` | Do this |
|---|---|
| "Better" | Carry on |
| "Tie" | Drop check 5. Lead with drift, size and speed, and say the gap didn't show up in our tests. |

- [ ] Gate 3 passed. Gap: ______ Noise: ______

---

## 9. Phase 5: Final scoring (Days 9–11)

- [ ] **M** Score the winner as `ours`
- [ ] **M** Score `c0`, unless it won
- [ ] **P** Run the marking and scoring from a fresh clone and get the same table
- [ ] **Both** Paste the `score.py` table here

| Build | GPQA | MBPP | IFEval | **Mean** | vs. plain Q4 | Verdict | Gap recovered |
|---|---|---|---|---|---|---|---|
| original | | | | | | | |
| original-again | | | | | | | |
| **ours** | | | | | | | |
| c0 | | | | | | | |
| bartowski | | | | | | | |
| sakura | | | | | | | |
| official-q4 | | | | | | | |
| plain-q4 | | | | | | | |

**How sure can we be?** Simulated, using assumed variation between questions:

| True result | Chance we show it clearly |
|---|---|
| Whole gap recovered | Over 99% |
| Half the gap recovered | About 82% |
| 2 points better than Sakura | About 41% |
| 1 point better than Sakura | About 14% |

---

## 10. Phase 6: 8 GB test (Day 12)

- [ ] **P** Close games and browsers, then run each line for `plain-q4` and our build:

```powershell
$s = (Get-ChildItem tools\llama -Recurse -Filter llama-server.exe)[0].FullName
.venv\Scripts\python.exe eval\bench.py --server $s --model models\ours\plain-q4.gguf --ctx 8192 --machine win3070ti
.venv\Scripts\python.exe eval\bench.py --server $s --model models\ours\plain-q4.gguf --ctx 32768 --compress-kv --machine win3070ti
```

| Context | Model + working memory (estimate) |
|---|---|
| 8K | About 4.6 GiB |
| 16K | About 5.7 GiB |
| 32K, compressed | About 5.8 GiB |

| Build | Peak memory, 8K | Prompt speed | Writing speed | First word | 32K works? |
|---|---|---|---|---|---|
| plain-q4 | | | | | |
| **ours** | | | | | |

---

## 11. Phase 7: Publish (Days 13–14)

- [ ] **M** Hugging Face: model, exact size, results table, one tested command, Apache 2.0 credit to IFM
- [ ] **P** GitHub: README results, `results/scores/`, `manifest.csv`, drift table, build logs
- [ ] **M** LinkedIn: one table, three sentences
- [ ] **P** Download the published model on the Windows PC and run it from scratch

| If this happened | We can say |
|---|---|
| Checks 1–4 pass | "Same size as standard 4-bit, better scores, runs on 8 GB" |
| Check 5 too | "Recovers X% of the quality lost at 4-bit" |
| Check 6 passes | "Matches Sakura, the best small build we found, at the same size" |
| Our drift is clearly lower than Sakura's | "Closer to the original than Sakura at the same size" |
| C0 is as good as ours | "Most of the gain comes from one added step" |
| Check 2 fails | "We tested N builds. Here's what 4-bit really costs." |

> **Post draft:** Shrinking K2-Horizon-3.7B to 4-bit cost it __ points in our tests. We rebuilt it at the same size and got __ of them back. It runs on an 8 GB graphics card.
> [table: original / standard 4-bit / ours]
> Model, recipe and every score: [link]

### Gate 5: ready to post?

- [ ] Every number traces to a file in this repo
- [ ] Ties and losses are in the table
- [ ] No GPQA questions or answers anywhere public
- [ ] Clean install works
- [ ] We both approve

---

### What makes this a strong project to show

| What people will look for | Where it lives |
|---|---|
| A real problem with a number on it | README, first table |
| A fair test, with the rules set before the results | Section 2 and the decision log |
| Results next to the best existing work | The Sakura matchup |
| Anyone can repeat it | Scripts, pinned versions, `manifest.csv` |
| Honest limits | Ties and losses stay in the table |
| Who did what | The decision log and Git history. Commit under your own name. |

Each of us should own at least one part we can explain in an interview without notes. Suggested: M owns building and drift, P owns testing and the 8 GB results.

---

## 12. Risks

| Risk | Chance | Plan |
|---|---|---|
| Official GGUF is the older model | High | Already the default path |
| Tie with bartowski or Sakura | High | Lead with the plain Q4 comparison |
| C0 matches our custom builds | Medium | Report it as the finding |
| Scoring runs long | Medium | Overflow to the 3070 Ti, then the cut list |
| Someone posts task scores first | Low to medium | Check Hugging Face at Gates 1, 4 and 5 |

## 13. Rules

1. Same prompts, settings and llama.cpp version for every build.
2. Test questions never touch calibration or picking a build.
3. Push straight to `main`. Pull first, and run `python tests/test_marking.py` before you push.
4. Changing section 2 needs both of us.
5. Log every decision below on the day it's made.

## 14. Decision log

| Date | Decision | Why | Who |
|---|---|---|---|
| Dec 29 | Option B: quantize K2-Horizon-3.7B | Known gap to close | Both |
| Dec 29 | Tandem, not pooled | Everything fits on Pablo | Proposed |
| Dec 29 | MBPP replaces BBH | BBH scores look unreliable | Proposed |
| Dec 29 | Push to `main`, no pull requests | Two people, faster | M |
| Dec 30 | Matching Sakura at the same size counts as a win | Strong, realistic goal | Both |
| | Gate 1 result: | | |

## 15. Files

| File | Does |
|---|---|
| `config.env` | Version, source model, drift length |
| `scripts/setup_pablo.sh`, `setup_windows.ps1` | One-time setup |
| `scripts/download.sh` | Models + Gate 1 check |
| `scripts/build_candidates.sh` | Matrix, plain Q4, C0–C3 |
| `scripts/drift.sh` | Drift table |
| `scripts/vs_sakura.sh` | Same weights, same size, us against Sakura |
| `scripts/serve.sh`, `score_build.sh` | Scoring server, unattended scoring |
| `scripts/status.py`, `eval/smoke.py` | Where we are, is the server giving usable answers |
| `calib/make_text.py` | Calibration and held-out text |
| `eval/get_data.py`, `run.py`, `mark.py`, `mark_mbpp.sh` | Get, ask and mark the tests |
| `eval/health.py`, `score.py` | Gate 2 check, final table |
| `eval/bench.py` | Speed and memory |

## Sources

[IFM model](https://huggingface.co/IFM/K2-Horizon-3.7B) · [change history](https://huggingface.co/IFM/K2-Horizon-3.7B/commits/main) · [official GGUFs](https://huggingface.co/IFM/K2-Horizon-3.7B-GGUF) · [Sakura](https://huggingface.co/webmp3/Sakura-K2-Horizon-3.7B-GGUF) · [bartowski](https://huggingface.co/bartowski/K2-Horizon-3.7B-GGUF) · [llama.cpp b13810](https://github.com/ggml-org/llama.cpp/releases/tag/b13810)
