"""Do two full-size GGUF files hold the same weights?  python same_weights.py A.gguf B.gguf"""
import hashlib, sys
import gguf

def hashes(path):
    return {t.name: hashlib.sha256(t.data.tobytes()).hexdigest() for t in gguf.GGUFReader(path).tensors}

a, b = hashes(sys.argv[1]), hashes(sys.argv[2])
only_one = sorted(set(a) ^ set(b))
diff = [n for n in a if n in b and a[n] != b[n]]
if only_one:
    print("Tensors in only one file:", only_one[:5])
if diff or only_one:
    print(f"DIFFERENT: {len(diff)} of {len(a)} tensors differ, e.g. {diff[:3]}")
else:
    print("SAME WEIGHTS")
