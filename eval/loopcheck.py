"""Does a build ramble or loop?  Drift can look great while long answers fall apart, so check before picking.

Start each build with scripts/serve.sh, then:
    python eval/loopcheck.py --build original
    python eval/loopcheck.py --build c3
Uses prompts kept back by calib/make_text.py. None of them are test questions.
"""
import argparse, concurrent.futures as cf, json, pathlib, time
import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--build", required=True); ap.add_argument("--url", default="http://127.0.0.1:8080"); ap.add_argument("--concurrency", type=int, default=8)
a = ap.parse_args()
S = json.loads((ROOT / "eval/settings.json").read_text())
prompts = [(k, i, p) for k, v in json.loads((ROOT / "calib/loop_prompts.json").read_text(encoding="utf-8")).items() for i, p in v]
def ask(x):
    r = requests.post(a.url + "/v1/chat/completions", timeout=7200, json={"messages": [{"role": "user", "content": x[2]}], "seed": 11,
        "temperature": S["temperature"], "top_p": S["top_p"], "max_tokens": S["max_tokens"], "cache_prompt": False, "reasoning_format": "deepseek",
        "chat_template_kwargs": {"reasoning_effort": S["reasoning_effort"]}})
    r.raise_for_status(); r = r.json()
    return {"kind": x[0], "id": x[1], "cut": r["choices"][0]["finish_reason"] == "length", "tokens": r["usage"]["completion_tokens"]}
t = time.time()
with cf.ThreadPoolExecutor(a.concurrency) as ex: rows = list(ex.map(ask, prompts))
out = ROOT / "results/loopcheck"; out.mkdir(parents=True, exist_ok=True)
(out / f"{a.build}.json").write_text(json.dumps(rows, indent=0))
print(f"{len(rows)} prompts in {(time.time() - t) / 60:.0f} min\n\n| Build | Cut off | Average length | Longest 10% start at |\n|---|---|---|---|")
for f in sorted(out.glob("*.json")):
    r = json.loads(f.read_text()); n = sorted(x["tokens"] for x in r); c = sum(x["cut"] for x in r)
    print(f"| {f.stem} | {c} of {len(r)} | {sum(n) / len(n):,.0f} | {n[int(.9 * len(n))]:,} |")
