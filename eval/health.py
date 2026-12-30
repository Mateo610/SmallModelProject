"""Gate 2: can we read the answers, are they being cut off, and how long will full scoring take?

    python eval/health.py --pilot
"""
import argparse, json, pathlib
from questions import TESTS

QUESTIONS = {"gpqa": 198, "mbpp": 500, "ifeval": 541}
ap = argparse.ArgumentParser()
ap.add_argument("--pilot", action="store_true")
ap.add_argument("--concurrency", type=int, default=8, help="what you ran eval/run.py with")
ap.add_argument("--builds", type=int, default=8, help="full scoring runs planned")
a = ap.parse_args()
folder = pathlib.Path(__file__).resolve().parent.parent / "results" / ("scores_pilot" if a.pilot else "scores")

print("| Build | Test | Answers | Readable (need 95%) | Cut off (max 5%) | Avg tokens | OK? |\n|---|---|---|---|---|---|---|")
hours = []
for f in sorted(folder.glob("*.jsonl")):
    rows = [json.loads(l) for l in f.open(encoding="utf-8")]
    need = 0
    for t in TESTS:
        r = [x for x in rows if x["test"] == t]
        if not r: continue
        read, cut = (100 * sum(x[k] for x in r) / len(r) for k in ("readable", "cut"))
        avg = sum(x["tokens"] for x in r) / len(r)
        need += avg * QUESTIONS[t] * TESTS[t]["runs"]
        print(f"| {f.stem} | {t} | {len(r)} | {read:.0f}% | {cut:.0f}% | {avg:,.0f} | {'yes' if read >= 95 and cut <= 5 else 'NO'} |")
    speed = sum(x["tokens"] for x in rows) / max(sum(x["seconds"] for x in rows) / a.concurrency, 1e-9)
    hours.append(need / speed / 3600)
    print(f"\n{f.stem}: about {speed:,.0f} tokens/sec, {need / 1e6:.1f}M tokens and {hours[-1]:.1f} hours for one full scoring run\n")
if hours:
    print(f"All {a.builds} scoring runs: about {a.builds * sum(hours) / len(hours):.0f} GPU hours (limit 72)")
