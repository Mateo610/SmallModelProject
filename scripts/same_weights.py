"""Do two full-size GGUF files hold the same weights?  python scripts/same_weights.py A.gguf B.gguf

SAME WEIGHTS          identical
DIFFERENT TRAINING    same layout, different numbers: a different version of the model
DIFFERENT LAYOUT      names, shapes or number formats don't line up: can't tell, look closer
"""
import sys
import numpy as np
import gguf

def load(path):
    return {t.name: t for t in gguf.GGUFReader(path).tensors}

def floats(t):
    raw = np.ascontiguousarray(t.data).reshape(-1)[: 4_000_000]      # a sample is enough to size the change
    if t.tensor_type == gguf.GGMLQuantizationType.BF16:
        return (raw.view(np.uint16).astype(np.uint32) << 16).view(np.float32)
    return raw.astype(np.float32)

a, b = load(sys.argv[1]), load(sys.argv[2])
only_one = sorted(set(a) ^ set(b))
layout = [n for n in a if n in b and (list(a[n].shape) != list(b[n].shape) or a[n].tensor_type != b[n].tensor_type)]
if only_one or layout:
    print(f"DIFFERENT LAYOUT: {len(only_one)} tensors in only one file {only_one[:3]}, {len(layout)} with another shape or format {layout[:3]}")
    sys.exit()
diff = [n for n in a if not np.array_equal(a[n].data, b[n].data)]
if not diff:
    print("SAME WEIGHTS")
else:
    rel = []
    for n in diff:
        x, y = floats(a[n]), floats(b[n])
        rel.append(float(np.linalg.norm(x - y) / (np.linalg.norm(x) + 1e-12)))
    print(f"DIFFERENT TRAINING: {len(diff)} of {len(a)} tensors differ, typical change {100 * np.median(rel):.3f}%, e.g. {diff[:3]}")
