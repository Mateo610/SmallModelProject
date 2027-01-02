"""Learned rounding (AutoRound) that keeps the exact layer types of an existing GGUF.

    LLAMA_CPP_ROOT=llama.cpp PYTHONPATH=llama.cpp/gguf-py .venv-autoround/bin/python scripts/autoround_k2.py \
        --hf models/k2-main --layout models/ours/c1.gguf --out models/ours/c3.gguf

--layout supplies only the type of each layer, so the result is the same size and any gain comes from rounding.
Runs the model's own Python code from the --hf folder (trust_remote_code).
"""
import argparse, json, pathlib, shutil, sys, tempfile
import gguf

ap = argparse.ArgumentParser()
ap.add_argument("--hf", required=True); ap.add_argument("--layout", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--calib", default="calib/calib.txt")
ap.add_argument("--iters", type=int, default=200); ap.add_argument("--nsamples", type=int, default=128)
ap.add_argument("--seqlen", type=int, default=2048); ap.add_argument("--batch-size", type=int, default=8)
ap.add_argument("--device", default="cuda")
a = ap.parse_args()

from auto_round import AutoRound
import auto_round.export.formats.gguf.convert as convert
import auto_round.export.formats.gguf.format as fmt
from transformers import AutoModelForCausalLM, AutoTokenizer

if not (hasattr(fmt, "get_layer_config_by_gguf_format") and hasattr(convert, "_should_keep_recipe_qtype")):
    sys.exit("This AutoRound version works differently inside. Use the version pinned in setup_pablo.sh.")

PART = {"attn_q": "self_attn.q_proj", "attn_k": "self_attn.k_proj", "attn_v": "self_attn.v_proj", "attn_output": "self_attn.o_proj",
        "ffn_gate": "mlp.gate_proj", "ffn_up": "mlp.up_proj", "ffn_down": "mlp.down_proj"}
def types(path):
    return {t.name: t.tensor_type.name for t in gguf.GGUFReader(path).tensors}
want = {}
for name, kind in types(a.layout).items():
    p = name.split(".")
    if "norm" in name: continue
    if p[0] == "blk" and p[2] not in PART: sys.exit(f"Unexpected layer {name}. Add it to PART first.")
    hf = {"token_embd": "model.embed_tokens", "output": "lm_head"}.get(p[0]) or f"model.layers.{p[1]}.{PART[p[2]]}"
    if f"gguf:{kind.lower()}" not in fmt.GGUF_INNER_CONFIG: sys.exit(f"AutoRound can't write {kind} ({name}). Build the layout with K-types only.")
    want[hf] = f"gguf:{kind.lower()}"

def keep_layout(config, *_, **__):
    for hf, kind in want.items():
        inner = fmt.GGUF_INNER_CONFIG[kind]
        config[hf] = {**config.get(hf, {}), "super_bits": None, "super_group_size": None, **inner}
    return config, {}
fmt.get_layer_config_by_gguf_format = keep_layout
convert._should_keep_recipe_qtype = lambda *_, **__: False       # don't swap our smaller types for its own larger ones

tok = AutoTokenizer.from_pretrained(a.hf, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(a.hf, trust_remote_code=True, dtype="auto")
if model._tied_weights_keys is None: model._tied_weights_keys = {}      # K2 shares no layers and leaves this empty, which crashes AutoRound
missing = sorted(set(want) - {n for n, _ in model.named_modules()})
if missing: sys.exit(f"Layer names don't match the model: {missing[:3]}")

ids = tok(pathlib.Path(a.calib).read_text(encoding="utf-8"), add_special_tokens=False)["input_ids"]
step = a.seqlen + 64                                             # a little spare, because short samples get dropped
rows = [{"text": tok.decode(ids[i:i + step])} for i in range(0, len(ids) - step + 1, step)]
print(f"{len(rows)} calibration windows of {a.seqlen} tokens")
if len(rows) < a.nsamples: sys.exit(f"Need {a.nsamples} windows. Run calib/make_text.py with a larger --calib.")

with tempfile.TemporaryDirectory(dir=pathlib.Path(a.out).resolve().parent) as tmp:
    data = pathlib.Path(tmp) / "calib.json"; data.write_text(json.dumps(rows), encoding="utf-8")
    ar = AutoRound(model, tok, scheme="GGUF:Q4_K_M", iters=a.iters, nsamples=a.nsamples, seqlen=a.seqlen, batch_size=a.batch_size,
                   dataset=str(data), device_map=a.device, enable_alg_ext=True)
    ar.quantize_and_save(f"{tmp}/out", format="gguf:q4_k_m")
    made = list(pathlib.Path(tmp).rglob("*.gguf"))
    if len(made) != 1: sys.exit(f"Expected one GGUF, found {len(made)}")
    old, new = types(a.layout), types(made[0])
    wrong = {n: (old[n], new.get(n)) for n in old if old[n] != new.get(n)}
    if wrong: sys.exit(f"Layer types changed, so the comparison wouldn't be fair: {dict(list(wrong.items())[:3])}")
    shutil.move(made[0], a.out)
print("Wrote", a.out)
