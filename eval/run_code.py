"""Reads {id: {setup, code, tests}} on stdin, writes {id: passed} on stdout. Run inside mark_mbpp.sh's container."""
import concurrent.futures as cf, json, os, secrets, signal, subprocess, sys, tempfile

def passed(job):
    token = secrets.token_hex(8)       # code that exits early can't fake a pass
    src = "\n".join([job["setup"] or "", job["code"], *job["tests"], f"print({token!r})"])
    with tempfile.TemporaryDirectory() as d, open(os.path.join(d, "out"), "w+", errors="replace") as out:
        with open(os.path.join(d, "a.py"), "w", encoding="utf-8", errors="replace") as f:
            f.write(src)
        p = subprocess.Popen([sys.executable, "-I", "a.py"], cwd=d, stdin=subprocess.DEVNULL, stdout=out,
                             stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            code = p.wait(timeout=15)
        except subprocess.TimeoutExpired:
            code = None
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
        p.wait()
        if code != 0: return False
        out.seek(max(0, out.seek(0, 2) - 200))
        return out.read().rstrip().endswith(token)

jobs = json.load(sys.stdin)
with cf.ThreadPoolExecutor(4) as ex:
    json.dump(dict(zip(jobs, ex.map(passed, jobs.values()))), sys.stdout)
