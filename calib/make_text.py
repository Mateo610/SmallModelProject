"""Make calibration and held-out text by having the ORIGINAL model answer everyday prompts.

Start the original first, with special tokens shown:
    scripts/serve.sh models/source/k2-main-bf16.gguf --special
Then:
    python calib/make_text.py

Writes calib/calib.txt (for the importance matrix), calib/heldout_*.txt (for drift) and
calib/prompts.json (which prompts went where; safe to commit).
Run eval/get_data.py first so prompts that overlap with our tests can be dropped.

Made the text before GPQA was downloaded? Check it afterwards, no server needed:
    python calib/make_text.py --check
"""
import argparse, concurrent.futures as cf, json, pathlib, random, re
import requests

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "eval/data"
SPECIAL = re.compile(r"<[^<>\s]*\|[^<>\s]*>")   # <|im_start|>, <ifm|think> and similar

def words(s): return re.findall(r"\w+", s.lower())
def grams(s, n=13):
    w = words(s)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}

def load_prompts():
    from datasets import load_dataset
    gsm = load_dataset("openai/gsm8k", "main", split="train")
    code = load_dataset("openai/openai_humaneval", split="test")
    inst = load_dataset("databricks/databricks-dolly-15k", split="train")
    return {
        "reasoning": [(f"gsm8k-train-{i}", r["question"]) for i, r in enumerate(gsm)],
        "code": [(r["task_id"], "Complete this Python function.\n\n" + r["prompt"]) for r in code],
        "instructions": [(f"dolly-{i}", (r["instruction"] + "\n\n" + r["context"]).strip()) for i, r in enumerate(inst)],
    }

def check(pool, banned):
    """Did any prompt we already used overlap with a test we have now?"""
    text = {i: p for items in pool.values() for i, p in items}
    used = json.loads((HERE / "prompts.json").read_text(encoding="utf-8"))
    ids = [i for kind in used.values() for part in kind.values() for i in part]
    ids += [i for items in json.loads((HERE / "loop_prompts.json").read_text(encoding="utf-8")).values() for i, _ in items]
    bad = [i for i in ids if grams(text[i]) & banned]
    print(f"Checked {len(ids)} prompts: {len(bad)} overlap with a test {bad[:5] if bad else ''}")
    if bad:
        raise SystemExit("Make the text again, then rebuild the candidates.")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--calib", type=int, default=100, help="prompts per type")
    ap.add_argument("--heldout", type=int, default=30, help="prompts per type")
    ap.add_argument("--loop", type=int, default=50, help="prompts per type kept back for eval/loopcheck.py")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--prompts", help="JSON file {type: [[id, prompt], ...]} instead of the public datasets")
    ap.add_argument("--check", action="store_true", help="only check prompts already used against the tests")
    a = ap.parse_args()

    tests = [json.loads(l) for p in DATA.glob("*.jsonl") for l in p.open(encoding="utf-8")]
    if not tests:
        raise SystemExit("No test questions in eval/data. Run eval/get_data.py first so overlaps can be removed.")
    banned = set().union(*(grams(t["prompt"]) for t in tests))
    missing = [t for t in ("gpqa", "mbpp", "ifeval") if not (DATA / f"{t}.jsonl").exists()]
    if missing:
        if a.check: raise SystemExit(f"Still missing: {missing}. Run eval/get_data.py first.")
        print(f"WARNING: no questions for {missing} yet, so overlaps with it can't be checked. Run with --check once you have them.")
    pool = json.loads(pathlib.Path(a.prompts).read_text(encoding="utf-8")) if a.prompts else load_prompts()
    if a.check:
        return check(pool, banned)

    s = requests.Session()
    def answer(prompt):
        t = s.post(a.url + "/apply-template", json={"messages": [{"role": "user", "content": prompt}],
                   "chat_template_kwargs": {"reasoning_effort": "high"}}, timeout=60)
        t.raise_for_status()
        text = t.json()["prompt"]
        r = s.post(a.url + "/completion", json={"prompt": text, "n_predict": a.max_tokens, "temperature": 1.0,
                   "top_p": 0.95, "seed": 7}, timeout=3600)
        r.raise_for_status()
        return text + r.json()["content"]

    used, spare, calib = {}, {}, []
    for kind, items in pool.items():
        clean = [(i, p) for i, p in items if not (grams(p) & banned)]
        print(f"{kind}: {len(items) - len(clean)} of {len(items)} prompts dropped for overlapping with a test")
        random.Random(7).shuffle(clean)
        need = a.calib + a.heldout
        if len(clean) < need + 20:
            raise SystemExit(f"{kind}: need {need + 20} prompts, have {len(clean)}")
        pick = clean[:need]
        with cf.ThreadPoolExecutor(a.concurrency) as ex:
            texts = list(ex.map(lambda x: answer(x[1]), pick))
        calib += texts[:a.calib]
        held = "\n\n".join(SPECIAL.sub("", t) for t in texts[a.calib:])
        (HERE / f"heldout_{kind}.txt").write_text(held, encoding="utf-8")
        print(f"{kind}: about {len(held) // 4:,} held-out tokens (need 18,500)")
        spare[kind] = [[i, p] for i, p in clean[need:need + a.loop]]
        used[kind] = {"calib": [i for i, _ in pick[:a.calib]], "heldout": [i for i, _ in pick[a.calib:]]}
    random.Random(7).shuffle(calib)
    (HERE / "calib.txt").write_text("\n".join(calib), encoding="utf-8")
    (HERE / "prompts.json").write_text(json.dumps(used, indent=1), encoding="utf-8")
    (HERE / "loop_prompts.json").write_text(json.dumps(spare), encoding="utf-8")
    print("Wrote calib/calib.txt and calib/loop_prompts.json")

if __name__ == "__main__":
    main()
