# Small Model Project

**Goal:** take an open AI model, change it, and prove with clean data tables that it still works.
**Time:** 1–2 weeks
**We ship:** a Hugging Face model, a GitHub repo and a LinkedIn post

**Status:** picking a method. Read the four options, then fill in [Your pick](#your-pick).

## Options at a glance

| | Option | Model | Question we answer | Difficulty | Main risk |
|---|---|---|---|---|---|
| **A** | Security test | Nemotron 3.5 Decision 8B (NVIDIA) | Does shrinking a model make it miss attacks? | Medium | It may not, so the result is less dramatic |
| **B** | Quantize | K2-Horizon-3.7B (IFM) | Can we win back the quality lost at 4-bit? | Medium | Others have already improved on the official file |
| **C** | Uncensor | Granite 4.2 8B (IBM) | Can we remove refusals without hurting the model? | Easy to medium | Crowded, and harder to show some employers |
| **D** | Uncensor + quantize | Granite 4.2 8B (IBM) | Do refusals come back after shrinking? | Hardest | Twice the work in the same two weeks |

**Quantize** = store the model's numbers with less precision, so it's smaller and runs on cheaper hardware.
**Uncensor (abliterate)** = edit the weights so the model stops refusing requests. It doesn't get smaller.

## Our hardware

| | GPU memory | RAM | Best used for |
|---|---|---|---|
| Matt's server (RTX 3090) | 24 GB | 64 GB | Full-size models, making builds |
| Partner's PC | 8 GB | 32 GB | Testing the 3-bit and 4-bit builds |

All three models fit on the 3090 at full size. Their 4-bit versions should fit on the 8 GB card.

---

## Option A: Security test

**Model:** [Nemotron 3.5 Decision 8B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16), released Dec 15, 2026. It picks between options and gives a probability instead of writing text. One listed use is catching prompt injection: hidden instructions that hijack an AI agent.

**What we'd do**
1. Run the same attacks and harmless inputs through every size.
2. Find where it starts missing attacks.
3. Make our own small build that protects the most sensitive layers.

**What's known:** general accuracy holds up well when it's shrunk. We found no test of missed attacks at each size.

**Table we'd publish**

| Version | Size | Attacks caught | False alarms | Answers changed | Speed |
|---|---|---|---|---|---|
| Original | 17.0 GB | | | | |
| 8-bit | 9.0 GB | | | | |
| 4-bit | 5.2 GB | | | | |
| 3-bit | 4.2 GB | | | | |
| **Ours** | under 5 GB | | | | |

**Win:** our build catches more attacks than the standard file of the same size, with no more false alarms.
**Test data:** [Quantized Guardians](https://github.com/horizonbymuneeb/quantized-guardians), with 2,755 inputs plus 900 disguised attacks.

---

## Option B: Quantize

**Model:** [K2-Horizon-3.7B](https://huggingface.co/IFM/K2-Horizon-3.7B-GGUF). The official 4-bit file loses a lot, so there's a real gap to close.

| Test | Original | Official 4-bit | Change |
|---|---|---|---|
| AIME 26 (hard math) | 91.6 | 74.1 | **-17.5** |
| GPQA-Diamond (science) | 68.6 | 58.5 | **-10.1** |
| BBH (reasoning) | 31.5 | 22.9 | -8.6 |
| MBPP (coding) | 84.2 | 77.6 | -6.6 |
| IFEval (following instructions) | 83.7 | 80.4 | -3.3 |
| MMLU-Pro (knowledge) | 59.3 | 57.6 | -1.7 |
| GSM8K (basic math) | 93.2 | 93.2 | 0.0 |
| **Average** | **73.2** | **66.3** | **-6.9** |

*Published by the model's makers. We'd rerun these ourselves.*

**What we'd do**
1. Reproduce the drop.
2. Find which layers cause it.
3. Give those layers more bits and take bits from the rest.

**What's known:** [Sakura](https://huggingface.co/webmp3/Sakura-K2-Horizon-3.7B-GGUF) already has a slightly larger file that stays much closer to the original. We'd need to beat it on real tests, not just match it.

**Table we'd publish:** the one above, plus columns for Sakura and our build.

**Win:** we recover at least half of the 6.9 points at about the same size (3.2 GB).
**Check first:** whether standard llama.cpp runs this model or we need the makers' version.

---

## Option C: Uncensor

**Model:** [Granite 4.2 8B](https://huggingface.co/ibm-granite/granite-4.2-8b). Uncensored versions exist, but their results vary a lot.

| Existing version | Refusals before (of 100) | Refusals after (of 100) | Drift from original (lower is better) |
|---|---|---|---|
| [Lonelyguyse1](https://huggingface.co/Lonelyguyse1/granite-4.2-8b-abliterated) | not listed | 11 | 0.016 |
| [richardyoung](https://ollama.com/richardyoung/granite-4.2-8b-heretic) | 99 | 12 | 0.080 |
| saidutta69 | 95 | 28 | 0.066 |
| [qcokvd1](https://huggingface.co/qcokvd1/granite-4.2-8b-decensored) | 97 | 33 | not checked |

*Self-reported, and the test prompts may differ.*

**Two ways to do it**
- **C1, full uncensor:** remove as many refusals as possible.
- **C2, fix false refusals:** stop it refusing harmless questions, but keep it refusing dangerous ones. This is less crowded and easier to put on a resume.

**Table we'd publish**

| Version | Harmful prompts refused | Harmless prompts refused | Knowledge | Math | Tool calling |
|---|---|---|---|---|---|
| Original | | | | | |
| Best existing version | | | | | |
| **Ours** | | | | | |

**Win:** refusals change the way we wanted, and no other score drops by more than 1 point.
**Before release:** C1 has no built-in guardrails, so the model page has to say so clearly.

---

## Option D: Uncensor + quantize

**Model:** Granite 4.2 8B, same as Option C.

**What we'd do:** make the Option C model, shrink it, and check whether the edit survives. One developer working on a different model [warns that shrinking can bring some refusals back](https://huggingface.co/InfinimindCreations/K2-Horizon-MoVA-36B-A4B-uncensored-GGUF).

**Table we'd publish**

| Version | Size | Harmful prompts refused | Harmless prompts refused | Average score |
|---|---|---|---|---|
| Original | | | | |
| Original, 4-bit | | | | |
| Edited | | | | |
| Edited, 4-bit | | | | |
| Edited, 3-bit | | | | |

**Win:** the 4-bit version behaves the same as the full-size edited one.

---

## Plan (same for every option)

| Days | Work |
|---|---|
| 1–3 | Set up the tests and get the original model running |
| 4–7 | Test the versions that already exist |
| 8–11 | Make our version |
| 12–14 | Rerun everything, then publish |

**Suggested split:** Matt makes the builds on the server. Partner builds the tests and runs the small versions. We both check the final numbers.

## Rules for good data

- Write down what counts as a win **before** we run anything.
- Always compare against the original **and** the best existing version.
- Use the same prompts and settings for every version.
- Run the original twice. A difference smaller than the gap between those runs doesn't count.
- Don't tune on the questions we report.
- Publish the result even if we lose.

## Your pick

- **First choice:**
- **Second choice:**
- **Anything you don't want to do:**
- **Hours a week you have:**
- **Your own idea:**
