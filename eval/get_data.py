"""Download the three tests into eval/data (never committed).

GPQA is gated: accept its terms at https://huggingface.co/datasets/Idavidrein/gpqa, then `hf auth login`.
"""
import json, pathlib
from datasets import load_dataset

OUT = pathlib.Path(__file__).resolve().parent / "data"
OUT.mkdir(exist_ok=True)

def save(name, rows, expected):
    with (OUT / f"{name}.jsonl").open("w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(f"{name}: {len(rows)} questions" + ("" if len(rows) == expected else f"  <-- expected {expected}, check this"))

save("mbpp", [{"id": f"mbpp-{r['task_id']}", "prompt": r["text"], "tests": r["test_list"], "setup": r["test_setup_code"]}
              for r in load_dataset("google-research-datasets/mbpp", "full", split="test")], 500)
save("ifeval", [{"id": f"ifeval-{r['key']}", "prompt": r["prompt"], "instruction_id_list": r["instruction_id_list"],
                 "kwargs": [{k: v for k, v in kw.items() if v is not None} for kw in r["kwargs"]]}
                for r in load_dataset("google/IFEval", split="train")], 541)
save("gpqa", [{"id": f"gpqa-{r['Record ID']}", "prompt": r["Question"].strip(),
               "choices": [r[k].strip() for k in ("Correct Answer", "Incorrect Answer 1", "Incorrect Answer 2", "Incorrect Answer 3")]}
              for r in load_dataset("Idavidrein/gpqa", "gpqa_diamond", split="train")], 198)
