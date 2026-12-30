"""Rebuild a Hugging Face folder from a full-size (BF16) K2-Horizon GGUF.

AutoRound needs the Hugging Face format, but the weights Sakura used are only published as a GGUF.
    python scripts/gguf_to_hf.py --gguf models/ifm/K2-Horizon-4B-BF16.gguf --like models/k2-main --out models/k2-ifm
Check it: convert the result back and run same_weights.py on the two files (vs_sakura.sh does this).
"""
import argparse, json, pathlib, shutil
import gguf, numpy as np, torch
from safetensors.torch import save_file

ap = argparse.ArgumentParser()
for x in ("gguf", "like", "out"): ap.add_argument(f"--{x}", required=True)
a = ap.parse_args()
like, out = pathlib.Path(a.like), pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
PART = {"attn_q": "self_attn.q_proj", "attn_k": "self_attn.k_proj", "attn_v": "self_attn.v_proj", "attn_output": "self_attn.o_proj", "ffn_gate": "mlp.gate_proj",
        "ffn_up": "mlp.up_proj", "ffn_down": "mlp.down_proj", "attn_norm": "input_layernorm", "ffn_norm": "post_attention_layernorm"}
TOP = {"token_embd": "model.embed_tokens", "output": "lm_head", "output_norm": "model.norm"}
tensors = {}
for t in gguf.GGUFReader(a.gguf).tensors:
    p = t.name.split(".")
    name = (TOP[p[0]] if p[0] in TOP else f"model.layers.{p[1]}.{PART[p[2]]}") + ".weight"
    shape = [int(x) for x in reversed(t.shape)]
    raw = np.array(t.data).reshape(-1)
    if t.tensor_type == gguf.GGMLQuantizationType.BF16:
        tensors[name] = torch.from_numpy(raw.view(np.int16).copy()).view(torch.bfloat16).reshape(shape)
    elif t.tensor_type == gguf.GGMLQuantizationType.F32:
        x = torch.from_numpy(raw.astype(np.float32)).reshape(shape); half = x.to(torch.bfloat16)
        tensors[name] = half if torch.equal(half.float(), x) else x          # never lose precision
    else: raise SystemExit(f"{t.name} is {t.tensor_type.name}. This needs a full-size BF16 file.")
index = like / "model.safetensors.index.json"
if index.exists():
    expect = set(json.loads(index.read_text())["weight_map"])
    if expect != set(tensors): raise SystemExit(f"Tensor names don't match {like}: {sorted(expect ^ set(tensors))[:4]}")
for f in like.iterdir():
    if f.is_file() and "safetensors" not in f.name: shutil.copy(f, out / f.name)
save_file(tensors, out / "model.safetensors", metadata={"format": "pt"})
print("Wrote", out)
