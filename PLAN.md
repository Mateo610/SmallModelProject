# K2-Horizon-3.7B: Build Plan

**Goal:** a 4-bit K2-Horizon-3.7B that is no bigger than the official one, scores better, holds its own against Sakura, and is small enough for an 8 GB card.
**We ship:** one Hugging Face model, this repo, one LinkedIn post.

| | |
|---|---|
| **Day 1** | The day T01 runs on Pablo: Dec 31, 2026 |
| **Publish** | Day 14: Jan 13, 2027 |
| **Now** | Phase 1: setup |
| **Next gate** | Gate 2: is the test usable? |

**We work as one.** Nobody has a set role. Whoever has time drives, picking up at the next open task.

---

## How to use this plan

This file holds the goal, the rules and the gates. The day-to-day work lives in:

| File | For |
|---|---|
| [TASKS.md](TASKS.md) | What to do next, command by command |
| [QUESTIONS.md](QUESTIONS.md) | Open questions, concerns, and what isn't proven yet |
| [HANDOFF.md](HANDOFF.md) | What happened last session |
| [CLAUDE.md](CLAUDE.md) | How a Claude session picks up the work |

Pablo needs about 150 GB of free disk space. Stop other models on the 3090 before building or scoring.

---

## 1. Where the work runs

**Everything runs on Pablo** (RTX 3090 with 24 GB, 64 GB RAM, llama.cpp `b13810`). We both log in to it.

- **One shared folder.** Two copies would mean two sets of 45 GB downloads and two sets of results. Setup is in T01.
- **One job on the 3090 at a time.** Check `nvidia-smi`, and note long jobs in `HANDOFF.md` before starting them.
- **Commit from your own GitHub account,** even though the server is shared.

**What this means for "runs on 8 GB":** we measure how much GPU memory our build uses on the 3090. That supports "uses X GB". We can only say "tested on an 8 GB card" if we run the optional check (T23).

---

## 2. What counts as a win

Locked at Gate 2, before any full scoring run. No changes after we see scores.

| # | Check | Pass | Type |
|---|---|---|---|
| 1 | Size | No bigger than plain Q4_K_M (weights ≤ 2,999.44 MiB) | Must |
| 2 | Better than plain Q4 | Higher 3-test mean, and the 95% interval excludes zero | Must |
| 3 | No big regression | IFEval no more than 2 points below plain Q4 | Must |
| 4 | Fits in 8 GB | Adds no more than 7,000 MiB on the 3090 with a full 8K context | Must |
| 5 | Half the gap recovered | `(ours − Q4) / (original − Q4) ≥ 50%` | Target |
| 6 | **Match Sakura** | Same weights, no bigger than Sakura's file: our drift is no more than 10% above Sakura's. Lower is a bonus. | Main target |
| 7 | Better than the easy fix | Lower drift than C0, the standard recipe plus an importance matrix | Target |
| 8 | No rambling | Cut-off rate no more than 2 points above the original, in the loop check and the final tests | Must |
| 9 | Speed | At least 90% of plain Q4 on the 3090 | Target |
| 10 | Test scores against other people's builds | Report win, tie or loss | Report only |

**Drift** = how far a build's predictions move from the original (mean KL divergence). Lower is better.
**Plain Q4** = IFM's 4-bit recipe, applied to the weights we build from. If Gate 1 says "same", it's the same recipe as the official file.

**Why the Sakura matchup is separate:** Sakura was made from IFM's GGUF, which is probably the older model. `scripts/vs_sakura.sh` runs our method on those same weights at Sakura's file size, so only the method differs. Our entry, C3 (our layout plus learned rounding), was chosen before seeing results. Our main release still uses the newest weights.

**If we miss, we publish anyway.** Real task scores for these builds are useful either way.

### Changes from the original spec

| Spec | Now | Why |
|---|---|---|
| GPQA + BBH + IFEval | GPQA + **MBPP** + IFEval | On the spec's mix, official Q5_K_M (62.2) beats the original (61.3). On ours the original leads at 78.8. |
| Must clearly beat the best existing build | Must clearly beat plain Q4, and match Sakura on drift | Drift can show small differences. Test scores can't: a real 1-point lead over Sakura shows up clearly only about 14% of the time. |
| 4K context, 8K stretch | 8K, 32K stretch | IFM recommends at least 32,768 output tokens. |
| Hand-made recipes | Automatic layout + learned rounding | They fix two different problems, and they added up in our toy test. |

- [x] Approved Dec 30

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

