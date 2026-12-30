"""Where are we?  Reads the files on this machine, so it's right even if the notes are stale.

    python scripts/status.py
"""
import json, pathlib, platform, shutil, subprocess

R = pathlib.Path(__file__).resolve().parent.parent
QUESTIONS = {"gpqa": 198 * 3, "mbpp": 500, "ifeval": 541}
BUILDS = ["original", "plain-q4", "original-again", "bartowski", "official-q4", "sakura", "ours", "c0"]
win = platform.system() == "Windows"

def lines(p):
    if not p.exists(): return 0
    with p.open(encoding="utf-8", errors="replace") as f: return sum(1 for _ in f)
def show(ok, task, text): print(f"[{'x' if ok else ' '}] {task:<4} {text}"); return ok
def exists(*names): return all((R / n).exists() for n in names)

try:
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.used,memory.total", "--format=csv,noheader"], capture_output=True, text=True, timeout=10).stdout.strip() or "none found"
except (OSError, subprocess.TimeoutExpired):
    gpu = "none found"
print(f"Machine: {platform.node()} ({platform.system()})   GPU: {gpu}   Free disk: {shutil.disk_usage(R).free / 1e9:.0f} GB\n")

todo = []
def step(ok, task, text):
    if not show(ok, task, text): todo.append(task)

if win:
    step(any((R / "tools").rglob("llama-server.exe")) if exists("tools") else False, "T23", "llama.cpp downloaded (optional 8 GB check)")
    step(exists("models/ifm/K2-Horizon-4B-Q4_K_M.gguf"), "T23", "official Q4 downloaded")
    done = sorted(p.stem for p in (R / "results/bench").glob("*.json")) if exists("results/bench") else []
    step(bool(done), "T23", "speed tests: " + (", ".join(done) or "none"))
else:
    step(exists("llama.cpp/build/bin/llama-server", ".venv"), "T01", "llama.cpp built, Python ready")
    step(exists("models/source/k2-main-bf16.gguf", "manifest.csv"), "T03", "models downloaded and converted")
    g = R / "results/gate1.txt"
    step(g.exists(), "T03", "Gate 1 check: " + (g.read_text().strip().replace("\n", "\n           ") if g.exists() else "not run"))
    n = {t: lines(R / f"eval/data/{t}.jsonl") for t in QUESTIONS}
    step(n == {"gpqa": 198, "mbpp": 500, "ifeval": 541}, "T06", f"test questions: {n}")
    for b in ("original", "official-q4"):
        c = sum(lines(p) for p in (R / "results/pilot" / b).glob("*.jsonl"))
        step(c >= 120, "T07", f"pilot {b}: {c} of 120 answers")
    step(exists("calib/calib.txt"), "T10", "calibration text")
    made = [b for b in ("plain-q4", "c0", "c1", "c2", "c3", "c4") if exists(f"models/ours/{b}.gguf")]
    step(len(made) == 6, "T11", "builds: " + (", ".join(made) or "none"))
    step(exists("results/drift/table.md"), "T12", "drift table")
    for b in BUILDS:
        c = sum(lines(p) for p in (R / "results/raw" / b).glob("*_run*.jsonl"))
        step(c >= sum(QUESTIONS.values()), "T16" if b in ("ours", "c0") else "T14", f"scored {b}: {c} of {sum(QUESTIONS.values())} answers")
print(f"\nNext unfinished on this machine: {todo[0] if todo else 'nothing left that files can show'}. Details in TASKS.md, latest notes in HANDOFF.md.")
