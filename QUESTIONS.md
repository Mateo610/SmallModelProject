# Questions and Concerns

**How this works:** each question has a default. If nobody has answered by the time the task in "Needed by" starts, use the default and log it. Questions marked 🛑 have no safe default, so wait for a person.

## Open questions

| # | Question | Needed by | Default |
|---|---|---|---|
| **Q3** | Whose Hugging Face login goes on Pablo? | T02 | Whoever runs T02, in their own user account. Each of us needs our own if we both download. |
| **Q4** | What else uses the 3090, and who can stop it? | T03 | Don't stop it. Ask in the team chat first. |
| **Q5** | Does Docker work on Pablo for whoever runs marking? | T08 | Install it, or mark on another machine that has it |
| **Q6** | If C0 (the standard recipe plus one step) wins, do we ship it? | Gate 4 | Yes, and say plainly that one added step did the work |
| **Q7** | If the official Q4 and Sakura use older weights, do we still score them? | T14 | Yes, last, and labeled "older weights". First to be cut. |
| **Q8** | Where do backups of `results/raw/` go? | T14 | A laptop, every morning, by whoever's driving |
| **Q9** | What's the released model called? | T19 | `K2-Horizon-3.7B-Q4-Rebuilt-GGUF` |
| **Q10** | 🛑 Whose Hugging Face account hosts it, and how are we both credited? To settle near the end. | T19 | None |
| **Q11** | 🛑 MBPP still fails the 5% cut-off limit at 24,576 tokens (original 3 of 40, official Q4 6 of 40). Accept it, or change the test? | Gate 2 | None. Claude suggests accepting it, counting cut-offs as wrong for every build, and publishing the cut-off rate. Most are unclear questions, so a higher limit is unlikely to fix it. |

## Concerns

| # | Concern | Why it matters | How we'll know | Plan |
|---|---|---|---|---|
| **C1** | Long answers get cut off. We stopped at 16,384 tokens, and IFM recommends at least 32,768. | Cut-off answers count as wrong, and a 4-bit build may ramble more | Cut-off rate in T08 | Raised to 24,576 on Jan 2. IFEval passes, MBPP doesn't (Q11). Locks at Gate 2. |
| **C2** | The gap is smaller in our tests than in IFM's | There'd be less to win back | Gate 3 | Lead with drift, size and speed |
| **C3** | C0 does as well as our custom builds | Our recipe adds nothing | T12 | Report it. It's useful and easy to copy. |
| **C4** | Lower drift doesn't mean better scores | We pick by drift but claim scores | T16 | Report both, even if they disagree |
| **C5** | We tie with Sakura or bartowski on test scores | A 1-point lead is too small for our tests to show | `score.py` says Tie | Say "matches". Only drift can support "closer to the original". |
| **C12** | Sakura's author used much the same idea: measure each part, then spend the bytes where they matter | We may only match it | T12b | Matching is a win. Our extra is real test scores and a recipe anyone can run. |
| **C13** | Low drift hides rambling or loops in long answers | A reasoning model that never finishes gets no credit | T12c | Loop check before Gate 4, cut-off rate in the final table |
| **C14** | "Better than plain Q4" is too easy, because most people already use an importance matrix | A knowledgeable reader would point it out | T12 | C0 and bartowski are in every table. Win check 7 covers it. |
| **C15** | The AutoRound script changes how AutoRound works inside | An update could break it | It stops with an error | Version is pinned. The script checks every layer type before saving. |
| **C6** | Pablo is the only machine | If it goes down, everything stops | | Daily copy of `results/raw/`. Every step can be rerun. |
| **C7** | Raw answers are lost | They take days to remake and aren't in Git | | Daily copy, Q8 |
| **C8** | Pablo loses its connection or restarts | A night of scoring stops | `status.py` counts | `tmux`, then rerun the same command |
| **C9** | Someone publishes the same thing first | Less attention | Check Hugging Face at Gates 1, 4 and 5 | Publish anyway. Credit them and compare. |
| **C10** | GPQA questions leak into this public repo | Breaks the dataset's terms | Check before every push | `.gitignore` covers the folders. Never paste questions into notes. |
| **C11** | A person or Claude changes the prompts halfway through | Scores stop being comparable | `score.py` refuses to mix them | Locked at Gate 2 |
| **C16** | Each file carries its own chat template, and they differ | Builds could see different prompts | Fixed Jan 2 | `serve.sh` now gives every build the template from IFM's current release |
| **C17** | The calibration text may be made before GPQA is downloaded | A calibration prompt could overlap with a test question | `python calib/make_text.py --check` | Run it as soon as GPQA arrives, before Gate 4. If it finds an overlap, redo T10 to T12. |
| **C18** | Our tuning text and our drift text come from the same three prompt sets (different prompts). bartowski and Sakura tuned on other text. | Our drift lead may look a bit bigger than it is | Test scores (T14, T16) don't share this | Say so next to the drift table when we publish |

## Not proven yet

These work on a tiny stand-in model or fake answers only. Tick them off the first time they work for real.

- [x] `setup_pablo.sh` builds with CUDA (T01)
- [x] `download.sh` file names and conversion (T03)
- [ ] Both of us working in one folder on Pablo (T01)
- [x] K2's thinking is kept apart from its answers (T05)
- [x] 8 questions at once fit on the 3090 with the full-size model (T07). When long answers fill the shared context, the server pauses some and recomputes them.
- [ ] The three test downloads (T06)
- [x] Marking code answers in Docker (T08)
- [x] AutoRound on the real K2 model and its own code (T11)
- [x] AutoRound fits in 24 GB (T11): it peaked at 13.9 GB for `c3`
- [x] The damage test inside the matrix step finishes in reasonable time (T11): about 10 minutes

## Answered

| # | Answer | Date |
|---|---|---|
| | Use a second PC too? **No. Everything runs on Pablo.** | Dec 30 |
| | Pull requests or push to `main`? **Push to `main`.** | Dec 29 |
| | Can we both work on Pablo? **Yes. We each have an account with `sudo`, and we can both push to GitHub.** | Dec 30 |
| | How do we treat Sakura? **Getting close to it at the same size is a win.** | Dec 30 |
| | Are the numbers in `PLAN.md` section 2 final? **Yes, approved.** They lock at Gate 2. | Dec 30 |
| | Who does what? **No set roles.** Whoever has time drives. | Dec 30 |
