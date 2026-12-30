"""Final table: scores, paired 95% intervals and share of the gap recovered.

    python eval/score.py                                  # against plain-q4
    python eval/score.py --baseline sakura                # the matchup
    python eval/score.py --baseline original              # original vs original-again = our noise level
"""
import argparse, json, pathlib
import numpy as np

TESTS = ["gpqa", "mbpp", "ifeval"]

def load(folder):
    builds, prompts, settings = {}, {}, set()
    for f in sorted(folder.glob("*.jsonl")):
        b = {t: {} for t in TESTS}
        for r in map(json.loads, f.open(encoding="utf-8")):
            if r["correct"] is None:
                raise SystemExit(f"{f.stem}: MBPP answers haven't been run yet. See eval/mark.py.")
            k = (r["test"], r["id"], r["run"])
            if prompts.setdefault(k, r["prompt_sha"]) != r["prompt_sha"]:
                raise SystemExit(f"{f.stem}: {k} used a different prompt than another build.")
            settings.add(json.dumps(r["settings"], sort_keys=True))
            b[r["test"]][(r["id"], r["run"])] = float(r["correct"])
        builds[f.stem] = b
    if len(settings) > 1:
        raise SystemExit("Builds were scored with different settings: " + " / ".join(settings))
    return builds

def mean(b):
    return float(np.mean([100 * np.mean(list(b[t].values())) for t in TESTS])) if all(b[t] for t in TESTS) else None

def compare(x, y, n=10_000, seed=0):
    """Mean difference x - y and 95% interval, resampling questions. Uses only answers both builds have."""
    rng, total, point = np.random.default_rng(seed), np.zeros(n), 0.0
    for t in TESTS:
        both = x[t].keys() & y[t].keys()
        if not both: return None
        per_q = {}
        for q, run in sorted(both):
            per_q.setdefault(q, []).append(x[t][q, run] - y[t][q, run])
        d = np.array([np.mean(v) for v in per_q.values()])
        total += np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)])
        point += d.mean()
    lo, hi = np.percentile(total, [2.5, 97.5]) * 100 / len(TESTS)
    return point * 100 / len(TESTS), lo, hi

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", default="plain-q4")
    ap.add_argument("--original", default="original")
    ap.add_argument("--folder", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent / "results/scores")
    a = ap.parse_args()
    builds = load(a.folder)
    if a.baseline not in builds:
        raise SystemExit(f"No scores for '{a.baseline}'. Found: {', '.join(builds) or 'nothing'}")
    base = builds[a.baseline]
    gap = compare(builds[a.original], base) if a.original in builds and a.baseline == "plain-q4" else None
    real_gap = gap and gap[1] > 0
    print(f"| Build | GPQA | MBPP | IFEval | **Mean** | vs. {a.baseline} (95% interval) | Verdict | Gap recovered |\n|---|---|---|---|---|---|---|---|")
    notes = []
    for name, b in sorted(builds.items(), key=lambda kv: -(mean(kv[1]) or -1)):
        cells = [f"{100 * np.mean(list(b[t].values())):.1f}" if b[t] else "-" for t in TESTS]
        notes += [f"{name}: {len(b[t])} {t} answers, {a.baseline} has {len(base[t])}" for t in TESTS if len(b[t]) < len(base[t])]
        m, c = mean(b), compare(b, base) if name != a.baseline else None
        vs = f"{c[0]:+.1f} ({c[1]:+.1f} to {c[2]:+.1f})" if c else "-"
        verdict = "-" if not c else "Better" if c[1] > 0 else "Worse" if c[2] < 0 else "Tie"
        rec = "-" if not c or not gap else f"{100 * c[0] / gap[0]:.0f}%" if real_gap else "No clear gap"
        print(f"| {name} | {' | '.join(cells)} | {'-' if m is None else f'**{m:.1f}**'} | {vs} | {verdict} | {rec} |")
    if notes: print("\nIncomplete, compared on shared answers only:\n- " + "\n- ".join(notes))

if __name__ == "__main__":
    main()
