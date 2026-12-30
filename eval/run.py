"""Ask one build every test question and save each answer. Safe to stop and restart.

    python eval/run.py --build official-q4                        # everything
    python eval/run.py --build official-q4 --pilot                # 40 questions per test
    python eval/run.py --build original-again --seed-set 2        # noise check
    python eval/run.py --build official-q4 --tests gpqa --runs 2,3 --machine win3070ti
"""
import argparse, concurrent.futures as cf, hashlib, json, pathlib, random, threading, time
import requests
from questions import TESTS

HERE = pathlib.Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", required=True, help="short name, e.g. original, official-q4, c2")
    ap.add_argument("--tests", default="gpqa,mbpp,ifeval")
    ap.add_argument("--runs", help="e.g. 1 or 2,3 (default: all runs planned for each test)")
    ap.add_argument("--pilot", action="store_true", help="40 random questions per test, saved separately")
    ap.add_argument("--deep", action="store_true", help="extra runs, for proving small differences (the Sakura matchup)")
    ap.add_argument("--machine", default="pablo")
    ap.add_argument("--seed-set", type=int, default=1, help="use 2 for original-again, so it measures real noise")
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--concurrency", type=int, default=8)
    a = ap.parse_args()

    settings = json.loads((HERE / "settings.json").read_text())
    props = requests.get(a.url + "/props", timeout=30).json()
    model = props.get("model_path", "unknown")
    print("Server is running:", model)

    folder = RESULTS / ("pilot" if a.pilot else "raw") / a.build
    folder.mkdir(parents=True, exist_ok=True)
    lock, stats = threading.Lock(), {"n": 0, "tok": 0, "bad": 0}
    session = requests.Session()
    session.mount("http://", requests.adapters.HTTPAdapter(pool_maxsize=a.concurrency))

    def ask(test, row, run, out):
        spec = TESTS[test]
        prompt, key = spec["prompt"](row, run)
        seed = int(hashlib.sha256(f"{row['id']}-{run}-{a.seed_set}".encode()).hexdigest()[:8], 16) % 2**31
        body = {"messages": [{"role": "user", "content": prompt}], "seed": seed,
                "temperature": settings["temperature"], "top_p": settings["top_p"], "max_tokens": settings["max_tokens"],
                "chat_template_kwargs": {"reasoning_effort": settings["reasoning_effort"]},
                "reasoning_format": "deepseek", "cache_prompt": False}
        for attempt in range(3):
            try:
                t0 = time.time()
                r = session.post(a.url + "/v1/chat/completions", json=body, timeout=7200)
                r.raise_for_status(); r = r.json(); break
            except requests.RequestException as e:
                err = e; time.sleep(5 * (attempt + 1))
        else:
            with lock: stats["bad"] += 1
            print(f"FAILED {row['id']} run {run}: {err}"); return     # stays missing; rerun to retry
        c = r["choices"][0]; text = c["message"].get("content") or ""
        rec = {"id": row["id"], "test": test, "run": run, "build": a.build, "model": model, "machine": a.machine,
               "settings": settings, "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:12],
               "seed": seed, "key": key, "text": text, "thinking": c["message"].get("reasoning_content") or "",
               "finish": c["finish_reason"], "tokens": r["usage"]["completion_tokens"], "seconds": round(time.time() - t0, 2)}
        with lock:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
            stats["n"] += 1; stats["tok"] += rec["tokens"]
            if stats["n"] % 25 == 0:
                print(f"  {stats['n']} answers, {stats['tok'] / (time.time() - start):.0f} tokens/sec", flush=True)

    start = time.time()
    for test in a.tests.split(","):
        rows = [json.loads(l) for l in (HERE / f"data/{test}.jsonl").open(encoding="utf-8")]
        if a.pilot:
            rows = random.Random(0).sample(rows, min(40, len(rows)))
        runs = [int(x) for x in a.runs.split(",")] if a.runs else ([1] if a.pilot else range(1, TESTS[test]["deep" if a.deep else "runs"] + 1))
        for run in runs:
            path = folder / f"{test}_run{run}.jsonl"
            done = set()
            if path.exists():
                for l in path.open(encoding="utf-8"):
                    d = json.loads(l); done.add(d["id"])
                    if d["model"] != model or d["settings"] != settings:
                        raise SystemExit(f"{path} was made with a different model or settings. Use a new --build name.")
            todo = [r for r in rows if r["id"] not in done]
            print(f"{a.build} / {test} / run {run}: {len(todo)} to go, {len(done)} already done")
            with path.open("a", encoding="utf-8") as out, cf.ThreadPoolExecutor(a.concurrency) as ex:
                list(ex.map(lambda r: ask(test, r, run, out), todo))
    sec = time.time() - start
    print(f"Finished: {stats['n']} answers, {stats['tok']} tokens, {stats['tok'] / max(sec, 1e-9):.0f} tokens/sec, {stats['bad']} failed")
    if stats["bad"]:
        raise SystemExit("Some questions failed. Run the same command again to retry them.")

if __name__ == "__main__":
    main()
