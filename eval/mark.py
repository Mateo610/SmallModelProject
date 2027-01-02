"""Mark saved answers right or wrong.

    python eval/mark.py              # GPQA and IFEval, and prepares MBPP
    bash eval/mark_mbpp.sh           # MBPP: runs model-written code in a locked-down container
    python eval/mark.py              # picks up the MBPP results
"""
import argparse, hashlib, json, pathlib
from questions import TESTS, ifeval_mark

HERE = pathlib.Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"

def code_id(setup, code, tests):
    return hashlib.sha256(json.dumps([setup, code, tests]).encode()).hexdigest()[:20]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--pilot", action="store_true"); a = ap.parse_args()
    raw = RESULTS / ("pilot" if a.pilot else "raw")
    out_dir = RESULTS / ("scores_pilot" if a.pilot else "scores"); out_dir.mkdir(parents=True, exist_ok=True)
    data = {t: {r["id"]: r for r in map(json.loads, (HERE / f"data/{t}.jsonl").open(encoding="utf-8"))} for t in TESTS if (HERE / f"data/{t}.jsonl").exists()}
    ran_path, jobs_path = raw / "mbpp_ran.json", raw / "mbpp_jobs.json"
    ran = json.loads(ran_path.read_text()) if ran_path.exists() else {}
    jobs, waiting = {}, 0
    for folder in sorted(p for p in raw.iterdir() if p.is_dir()):
        lines = []
        for f in sorted(folder.glob("*_run*.jsonl")):
            for d in map(json.loads, f.open(encoding="utf-8")):
                row, cut = data[d["test"]][d["id"]], d["finish"] == "length"
                ans = None if cut else TESTS[d["test"]]["read"](d["text"])
                ok = False                                  # cut off or unreadable counts as wrong
                if ans is not None:
                    if d["test"] == "gpqa": ok = ans == d["key"]
                    elif d["test"] == "ifeval": ok = ifeval_mark(row, ans)
                    else:
                        cid = code_id(row["setup"], ans, row["tests"])
                        if cid in ran: ok = ran[cid]
                        else: jobs[cid] = {"setup": row["setup"], "code": ans, "tests": row["tests"]}; ok = None; waiting += 1
                # No question or answer text here, so this file is safe to publish.
                lines.append({"id": d["id"], "test": d["test"], "run": d["run"], "machine": d["machine"], "correct": ok,
                              "readable": ans is not None or cut, "cut": cut, "tokens": d["tokens"], "seconds": d["seconds"],
                              "prompt_sha": d["prompt_sha"], "settings": d["settings"]})
        (out_dir / f"{folder.name}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
        print(f"{folder.name}: {len(lines)} answers marked")
    jobs_path.write_text(json.dumps(jobs), encoding="utf-8")
    if waiting:
        print(f"{waiting} MBPP answers still need running: bash eval/mark_mbpp.sh{' --pilot' if a.pilot else ''}, then run this again")

if __name__ == "__main__":
    main()
