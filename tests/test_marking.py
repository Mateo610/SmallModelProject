"""Quick checks for the marking and scoring code.  python tests/test_marking.py"""
import json, pathlib, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
import score
from questions import gpqa_prompt, gpqa_read, mbpp_read

for text, want in {"The answer is (B)": "B", "**The answer is (C)**": "C", "The answer is: D.": "D", r"The answer is $\boxed{A}$": "A",
                   "The answer is (A). Wait, no.\nThe answer is (D)": "D", "The answer is a bit unclear": None,
                   "The answer is not B": None, "Banana": None, "": None}.items():
    assert gpqa_read(text) == want, (text, gpqa_read(text))
row = {"id": "x", "prompt": "Q", "choices": ["right", "w1", "w2", "w3"]}
for run in range(1, 20):
    text, key = gpqa_prompt(row, run)
    assert f"({key}) right" in text and gpqa_prompt(row, run) == (text, key)
assert len({gpqa_prompt(row, r)[1] for r in range(1, 20)}) == 4
assert mbpp_read("a\n```python\nx=1\n```\nthen\n```python\ny=2\n```") == "y=2"
assert mbpp_read("no code") is None

jobs = {"ok": {"setup": "", "code": "def f(): return 1", "tests": ["assert f()==1"]}, "wrong": {"setup": "", "code": "def f(): return 2", "tests": ["assert f()==1"]},
        "exit": {"setup": "", "code": "import sys\ndef f(): return 1\nsys.exit(0)", "tests": ["assert f()==1"]},
        "loop": {"setup": "", "code": "while True: pass", "tests": []}, "input": {"setup": "", "code": "input()", "tests": []}}
if sys.platform != "win32":
    r = subprocess.run([sys.executable, ROOT / "eval/run_code.py"], input=json.dumps(jobs), capture_output=True, text=True, check=True)
    assert json.loads(r.stdout) == {"ok": True, "wrong": False, "exit": False, "loop": False, "input": False}, r.stdout

rng = np.random.default_rng(0)
def fake(p): return {t: {(i, r): float(rng.random() < p) for i in range(300) for r in (1, 2)} for t in score.TESTS}
lo, hi = fake(.5), fake(.7)
d, a, b = score.compare(hi, lo)
assert abs(d - (score.mean(hi) - score.mean(lo))) < 1e-9 and a < d < b and a > 0
assert score.compare(lo, lo) == (0, 0, 0)
print("All checks passed")
