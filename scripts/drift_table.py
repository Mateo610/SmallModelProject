"""Turn the drift logs into a Markdown table, best first."""
import os, pathlib, re

D = pathlib.Path(__file__).resolve().parent.parent / os.environ.get("DRIFT_DIR", "results/drift")
TEXTS = ["reasoning", "code", "instructions"]
rows = {}
for log in D.glob("*__*.log"):
    build, text = log.stem.rsplit("__", 1)
    s = log.read_text(errors="replace")
    kld = re.search(r"^Mean\s+KLD:\s*([-\d.]+)\s*±\s*([\d.]+)", s, re.M)
    top = re.search(r"^Same top p:\s*([\d.]+)", s, re.M)
    if not kld or not top:
        raise SystemExit(f"No result in {log}. Open it to see why.")
    rows.setdefault(build, {})[text] = (float(kld[1]), float(kld[2]), float(top[1]))
out = ["| Build | " + " | ".join(f"Drift, {t}" for t in TEXTS) + " | **Mean** | ± | Same top word |", "|---|" + "---|" * 6]
full = {b: r for b, r in rows.items() if len(r) == len(TEXTS)}
for b, r in sorted(full.items(), key=lambda x: sum(v[0] for v in x[1].values())):
    v = [r[t] for t in TEXTS]
    err = sum(x[1] ** 2 for x in v) ** 0.5 / len(v)
    out.append(f"| {b} | " + " | ".join(f"{x[0]:.5f}" for x in v) + f" | **{sum(x[0] for x in v)/3:.5f}** | {err:.5f} | {sum(x[2] for x in v)/3:.1f}% |")
(D / "table.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