| Days | Phase | What happens | Ends with |
|---|---|---|---|
| 1–2 | 1. Setup | Download, convert, compare weights | **Gate 1** |
| 2–3 | 2. Pilot | 40 questions per test, check answers by hand | **Gate 2** |
| 4–8 | 3. Build | Daytime: build, measure drift, test speed | **Gate 4** |
| 4–8 | 4. Baselines | Nights: score existing builds | **Gate 3** |
| 9–11 | 5. Final scoring | Score our build and C0 | Results table |
| 12 | 6. Memory and speed | Full test of the final build | Speed table |
| 13–14 | 7. Publish | Upload, clean install test | **Gate 5** |

If we lose a day, everything slides by a day. The order doesn't change.

---

## 5. Phase 1: Setup (Days 1–2)

- [ ] `scripts/setup_pablo.sh`
- [ ] `scripts/download.sh`
- [ ] Commit `manifest.csv` (sizes and SHA-256 of every file)
- [ ] Both of us can commit and push from the shared folder
- [ ] `python tests/test_marking.py` prints "All checks passed"

### Gate 1: which weights do we build from?

IFM retrained this model to stop runaway answers and made that the main version on **Oct 1**. The official GGUF files show no model uploads after about **Sept 22** (last checked from a Nov 15 copy of the page). **We expect them to be the older weights.** `download.sh` checks this for us.

| IFM's GGUF vs. current weights | Do this |
|---|---|
| **DIFFERENT TRAINING** (expected) | Keep `SOURCE` in `config.env` as it is. Our own `plain-q4` is the baseline. Show the official Q4 and Sakura as "older weights". |
| **SAME WEIGHTS** | Nothing changes, and the official Q4 and Sakura become direct comparisons. |

If bartowski's file says SAME WEIGHTS, his builds are direct competitors. **Measure drift only for builds that match our source weights.**

- [x] Gate 1 passed. IFM: DIFFERENT TRAINING. bartowski: SAME WEIGHTS

---

## 6. Phase 2: Pilot (Days 2–3)

| Test | Questions | Runs | Measures |
|---|---|---|---|
| GPQA-Diamond | 198 | 3 | Hard science |
| MBPP | 500 | 1 | Python coding |
| IFEval (strict, per prompt) | 541 | 1 | Following instructions |

We use our own small runner instead of `lm-eval`. Its default limits cut this model off mid-thought, and it doesn't save whether an answer was cut off. We still use its official IFEval checker.

- [ ] `python eval/get_data.py`
- [ ] Pilot the original and the official Q4:

```bash
PILOT=1 scripts/score_build.sh original=models/source/k2-main-bf16.gguf official-q4=models/ifm/K2-Horizon-4B-Q4_K_M.gguf
```

- [ ] Mark it (MBPP runs model-written code, so it runs in a Docker container with no network):

```bash
python eval/mark.py --pilot && bash eval/mark_mbpp.sh --pilot && python eval/mark.py --pilot
python eval/health.py --pilot
```

- [ ] Read 10 answers per test and check they were marked correctly

### Gate 2: is the test usable?

| Check | Pass | If not |
|---|---|---|
| Readable answers | ≥ 95% per test | Fix `eval/questions.py`, rerun |
| Cut-off answers | ≤ 5% per test | Raise `max_tokens` in `eval/settings.json` to 24,576, rerun |
| Total scoring time | ≤ 72 GPU hours | Use the cut list below |

**Our guess before the pilot:** 8 runs × 8M tokens = 44 hours at 400 tokens/sec, or 71 at 250.
**Cut list, in order:** Sakura, official Q4, `original-again` (GPQA only), GPQA from 3 runs to 2.

- [ ] Gate 2 passed. Tokens/sec: ______ Total hours: ______
- [ ] `eval/settings.json` and section 2 are now locked

---

## 7. Phase 3: Build (Days 4–8, daytime)

- [ ] Make the calibration text from the original model's own answers:

```bash
scripts/serve.sh models/source/k2-main-bf16.gguf --special    # window 1
python calib/make_text.py                                     # window 2
```

It uses GSM8K, HumanEval and Dolly prompts, and drops any that overlap with our three tests.

- [ ] Stop the server, then build everything: `scripts/build_candidates.sh`

**A 4-bit file can lose quality in two ways, and we now work on both:**
- **Layout:** which layers get more bits. llama.cpp measures how much each layer matters, then spends the bytes there.
- **Rounding:** whether each number rounds up or down. AutoRound learns this from the model's own answers instead of rounding to the nearest value.

| | Standard rounding | Learned rounding |
|---|---|---|
| **IFM's layout** | C0 | C2 |
| **Our layout** | C1 | **C3 (expected best)** |

