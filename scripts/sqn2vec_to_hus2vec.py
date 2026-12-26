#!/usr/bin/env python3
"""Convert a Sqn2Vec dataset (label<TAB>symbol symbol ...) into HUS2Vec input files.

Every symbol becomes a one-item itemset, in order. Utilities are synthetic because
Sqn2Vec data carries none:
  --utility unit    every occurrence has utility 1;
  --utility random  a fixed unit profit per symbol in [1, profit-max] times a quantity in
                    [1, qty-max] per occurrence (seeded; the usual HUSPM benchmark
                    convention, unrelated to the data);
  --utility idf     unit profit = the symbol's inverse document frequency scaled to 1..10,
                    max(1, round(10 * ln(N / df) / ln(N))), quantity 1: rare symbols are
                    worth more. Deterministic, label-free, and derived from the data.

usage: sqn2vec_to_hus2vec.py <sqn2vec.txt> <out-dir> <name> [--utility unit|random|idf] [--seed 1]
"""
import math
import os
import random
import sys


def main():
    args = sys.argv[1:]
    utility = "unit"
    seed = 1
    profit_max, qty_max = 10, 5
    if "--utility" in args:
        i = args.index("--utility"); utility = args[i + 1]; del args[i:i + 2]
    if "--seed" in args:
        i = args.index("--seed"); seed = int(args[i + 1]); del args[i:i + 2]
    src, out_dir, name = args
    os.makedirs(out_dir, exist_ok=True)
    rnd = random.Random(seed)
    profit = {}
    n = 0
    rows = []
    for line in open(src):
        line = line.rstrip("\n")
        if line.strip():
            label, _, content = line.partition("\t")
            rows.append((label, content.split()))
    # integer symbols keep their value (+1, items are >= 1); word symbols (news, webkb) are
    # numbered in order of first appearance and the mapping is written to <name>_symbols.txt
    numeric = all(s.lstrip("-").isdigit() for _, symbols in rows for s in symbols)
    ids = {}
    df = {}
    if utility == "idf":
        for _, symbols in rows:
            for s in set(symbols):
                df[s] = df.get(s, 0) + 1
    with open(os.path.join(out_dir, name + "_seq.txt"), "w") as seq_w, \
            open(os.path.join(out_dir, name + "_class.txt"), "w") as cls_w:
        for label, symbols in rows:
            parts, su = [], 0
            for s in symbols:
                item = int(s) + 1 if numeric else ids.setdefault(s, len(ids) + 1)
                if utility == "unit":
                    u = 1
                elif utility == "idf":
                    u = max(1, int(round(10 * math.log(len(rows) / df[s]) / math.log(len(rows)))))
                else:
                    if item not in profit:
                        profit[item] = rnd.randint(1, profit_max)
                    u = profit[item] * rnd.randint(1, qty_max)
                su += u
                parts.append(f"{item}[{u}] -1")
            seq_w.write(" ".join(parts) + f" -2 SUtility:{su}\n")
            cls_w.write(label + "\n")
            n += 1
    if not numeric:
        with open(os.path.join(out_dir, name + "_symbols.txt"), "w") as f:
            f.writelines(f"{i}\t{s}\n" for s, i in ids.items())
    print(f"wrote {n} sequences to {out_dir}/{name}_seq.txt and {name}_class.txt (utility={utility})")


if __name__ == "__main__":
    main()
