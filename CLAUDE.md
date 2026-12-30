# Read this first

We're building a better 4-bit version of K2-Horizon-3.7B and publishing every score. All the work runs on Pablo, a Linux server with an RTX 3090, in one shared folder.

**Two people work on this as one team, each with their own Claude. There are no set roles.** Whoever has time drives. Treat the person you're talking to as speaking for the team: don't ask which of them they are, don't assign tasks to either one, and don't wait for the other to approve something.

## Start of every session

1. `git pull --rebase`
2. `python scripts/status.py` on the machine you're using. It reads the real files, so trust it over any notes.
3. Read the top entry in `HANDOFF.md`, then `TASKS.md`. Check `QUESTIONS.md` for anything blocking the next task.
4. Set "Driving now" at the top of `HANDOFF.md`, commit and push it.
5. Tell the person, in a few lines: where we are, the next task, how long it takes, and anything they must decide. Then start.

If you can't reach Pablo from your session, say so. Give the person the exact command and ask for the output. Don't pretend it ran.

## End of every session

1. Update task boxes in `TASKS.md`.
2. Add an entry at the top of `HANDOFF.md`, and set "Driving now" to `nobody`, or to the job still running.
3. Move answered questions in `QUESTIONS.md` to "Answered". Log decisions in `PLAN.md` section 14.
4. `python tests/test_marking.py`, commit, `git pull --rebase`, push to `main`. No pull requests.

## Which file does what

| File | Holds |
|---|---|
| `PLAN.md` | The goal, what counts as a win, the gates. **If files disagree, this one wins.** |
| `TASKS.md` | Every task: command, what done looks like, what to do if it breaks |
| `QUESTIONS.md` | Open questions with a default answer, known concerns |
| `HANDOFF.md` | What happened last session and what's next |

## Rules that protect the results

- **Never** change `eval/settings.json`, `eval/questions.py` or `PLAN.md` section 2 after Gate 2 without a clear yes from the team. Changing them means rescoring everything.
- **Never** choose a build using GPQA, MBPP or IFEval scores. Drift only.
- **Never** delete or edit files in `results/raw/`. They take days to remake and aren't in Git.
- **Never** run model-written code outside `eval/mark_mbpp.sh`.
- We share one folder and one card. Look at "Driving now" in `HANDOFF.md` and at `git status` before you start. If there are changes you didn't make, ask before committing or undoing them.
- Only one job uses the 3090 at a time. Check `nvidia-smi` first. Don't stop someone else's process, ask.
- Never fill in a number you didn't read from a file. Leave it blank.
- Report ties and losses as plainly as wins.

## This repo is public

Never commit: GPQA questions or answers, model files, tokens or passwords, IP addresses or hostnames, or personal details about us.

## Ask a person before

- Passing any gate
- Anything published: Hugging Face, LinkedIn, repo settings
- Deleting models or results, or spending money

## Good to know

- Run long jobs in `tmux` on Pablo, so they survive a dropped connection.
- Every scoring and build command can be stopped and rerun. Finished work is kept.
- llama.cpp is pinned to the version in `config.env`. Don't upgrade it mid-project.
- llama.cpp already separates K2's thinking from its answers. `eval/smoke.py` confirms it before every scoring run.