`plain-q4` is IFM's recipe with no importance matrix, and it sets the size limit. C4 is like C1 but can use every llama.cpp format. Every build is the same size or smaller, so the table shows exactly what each idea adds.

**On a tiny stand-in model,** drift went 0.0013 (C0), 0.0005 (C2), 0.0002 (C1), 0.0001 (C3). That shows the code works and the ideas add up. It doesn't predict the size of the gain on the real model.

- [ ] Measure drift (needs about 14 GB of disk):

```bash
scripts/drift.sh models/ours/plain-q4.gguf models/ours/c[0-4].gguf
# bartowski's builds too, but only if Gate 1 says his weights match ours
scripts/drift.sh models/bartowski/K2-Horizon-3.7B-IQ4_XS.gguf models/bartowski/K2-Horizon-3.7B-Q4_K_S.gguf
```

- [ ] Speed-test each candidate (T13)
- [ ] Optional: one more round of recipes, before Day 8 only

### Loop check

Drift is measured on short stretches of text, so it can miss a build that rambles or loops in long answers. Before picking, run the original and the best two candidates through `eval/loopcheck.py`.

### Gate 4: pick one

1. Lowest mean drift in `results/drift/table.md`, at or under the size limit, that also passes the loop check.
2. If two are within each other's ± range, take the faster one.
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

- [ ] Score the winner as `ours`
- [ ] Score `c0`, unless it won
- [ ] Run the marking and scoring from a fresh clone and get the same table
- [ ] Paste the `score.py` table here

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

## 10. Phase 6: Memory and speed (Day 12)

- [ ] With nothing else on the 3090, run both builds at both sizes:

```bash
for b in plain-q4 ours; do
  python eval/bench.py --model models/ours/$b.gguf --ctx 8192 --machine pablo
  python eval/bench.py --model models/ours/$b.gguf --ctx 32768 --compress-kv --machine pablo
done
```

| Context | Model + working memory (estimate) |
|---|---|
| 8K | About 4.6 GiB |
| 16K | About 5.7 GiB |
| 32K, compressed | About 5.8 GiB |

| Build | GPU memory, 8K | GPU memory, 32K | Prompt speed | Writing speed | First word |
|---|---|---|---|---|---|
| plain-q4 | | | | | |
| **ours** | | | | | |

---

## 11. Phase 7: Publish (Days 13–14)

- [ ] Hugging Face: model, exact size, results table, one tested command, Apache 2.0 credit to IFM
- [ ] GitHub: README results, `results/scores/`, `manifest.csv`, drift table, build logs
- [ ] LinkedIn: one table, three sentences
- [ ] Follow the published page from scratch in an empty folder

| If this happened | We can say |
|---|---|
| Checks 1–4 and 8 pass | "Same size as standard 4-bit, better scores, uses X GB of GPU memory" |
| Check 5 too | "Recovers X% of the quality lost at 4-bit" |
| Check 6 passes | "Matches Sakura, the best small build we found, at the same size" |
| Our drift is clearly lower than Sakura's | "Closer to the original than Sakura at the same size" |
| C0 is as good as ours | "Most of the gain comes from one added step" |
| Check 2 fails | "We tested N builds. Here's what 4-bit really costs." |

> **Post draft:** Shrinking K2-Horizon-3.7B to 4-bit cost it __ points in our tests. We rebuilt it at the same size and got __ of them back. It needs __ GB of GPU memory.
> [table: original / standard 4-bit / ours]
> Model, recipe and every score: [link]

### Gate 5: ready to post?

- [ ] Every number traces to a file in this repo
- [ ] Ties and losses are in the table
- [ ] No GPQA questions or answers anywhere public
- [ ] Clean install works
- [ ] The team says go

---

### What makes this a strong project to show

| What people will look for | Where it lives |
|---|---|
| A real problem with a number on it | README, first table |
| A fair test, with the rules set before the results | Section 2 and the decision log |
| Results next to the best existing work | The Sakura matchup |
| Anyone can repeat it | Scripts, pinned versions, `manifest.csv` |
| Honest limits | Ties and losses stay in the table |
| The story behind it | The decision log and handoff notes |

We share the whole project, so we should both be able to explain all of it. Before Gate 5, each of us reads sections 2, 7 and 9 and can say in our own words what we built, how we tested it and what we found.

---

## 12. Risks

