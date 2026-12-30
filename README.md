# SmallModelProject

Building a better 4-bit version of [K2-Horizon-3.7B](https://huggingface.co/IFM/K2-Horizon-3.7B) that runs on an 8 GB graphics card.

**The problem:** IFM's own tests show the official 4-bit file dropping from 73.2 to 66.3 on average.
**Our goal:** win back at least half of that at the same file size, and publish every score.

| | |
|---|---|
| **Status** | Phase 1: setup |
| **Plan** | [PLAN.md](PLAN.md) |
| **Next task** | [TASKS.md](TASKS.md) |
| **Using Claude?** | Open this folder and say "pick up where we left off" |
| **Results** | Coming soon |

## Start here

**Linux, 24 GB card (Pablo).** Needs the CUDA toolkit, Docker and about 100 GB free.
```bash
scripts/setup_pablo.sh
source .venv/bin/activate && hf auth login
scripts/download.sh
```

**Windows, 8 GB card.** Needs Git, Python 3 and a current NVIDIA driver.
```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_windows.ps1
```

**Check the scoring code**
```bash
python tests/test_marking.py
```
