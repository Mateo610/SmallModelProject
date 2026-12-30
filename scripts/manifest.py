"""List every model file with its size, weight-only size and SHA-256 in manifest.csv."""
import csv, hashlib, pathlib
import gguf

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "manifest.csv"
FIELDS = ["file", "bytes", "weights_mib", "sha256"]
old = {}
if OUT.exists():
    with OUT.open(newline="") as f:
        old = {r["file"]: r for r in csv.DictReader(f)}
rows = []
for p in sorted((ROOT / "models").rglob("*.gguf")):
    name, size = p.relative_to(ROOT).as_posix(), p.stat().st_size
    if name in old and old[name]["bytes"] == str(size) and p.stat().st_mtime < OUT.stat().st_mtime:
        rows.append(old[name]); continue
    h = hashlib.sha256()
    with p.open("rb") as f:
        while chunk := f.read(1 << 24):
            h.update(chunk)
    mib = sum(int(t.n_bytes) for t in gguf.GGUFReader(p).tensors) / 2**20
    rows.append({"file": name, "bytes": size, "weights_mib": f"{mib:.2f}", "sha256": h.hexdigest()})
with OUT.open("w", newline="") as f:
    w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['weights_mib']:>10} MiB  {r['sha256'][:12]}  {r['file']}")