| Risk | Chance | Plan |
|---|---|---|
| Official GGUF is the older model | High | Already the default path |
| Tie with bartowski or Sakura | High | Lead with the plain Q4 comparison |
| Learned rounding fails on the real model | Medium | C1 and C4 don't need it, so we still have two real candidates |
| C0 matches our custom builds | Low to medium | Report it as the finding |
| Scoring runs long | Medium | Use the cut list. There's no second machine to fall back on. |
| Someone posts task scores first | Low to medium | Check Hugging Face at Gates 1, 4 and 5 |

## 13. Rules

1. Same prompts, settings and llama.cpp version for every build.
2. Test questions never touch calibration or picking a build.
3. Push straight to `main`. Pull first, and run `python tests/test_marking.py` before you push.
4. Changing section 2 is a team decision, not a driver's call in the moment.
5. Log every decision below on the day it's made.

## 14. Decision log

| Date | Decision | Why |
|---|---|---|
| Dec 29 | Option B: quantize K2-Horizon-3.7B | Known gap to close |
| Dec 29 | Tandem, not pooled | Everything fits on Pablo |
| Dec 29 | MBPP replaces BBH | BBH scores look unreliable |
| Dec 29 | Push to `main`, no pull requests | Faster |
| Dec 30 | Matching Sakura at the same size counts as a win | Strong, realistic goal |
| Dec 30 | Drop the Windows PC. Everything runs on Pablo. | 8 GB is too limited to be worth a second setup |
| Dec 30 | Section 2 numbers approved | Realistic and measurable |
| Dec 30 | No set roles. Whoever has time drives. | We work as one |
| Dec 30 | Add learned rounding (AutoRound) and a loop check. Drop the hand-made recipe. | A review found we only chose bits per layer and never improved the rounding |
| Dec 30 | Section 2 additions approved: no rambling (must), lower drift than C0 (target) | Closes two holes found in the review |
| Dec 31 | Gate 1 passed. Build from IFM's current weights, `SOURCE` unchanged. Official Q4 and Sakura are shown as "older weights". Bartowski's IQ4_XS and Q4_K_S join T12. | IFM's GGUF is `DIFFERENT TRAINING`, bartowski's is `SAME WEIGHTS` (`results/gate1.txt`) |
| Jan 2 | Raise `max_tokens` from 16,384 to 24,576, before Gate 2 | The first pilot failed the 5% cut-off limit on 3 of 4 rows |
| Jan 2 | Every build is served with the chat template from IFM's current release (`scripts/serve.sh`) | The copies inside the files differ (C16). One template means every build sees the same prompts. |
| Jan 2 | Build before GPQA access comes through. Check the calibration prompts against GPQA afterwards. | Building doesn't use GPQA, except to rule out overlapping prompts |
| Jan 2 | Aim 64 KB under the size limit instead of 4 KB | Our files carry a longer chat template than Sakura's, which would have pushed `c3` over the limit |

## 15. Files

| File | Does |
|---|---|
| `config.env` | Version, source model, drift length |
| `scripts/setup_pablo.sh` | One-time setup |
| `scripts/setup_windows.ps1` | Optional 8 GB card check (T23) |
| `scripts/download.sh` | Models + Gate 1 check |
| `scripts/build_candidates.sh` | Matrix, plain Q4, C0–C3 |
| `scripts/drift.sh` | Drift table |
| `scripts/autoround_k2.py`, `gguf_to_hf.py` | Learned rounding, and rebuilding Sakura's source weights for it |
| `eval/loopcheck.py` | Does a build ramble or loop? |
| `scripts/vs_sakura.sh` | Same weights, same size, us against Sakura |
| `scripts/serve.sh`, `score_build.sh` | Scoring server, unattended scoring |
| `scripts/status.py`, `eval/smoke.py` | Where we are, is the server giving usable answers |
| `calib/make_text.py` | Calibration and held-out text |
| `eval/get_data.py`, `run.py`, `mark.py`, `mark_mbpp.sh` | Get, ask and mark the tests |
| `eval/health.py`, `score.py` | Gate 2 check, final table |
| `eval/bench.py` | Speed and memory |

## Sources

[IFM model](https://huggingface.co/IFM/K2-Horizon-3.7B) · [change history](https://huggingface.co/IFM/K2-Horizon-3.7B/commits/main) · [official GGUFs](https://huggingface.co/IFM/K2-Horizon-3.7B-GGUF) · [Sakura](https://huggingface.co/webmp3/Sakura-K2-Horizon-3.7B-GGUF) · [bartowski](https://huggingface.co/bartowski/K2-Horizon-3.7B-GGUF) · [llama.cpp b13810](https://github.com/ggml-org/llama.cpp/releases/tag/b13810)
