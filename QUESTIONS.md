# Questions and Concerns

**How this works:** each question has a default. If nobody has answered by the time the task in "Needed by" starts, use the default and log it. Questions marked 🛑 have no safe default, so wait for a person.

## Open questions

| # | Question | Who | Needed by | Default |
|---|---|---|---|---|
| **Q2** | 🛑 Does P agree with the exact numbers in `PLAN.md` section 2? M said yes on Dec 30. | P | Gate 2 | None |
| **Q3** | Whose Hugging Face login goes on Pablo? | Both | T02 | Whoever runs T02, in their own user account |
| **Q4** | What else uses the 3090, and who can stop it? | M | T03 | Don't touch it. Ask M. |
| **Q5** | Does Docker work on Pablo for whoever runs marking? | M | T08 | Install it, or mark on another machine that has it |
| **Q6** | If C0 (the standard recipe plus one step) wins, do we ship it? | Both | Gate 4 | Yes, and say plainly that one added step did the work |
| **Q7** | If the official Q4 and Sakura use older weights, do we still score them? | Both | T14 | Yes, last, and labeled "older weights". First to be cut. |
| **Q8** | Where do backups of `results/raw/` go? | Both | T14 | Either person's laptop, every morning |
| **Q9** | What's the released model called? | Both | T19 | `K2-Horizon-3.7B-Q4-Rebuilt-GGUF` |
| **Q11** | 🛑 Does P have `sudo` on Pablo? Needed for the shared folder, and for CUDA or Docker if they're missing. | M | T01 | None. Without it, P can only work in his own folder with what's installed. |
| **Q12** | 🛑 Is P a collaborator on the GitHub repo? | M | First push by P | None. He can't push without it. |
| **Q10** | 🛑 Whose Hugging Face account hosts it, and how are we both credited? M will settle this near the end. | M | T19 | None |

## Concerns

| # | Concern | Why it matters | How we'll know | Plan |
|---|---|---|---|---|
| **C1** | Long answers get cut off. We stop at 16,384 tokens, and IFM recommends at least 32,768. | Cut-off answers count as wrong, and a 4-bit build may ramble more | Cut-off rate in T08 | Raise it to 24,576 at Gate 2. After that it's locked. |
| **C2** | The gap is smaller in our tests than in IFM's | There'd be less to win back | Gate 3 | Lead with drift, size and speed |
| **C3** | C0 does as well as our custom builds | Our recipe adds nothing | T12 | Report it. It's useful and easy to copy. |
| **C4** | Lower drift doesn't mean better scores | We pick by drift but claim scores | T16 | Report both, even if they disagree |
| **C5** | We tie with Sakura or bartowski on test scores | A 1-point lead is too small for our tests to show | `score.py` says Tie | Say "matches". Only drift can support "closer to the original". |
| **C12** | Sakura's author used much the same idea: measure each part, then spend the bytes where they matter | We may only match it | T12b | Matching is a win. Our extra is real test scores and a recipe anyone can run. |
| **C6** | Pablo is the only machine | If it goes down, everything stops | | Daily copy of `results/raw/`. Every step can be rerun. |
| **C7** | Raw answers are lost | They take days to remake and aren't in Git | | Daily copy, Q8 |
| **C8** | Pablo loses its connection or restarts | A night of scoring stops | `status.py` counts | `tmux`, then rerun the same command |
| **C9** | Someone publishes the same thing first | Less attention | Check Hugging Face at Gates 1, 4 and 5 | Publish anyway. Credit them and compare. |
| **C10** | GPQA questions leak into this public repo | Breaks the dataset's terms | Check before every push | `.gitignore` covers the folders. Never paste questions into notes. |
| **C11** | A person or Claude changes the prompts halfway through | Scores stop being comparable | `score.py` refuses to mix them | Locked at Gate 2 |

## Not proven yet

These work on a tiny stand-in model or fake answers only. Tick them off the first time they work for real.

- [ ] `setup_pablo.sh` builds with CUDA (T01)
- [ ] `download.sh` file names and conversion (T03)
- [ ] Two people sharing one folder on Pablo (T01)
- [ ] K2's thinking is kept apart from its answers (T05). llama.cpp has code for it, but we haven't seen it run.
- [ ] 8 questions at once fit on the 3090 with the full-size model (T05). By our math it uses about 22 of 24 GB.
- [ ] The three test downloads (T06)
- [ ] Marking code answers in Docker (T08)
- [ ] The damage test inside the matrix step finishes in reasonable time (T11)

## Answered

| # | Answer | Who | Date |
|---|---|---|---|
| | Use P's Windows PC too? **No. Everything runs on Pablo.** | M | Dec 30 |
| | Pull requests or push to `main`? **Push to `main`.** | M | Dec 29 |
| | How does P log in to Pablo? **He has his own account and can run commands.** | M | Dec 30 |
| | How do we treat Sakura? **Getting close to it at the same size is a win.** | Both | Dec 30 |
