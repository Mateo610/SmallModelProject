"""Ask a running server three easy questions and check the answers come back in the shape we need.

    python eval/smoke.py            # stops with an error if scoring would give bad data
"""
import argparse, json, pathlib, time
import requests

ap = argparse.ArgumentParser(); ap.add_argument("--url", default="http://127.0.0.1:8080"); a = ap.parse_args()
S = json.loads((pathlib.Path(__file__).resolve().parent / "settings.json").read_text())
problems, warnings, tokens, start = [], [], 0, time.time()
for q, want in [("What is 17 + 25? Reply with only the number.", "42"),
                ("What is the capital of France? Reply with one word.", "paris"),
                ("Write a Python function add(a, b) in one ```python code block.", "def add")]:
    r = requests.post(a.url + "/v1/chat/completions", timeout=1800, json={
        "messages": [{"role": "user", "content": q}], "temperature": S["temperature"], "top_p": S["top_p"], "seed": 1,
        "max_tokens": S["max_tokens"], "reasoning_format": "deepseek", "chat_template_kwargs": {"reasoning_effort": S["reasoning_effort"]}})
    r.raise_for_status(); r = r.json(); c = r["choices"][0]; m = c["message"]
    text, think = m.get("content") or "", m.get("reasoning_content") or ""
    tokens += r["usage"]["completion_tokens"]
    if "ifm|" in text or "<think" in text: problems.append(f"thinking tags leaked into the answer: {text[:80]!r}")
    if not think: problems.append("no separate thinking came back, so IFEval would mark the thinking as part of the answer")
    if c["finish_reason"] != "stop": warnings.append(f"an easy question ended with '{c['finish_reason']}' instead of 'stop'. Watch the cut-off rate.")
    if want not in text.lower(): warnings.append(f"unexpected answer to {q!r}: {text[:80]!r}")
print(f"Smoke test: {tokens} tokens at {tokens / (time.time() - start):.0f} tokens/sec, one question at a time")
for w in warnings: print("  WARNING:", w)
for p in dict.fromkeys(problems): print("  PROBLEM:", p)
if problems: raise SystemExit("Smoke test FAILED. Don't score with this setup.")
print("Smoke test passed")
