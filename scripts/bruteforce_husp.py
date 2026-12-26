#!/usr/bin/env python3
"""Brute-force HUSP reference used to verify hus2vec.HUSPMiner on small databases.

It enumerates every sequential pattern that occurs in the database (growing by
I- and S-extension with *every* item, pruning only patterns with zero support,
which is exact) up to --max-length, computes u(t) as the sum over sequences of
the maximum instance utility, and compares the set {u(t) >= minutil} with the
patterns written by HUS2Vec.

usage: bruteforce_husp.py <name>.zip <name>_husp.txt <minutil> [--max-length L] [--gap G]
       [--minsup N | --pattern-support N]
"""
import sys
from functools import lru_cache

from hus2vec_files import read, sequence_file


def load(path):
    db = []
    for line in read(sequence_file(path)):
        line = line.strip()
        if not line or line[0] in "#%@":
            continue
        seq, cur = [], {}
        for tok in line.split():
            if tok == "-2":
                break
            if tok == "-1":
                if cur:
                    seq.append(dict(sorted(cur.items())))
                    cur = {}
                continue
            if tok.startswith("SUtility"):
                continue
            item, util = tok[:-1].split("[")
            cur[int(item)] = cur.get(int(item), 0) + int(util)
        if cur:
            seq.append(dict(sorted(cur.items())))
        db.append(seq)
    return db


def pattern_utility(pat, seq, gap=0):
    """max instance utility of pat (tuple of tuples) in seq (list of dicts), or None.

    With gap > 0, consecutive pattern itemsets must be matched to itemsets at most `gap`
    indices apart (1 = adjacent).
    """
    m = len(seq)

    @lru_cache(maxsize=None)
    def best(a, k):
        # best utility matching pat[a:] into seq[k:], where pat[a] may use itemsets k..limit
        if a == len(pat):
            return 0
        limit = m - 1 if (a == 0 or gap <= 0) else min(m - 1, k - 1 + gap)
        res = None
        for kk in range(k, limit + 1):
            X = seq[kk]
            if all(i in X for i in pat[a]):
                rest = best(a + 1, kk + 1)
                if rest is not None:
                    v = sum(X[i] for i in pat[a]) + rest
                    if res is None or v > res:
                        res = v
        return res

    return best(0, 0)


def main():
    args = sys.argv[1:]
    max_len = 4
    gap = 0
    if "--max-length" in args:
        i = args.index("--max-length")
        max_len = int(args[i + 1])
        del args[i:i + 2]
    if "--gap" in args:
        i = args.index("--gap")
        gap = int(args[i + 1])
        del args[i:i + 2]
    minsup = 0
    if "--minsup" in args:
        i = args.index("--minsup")
        minsup = int(args[i + 1])
        del args[i:i + 2]
    floor = 0
    if "--pattern-support" in args:  # utility mode with a support floor: u >= minutil and sup >= floor
        i = args.index("--pattern-support")
        floor = int(args[i + 1])
        del args[i:i + 2]
    seq_path, husp_path, minutil = sequence_file(args[0]), args[1], int(args[2])
    db = load(seq_path)
    items = sorted({i for s in db for X in s for i in X})

    def occ(pat):
        total, sup = 0, 0
        for s in db:
            u = pattern_utility(pat, s, gap)
            if u is not None:
                total += u
                sup += 1
        return total, sup

    found = {}
    frontier = [((i,),) for i in items]
    length = 1
    while frontier and length <= max_len:
        nxt = []
        for pat in frontier:
            total, sup = occ(pat)
            if sup == 0:
                continue
            if (sup >= minsup) if minsup > 0 else (total >= minutil and sup >= floor):
                found[pat] = (total, sup)
            if length == max_len:
                continue
            last = pat[-1]
            for i in items:
                if i > last[-1]:
                    nxt.append(pat[:-1] + (last + (i,),))
                nxt.append(pat + ((i,),))
        frontier = nxt
        length += 1

    mined = {}
    for line in read(husp_path):
        line = line.strip()
        if not line:
            continue
        body, meta = line.split("#UTIL:")
        util, sup = meta.split("#SUP:")
        sets, cur = [], []
        for tok in body.split():
            if tok == "-1":
                if cur:
                    sets.append(tuple(cur))
                    cur = []
            else:
                cur.append(int(tok))
        if cur:
            sets.append(tuple(cur))
        pat = tuple(sets)
        if sum(len(s) for s in pat) <= max_len:
            mined[pat] = (int(util), int(sup))

    missing = sorted(set(found) - set(mined))
    extra = sorted(set(mined) - set(found))
    wrong = sorted(p for p in set(found) & set(mined) if found[p] != mined[p])
    print(f"brute force: {len(found)} HUSPs (max length {max_len}, gap {gap or 'none'}); miner: {len(mined)}")
    print(f"missing from miner: {len(missing)}  extra in miner: {len(extra)}  utility/support mismatch: {len(wrong)}")
    for p in missing[:10]:
        print("  missing", p, found[p])
    for p in extra[:10]:
        print("  extra  ", p, mined[p])
    for p in wrong[:10]:
        print("  wrong  ", p, "bf", found[p], "miner", mined[p])
    ok = not missing and not extra and not wrong
    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
