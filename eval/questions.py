"""The three tests: how to read an answer and how to mark it."""
import random, re

LETTERS = "ABCD"

def gpqa_prompt(row, run):
    """Answer order changes per run but is identical for every build."""
    order = list(range(4))
    random.Random(f"{row['id']}-{run}").shuffle(order)
    opts = [row["choices"][i] for i in order]           # choices[0] is the correct one
    body = "\n".join(f"({l}) {o}" for l, o in zip(LETTERS, opts))
    text = (f"{row['prompt']}\n\n{body}\n\nThink it through, then finish with one line in exactly this form:\n"
            "The answer is (X)")
    return text, LETTERS[order.index(0)]

def gpqa_read(text):
    text = text.replace("*", "")
    hits = re.findall(r"(?i:answer\s+is)\s*:?\s*\$?\s*(?:\\(?:boxed|text|mathrm)\{)*\(?\s*([ABCD])(?![A-Za-z])", text)
    return hits[-1] if hits else None

def mbpp_prompt(row, run):
    return (f"Write Python code for this task:\n{row['prompt']}\n\nIt must pass these tests:\n"
            + "\n".join(row["tests"]) + "\n\nGive the full solution in one ```python code block."), None

def mbpp_read(text):
    blocks = re.findall(r"```(?:python|py)?[ \t]*\r?\n(.*?)```", text, re.S | re.I)
    return blocks[-1].strip() if blocks and blocks[-1].strip() else None

def ifeval_prompt(row, run):
    return row["prompt"], None

def ifeval_read(text):
    return text if text.strip() else None

def ifeval_mark(row, text):
    from lm_eval.tasks.ifeval.utils import process_results
    doc = {"key": row["id"], "prompt": row["prompt"], "instruction_id_list": row["instruction_id_list"], "kwargs": row["kwargs"]}
    return bool(process_results(doc, [text])["prompt_level_strict_acc"])

TESTS = {
    "gpqa": {"prompt": gpqa_prompt, "read": gpqa_read, "runs": 3, "deep": 5},
    "mbpp": {"prompt": mbpp_prompt, "read": mbpp_read, "runs": 1, "deep": 3},
    "ifeval": {"prompt": ifeval_prompt, "read": ifeval_read, "runs": 1, "deep": 3},
}
