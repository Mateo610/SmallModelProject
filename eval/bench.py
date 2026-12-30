"""Speed and GPU memory for one build. Close everything else on the card first.

    python eval/bench.py --model models/ours/c2.gguf --ctx 8192
    add --compress-kv for the 32K stretch test

model_gpu_mib is what this build added to the card, so a 24 GB card can show whether it fits in 8 GB.
"""
import argparse, json, pathlib, statistics, subprocess, sys, threading, time
import requests

def gpu_mib():
    try:
        o = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10)
        return int(o.stdout.split()[0])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None

ap = argparse.ArgumentParser()
ap.add_argument("--server", default="llama.cpp/build/bin/llama-server"); ap.add_argument("--model", required=True)
ap.add_argument("--ctx", type=int, default=8192); ap.add_argument("--reps", type=int, default=5)
ap.add_argument("--gen", type=int, default=512); ap.add_argument("--port", type=int, default=8091)
ap.add_argument("--limit-mib", type=int, default=7000, help="8 GB card minus about 1 GB for the desktop")
ap.add_argument("--compress-kv", action="store_true"); ap.add_argument("--machine", default=sys.platform)
a = ap.parse_args()

before, peak, stop = gpu_mib(), 0, threading.Event()
def watch():
    global peak
    while not stop.is_set():
        peak = max(peak, gpu_mib() or 0); time.sleep(0.5)

name = pathlib.Path(a.model).stem
out = pathlib.Path(__file__).resolve().parent.parent / "results/bench"; out.mkdir(parents=True, exist_ok=True)
tag = f"{name}_{a.machine}_{a.ctx}{'_q8kv' if a.compress_kv else ''}"
log = (out / f"{tag}.log").open("w")
cmd = [a.server, "-m", a.model, "-ngl", "all", "-fit", "off", "-c", str(a.ctx), "-np", "1", "--port", str(a.port)]
if a.compress_kv: cmd += ["-ctk", "q8_0", "-ctv", "q8_0"]
proc = subprocess.Popen(cmd, stdout=log, stderr=log)
url = f"http://127.0.0.1:{a.port}"
threading.Thread(target=watch, daemon=True).start()
rows = []
try:
    for _ in range(300):
        if proc.poll() is not None: raise SystemExit(f"Server stopped while loading. See {log.name}")
        try:
            if requests.get(url + "/health", timeout=2).ok: break
        except requests.RequestException: pass
        time.sleep(1)
    else: raise SystemExit("Server did not start in time")
    words = "The quick brown fox jumps over the lazy dog near the old river bank. " * (a.ctx // 8)
    toks = requests.post(url + "/tokenize", json={"content": words}, timeout=60).json()["tokens"]
    def go(n_prompt, n_gen):
        r = requests.post(url + "/completion", json={"prompt": toks[:n_prompt], "n_predict": n_gen, "ignore_eos": True,
                          "cache_prompt": False, "temperature": 0}, timeout=3600)
        r.raise_for_status(); t = r.json()["timings"]
        return t["prompt_per_second"], t["predicted_per_second"], (t["prompt_ms"] + t["predicted_ms"] / max(t["predicted_n"], 1)) / 1000
    go(64, 8)                                                       # warm-up
    rows = [go(min(2048, a.ctx - a.gen - 8), a.gen) for _ in range(a.reps)]
    go(a.ctx - 72, 64)                                              # fill the whole context once
    filled = proc.poll() is None
except requests.RequestException as e:
    filled = False; print("FAILED:", e, "- see", log.name)
finally:
    stop.set(); proc.terminate(); proc.wait(30); log.close()
if rows:
    med = [statistics.median(c) for c in zip(*rows)]
    used = peak - before if peak and before is not None else None
    if before and before > 1500: print(f"WARNING: {before} MiB was already in use. Another job will distort these numbers.")
    res = {"build": name, "machine": a.machine, "ctx": a.ctx, "compressed_kv": a.compress_kv, "full_context_ok": filled,
           "model_gpu_mib": used, "fits_8gb": None if used is None else used <= a.limit_mib, "peak_gpu_mib": peak or None, "gpu_mib_before": before, "prompt_tps": round(med[0], 1), "gen_tps": round(med[1], 1), "first_token_s": round(med[2], 3)}
    (out / f"{tag}.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
sys.exit(0 if rows and filled else 1)
