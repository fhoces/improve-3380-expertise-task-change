"""Vectors of all tasks from the free model all-MiniLM-L6-v2, run on this machine. Unit length.  usage: python3 code/embed.py"""
import json, os, re, sys, unicodedata
import numpy as np, onnxruntime as ort
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import H, I, need, dot, onet
def pieces(text, voc):
    t = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn"); out = []
    for w in re.findall(r"\w+|[^\w\s]", t):
        a, sub = 0, []
        while a < len(w):
            b = len(w)
            while b > a and (("##" if a else "") + w[a:b]) not in voc: b -= 1
            if b == a: sub = ["[UNK]"]; break
            sub.append(("##" if a else "") + w[a:b]); a = b
        out += sub
    return [voc["[CLS]"]] + [voc[p] for p in out][:254] + [voc["[SEP]"]]
def embed(texts, batch=64):
    M = f"{I}/model"; voc = {w.rstrip("\n"): i for i, w in enumerate(open(need(f"{M}/vocab.txt"), encoding="utf-8"))}
    s = ort.InferenceSession(need(f"{M}/onnx_model.onnx")); ids = [pieces(t, voc) for t in texts]; order = np.argsort([len(i) for i in ids]); V = np.zeros((len(ids), 384), np.float32)
    for a in range(0, len(ids), batch):
        k = order[a:a + batch]; n = max(len(ids[i]) for i in k); x = np.zeros((len(k), n), np.int64); m = np.zeros_like(x)
        for r, i in enumerate(k): x[r, :len(ids[i])] = ids[i]; m[r, :len(ids[i])] = 1
        h = s.run(None, {"input_ids": x, "attention_mask": m, "token_type_ids": np.zeros_like(x)})[0]
        v = (h * m[..., None]).sum(1) / m.sum(1, keepdims=True); V[k] = v / np.linalg.norm(v, axis=1, keepdims=True)
    return V
if __name__ == "__main__":
    t = sorted(set(dot(False).task) | set(onet(None)[0].task)); os.makedirs(f"{H}/work", exist_ok=True)
    np.save(f"{H}/work/vectors.npy", embed(t)); json.dump(t, open(f"{H}/work/tasks.json", "w")); print(len(t), "tasks")
