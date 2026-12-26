#!/usr/bin/env python3
"""New sequences: patterns and vectors are learned on the training split only, and the
test sequences are mapped with them (inductive protocol).

For every repeated stratified split:
  1. the miner runs on the training sequences only, which also give the minimum utility (the
     elbow method or a share of their total utility), producing patterns and sparse training vectors;
  2. test sequences are matched against those patterns in Python (exact maximum-utility
     matching, gap-aware) to obtain sparse test vectors with the same weighting;
  3. HUS2Vec-F: a test sequence gets its vectors by the same sum of token vectors as a training
     sequence. The PV-DBOW models (sep, sim) infer test documents with frozen token vectors
     (gensim infer_vector, or PVDBOW.infer);
  4. a linear SVM (C = 0.1) is trained on the training vectors and scored on the test vectors.

The transductive counterpart (mine and embed on all sequences, then split) is computed on
the identical splits so the two protocols can be compared with paired tests.

usage: hus2vec_inductive.py --seq <name>.zip [--minutil-ratio 0.005] [--max-length 5] [--gap 0]
         [--support-floor 0] [--jobs 1]
         [--runs 10] [--test-size 0.1] [--dim 128] [--epochs 50] [--backend gensim]
         [--models sparse:binary,sparse:tfidf,sep:none,sim:none,sim:weight,fused:none] [--out-dir DIR]
fused:none is HUS2Vec-F (hus2vec_represent.py) with its own classifier: vocabulary, supports, scales, octiles and the
decision about the utility-level vector come from the training split. fused:nolearn is the same without learned vectors.
Representations stored in inductive_runs.csv and not named in --models are kept. Every finished split is saved in its run folder, so the
same command continues a run that was stopped; the saved splits are removed when the table is written.
"""
import argparse
import csv
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bruteforce_husp import load as load_itemsets, pattern_utility  # noqa: E402
from hus2vec_classify import SVM_C, macro_prf, make_svm, paired_tests, stratified_split  # noqa: E402
from hus2vec_elbow import SETTINGS, select, statistic  # noqa: E402
from hus2vec_files import folder, read, sequence_file  # noqa: E402
from hus2vec_io import load_labels, load_pattern_rows, load_vectors  # noqa: E402
from hus2vec_represent import FusedRepresentation, FusedSVM, pattern_utilities, read_patterns  # noqa: E402
from pvdbow import PVDBOW  # noqa: E402

np.seterr(all="ignore")
SAVED = "scores.json"


def sh(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def write_subset(lines, labels, idx, seq_path, cls_path):
    with open(seq_path, "w") as f, open(cls_path, "w") as g:
        for i in idx:
            f.write(lines[i])
            g.write(labels[i] + "\n")


def read_features(path):
    """features file -> list of (fid, pattern tuple of tuples, utility, support), fid ascending."""
    feats = []
    with read(path) as f:
        next(f)
        for line in f:
            fid, pat, util, sup, *_ = line.rstrip("\n").split("\t")
            sets, cur = [], []
            for tok in pat.split():
                if tok == "-1":
                    if cur:
                        sets.append(tuple(cur))
                        cur = []
                else:
                    cur.append(int(tok))
            if cur:
                sets.append(tuple(cur))
            feats.append((int(fid), tuple(sets), int(util), int(sup)))
    return feats


def match_rows(seqs, feats, gap, n_train, weight):
    """sparse rows [(fid, value)] for unseen sequences under the HUSEmbedder weighting."""
    rows = []
    needed = [frozenset(i for Y in pat for i in Y) for _, pat, _, _ in feats]
    for seq in seqs:
        su = float(sum(sum(X.values()) for X in seq)) or 1.0
        present = {i for X in seq for i in X}
        row = []
        for (fid, pat, _, sup), items in zip(feats, needed):
            if not items <= present:
                continue  # an item of the pattern is missing: no instance, skip the exact matcher
            u = pattern_utility(pat, seq, gap)
            if u is None:
                continue
            if weight == "binary":
                v = 1.0
            elif weight == "utility":
                v = float(u)
            elif weight == "share":
                v = u / su
            else:
                v = (u / su) * math.log(1.0 + n_train / sup)
            row.append((fid, v))
        rows.append(row)
    return rows


def rows_to_matrix(rows, dim):
    X = np.zeros((len(rows), dim))
    for i, row in enumerate(rows):
        for f, v in row:
            X[i, f - 1] = v
    return X


def item_docs(seqs):
    docs, w = [], []
    for seq in seqs:
        toks, ws = [], []
        su = float(sum(sum(X.values()) for X in seq)) or 1.0
        for X in seq:
            for it, u in X.items():
                toks.append(f"i{it}")
                ws.append(u / su)
        docs.append(toks)
        w.append(ws)
    return docs, w


def pattern_docs(rows):
    return [[f"p{f}" for f, _ in row] for row in rows], [[v for _, v in row] for row in rows]


def scale(weights, mean):
    return [[w / mean for w in row] for row in weights] if mean > 0 else [[1.0 for _ in row] for row in weights]


class Model:
    """PV-DBOW with train/infer for either backend."""

    def __init__(self, a, backend):
        self.a = a
        self.backend = backend

    def fit(self, docs, weights):
        a = self.a
        if self.backend == "gensim":
            from gensim.models import Doc2Vec
            from gensim.models.doc2vec import TaggedDocument
            tagged = [TaggedDocument(d, [i]) for i, d in enumerate(docs)]
            self.m = Doc2Vec(vector_size=a.dim, min_count=0, dm=0, epochs=a.epochs, negative=5, sample=1e-3,
                             alpha=0.025, min_alpha=1e-4, seed=a.seed, workers=1)
            self.m.build_vocab(tagged)
            self.m.train(tagged, total_examples=self.m.corpus_count, epochs=self.m.epochs)
            self.train_vecs = np.vstack([self.m.dv[i] for i in range(len(docs))])
        else:
            self.m = PVDBOW(dim=a.dim, epochs=a.epochs, negative=5, seed=a.seed).fit(docs, weights)
            self.train_vecs = self.m.docvecs
        return self

    def infer(self, docs, weights):
        if self.backend == "gensim":
            import gensim.utils
            gensim.utils.default_prng = np.random.default_rng(self.a.seed)  # the start vectors of empty documents, which have no seed otherwise
            return np.vstack([self.m.infer_vector(d, epochs=self.a.epochs) for d in docs])
        return self.m.infer(docs, weights)


class FoldModels:
    """PV-DBOW models of one split, trained when first asked for and shared by the representations."""

    def __init__(self, a, tr_seqs, te_seqs, tr_rows, te_rows):
        self.a = a
        self.train = {"items": item_docs(tr_seqs), "patterns": pattern_docs(tr_rows)}
        self.test = {"items": item_docs(te_seqs), "patterns": pattern_docs(te_rows)}
        self.cache = {}

    def documents(self, source, mode):
        """(training docs, weights, test docs, weights); weights are scaled by the training mean."""
        (td, tw), (ed, ew) = self.train[source], self.test[source]
        if mode == "none":
            return td, [[1.0] * len(d) for d in td], ed, [[1.0] * len(d) for d in ed]
        flat = [w for r in tw for w in r]
        mean = float(np.mean(flat)) if flat else 1.0
        tw, ew = scale(tw, mean), scale(ew, mean)
        if mode == "repeat":
            td, ed = ([[t for t, x in zip(d, w) for _ in range(max(1, int(round(3.0 * x))))] for d, w in zip(docs, ws)]
                      for docs, ws in ((td, tw), (ed, ew)))
            return td, [[1.0] * len(d) for d in td], ed, [[1.0] * len(d) for d in ed]
        return td, tw, ed, ew

    def vectors(self, source, mode):
        """(training vectors, test vectors) of the model on items, patterns or both (`joint`)."""
        if (source, mode) not in self.cache:
            parts = [self.documents(x, mode) for x in (("items", "patterns") if source == "joint" else (source,))]
            td, tw, ed, ew = ([sum(rows, []) for rows in zip(*column)] for column in zip(*parts))
            m = Model(self.a, "numpy" if mode == "weight" else self.a.backend).fit(td, tw)
            self.cache[source, mode] = m.train_vecs, m.infer(ed, ew)
        return self.cache[source, mode]


def learned_vectors(spec, models):
    model, mode = spec.split(":")
    if model == "sep":
        (it, ie), (pt, pe) = models.vectors("items", mode), models.vectors("patterns", mode)
        return (it + pt) / 2, (ie + pe) / 2
    return models.vectors("joint" if model == "sim" else model, mode)


def fused_vectors(a, mode, tr_seqs, te_seqs, tr_rows, feats):
    """HUS2Vec-F learned on the training sequences and applied to both parts."""
    sup = np.array([f[3] for f in feats], dtype=float)
    tr_u = pattern_utilities(tr_rows, tr_seqs, sup, len(tr_seqs), "tfidf")
    te_u = match_rows(te_seqs, feats, a.gap, len(tr_seqs), "utility")
    model = fused_model(a, mode).fit(tr_seqs, tr_u, sup)
    return model.transform(tr_seqs, tr_u), model.transform(te_seqs, te_u)


def fused_model(a, mode):
    return FusedRepresentation("" if mode == "nolearn" else "IVP", dim=a.dim, epochs=a.epochs, seed=a.seed, store=a.store)


def mine(a, seq, cls, out, name):
    """Patterns and tf-idf vectors of these sequences in the folder out. Returns the minimum utility."""
    if a.minutil_ratio:
        threshold = ["--minutil-ratio", f"{a.minutil_ratio:g}"]
    else:
        s = argparse.Namespace(**{**SETTINGS, **{k: getattr(a, k) for k in ("gap", "max_length", "support_floor", "curve_end")}}, ladder=0.8, mine_timeout=1800)
        threshold = ["--minutil", str(select(seq, cls, out, s, "husp")[0])]
    sh(["java", "-Xmx4g", "-cp", a.java_cp, "hus2vec.HUS2Vec", "--input", seq, "--classes", cls, *threshold, "--max-length", str(a.max_length),
        "--gap", str(a.gap), *(["--pattern-support-ratio", str(a.support_floor)] if a.support_floor > 0 else []), "--out-dir", out, "--weight", "tfidf", "--quiet"])
    return statistic(out, name, "minutil")


def score(kind, run, Xtr, ytr, Xte, yte, classes):
    """(accuracy, macro-F1, macro-precision, macro-recall, whether HUS2Vec-F used its utility-level vector)"""
    clf = (FusedSVM(run) if kind == "fused" else make_svm()[0]).fit(Xtr, ytr)
    pred = clf.predict(Xte)
    prec, rec, f1 = macro_prf(yte, pred, classes)
    return float(np.mean(pred == yte)), f1, prec, rec, int(clf.uses_levels) if kind == "fused" else ""


def inductive_split(job):
    """One split: mine and train on the training fold, project the test fold. -> (HUSPs, minimum utility, {spec: scores})"""
    a, run, name, classes, out = job
    rd = os.path.join(out, f"run{run}")
    settings = {k: v for k, v in vars(a).items() if k not in ("jobs", "out_dir", "java_cp", "store")}
    if os.path.isfile(os.path.join(rd, SAVED)):
        with open(os.path.join(rd, SAVED)) as f:
            old = json.load(f)
        if old["settings"] == settings:
            return old["husps"], old["minutil"], old["scores"]
    lines = [l for l in read(a.seq) if l.strip() and l.lstrip()[0] not in "#%@"]
    labels = load_labels(classes)
    y = np.array(labels)
    all_seqs = load_itemsets(a.seq)
    tr, te = stratified_split(y, a.test_size, np.random.default_rng(a.seed + run))
    os.makedirs(rd, exist_ok=True)
    tr_seq, tr_cls = os.path.join(rd, f"{name}_seq.txt"), os.path.join(rd, f"{name}_class.txt")
    write_subset(lines, labels, tr, tr_seq, tr_cls)
    minutil = mine(a, tr_seq, tr_cls, rd, name)
    feats = read_features(os.path.join(rd, f"{name}_hus2vec_features.txt"))
    tr_seqs, te_seqs = [all_seqs[i] for i in tr], [all_seqs[i] for i in te]
    tr_rows = {"tfidf": load_pattern_rows(os.path.join(rd, f"{name}_hus2vec_tfidf.txt"))[1]}
    te_rows = {"tfidf": match_rows(te_seqs, feats, a.gap, len(tr), "tfidf")}
    for rows in (tr_rows, te_rows):
        rows["binary"] = [[(f, 1.0) for f, _ in row] for row in rows["tfidf"]]
    models = FoldModels(a, tr_seqs, te_seqs, tr_rows["tfidf"], te_rows["tfidf"])
    res = {}
    for spec in a.models.split(","):
        kind, mode = spec.split(":")
        if kind == "sparse":
            Xtr, Xte = (rows_to_matrix(r[mode], len(feats)) for r in (tr_rows, te_rows))
        elif kind == "fused":
            Xtr, Xte = fused_vectors(a, mode, tr_seqs, te_seqs, tr_rows["tfidf"], feats)
        else:
            Xtr, Xte = learned_vectors(spec, models)
        res[spec] = score(kind, run, Xtr, y[tr], Xte, y[te], np.unique(y))
    with open(os.path.join(rd, SAVED + ".part"), "w") as f:
        json.dump({"settings": settings, "husps": len(feats), "minutil": minutil, "scores": res}, f)
    os.replace(os.path.join(rd, SAVED + ".part"), os.path.join(rd, SAVED))
    return len(feats), minutil, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seq", type=sequence_file, required=True)
    ap.add_argument("--classes")
    ap.add_argument("--minutil-ratio", type=float, help="default: the elbow method, for the training part of every split again")
    ap.add_argument("--curve-end", type=int, default=SETTINGS["curve_end"], help="see hus2vec_elbow.py")
    ap.add_argument("--max-length", type=int, default=5)
    ap.add_argument("--gap", type=int, default=0)
    ap.add_argument("--support-floor", type=float, default=0.0,
                    help="patterns must also occur in at least this fraction of the training sequences (0 = off); "
                         "needed on skewed real data, as in hus2vec_benchmark.py")
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--test-size", type=float, default=0.1)
    ap.add_argument("--dim", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--backend", default="gensim")
    ap.add_argument("--models", default="sparse:binary,sparse:tfidf,sep:none,sim:none,sim:weight")
    ap.add_argument("--seed", type=int, default=0, help="seed of the splits and of all vectors; the benchmark uses 1")
    ap.add_argument("--store", help="folder of trained vectors, e.g. datasets/Benchmark/vectors")
    ap.add_argument("--jobs", type=int, default=1, help="splits computed in parallel")
    ap.add_argument("--java-cp", default="out")
    ap.add_argument("--out-dir")
    a = ap.parse_args()

    base = os.path.basename(a.seq)
    name = base[:-8] if base.endswith("_seq.txt") else os.path.splitext(base)[0]
    classes = a.classes or a.seq[:-8] + "_class.txt"
    out = a.out_dir or os.path.join(folder(a.seq), "inductive")
    os.makedirs(out, exist_ok=True)
    y_all = np.array(load_labels(classes))
    specs = a.models.split(",")
    t0 = time.time()

    # transductive representations on all sequences (once)
    trans_dir = os.path.join(out, "all")
    tfidf = os.path.join(trans_dir, f"{name}_hus2vec_tfidf.txt")
    mine(a, a.seq, classes, trans_dir, name)
    trans_X = {}
    for spec in specs:
        kind, mode = spec.split(":")
        if kind == "sparse":
            X = load_vectors(tfidf)[1]
            trans_X[spec] = (X > 0).astype(float) if mode == "binary" else X
        elif kind == "fused":
            seqs = load_itemsets(a.seq)
            rows, sup = read_patterns(seqs, tfidf)
            trans_X[spec] = fused_model(a, mode).fit(seqs, rows, sup).transform(seqs, rows)
        else:
            outp = os.path.join(trans_dir, f"{kind}_{mode}.txt")
            sh([sys.executable, os.path.join(HERE, "hus2vec_embed.py"), "--seq", a.seq, "--classes", classes, "--patterns", tfidf,
                "--model", kind, "--utility-mode", mode, "--dim", str(a.dim), "--epochs", str(a.epochs), "--seed", str(a.seed),
                "--backend", "numpy" if mode == "weight" else a.backend, "--out", outp])
            trans_X[spec] = load_vectors(outp)[1]

    rows_out = []
    per_run = {spec: {"inductive": [], "transductive": []} for spec in specs}
    n_husps = []
    with ProcessPoolExecutor(a.jobs) as pool:
        for run, (n_train_husps, minutil, res) in enumerate(pool.map(inductive_split, [(a, r, name, classes, out) for r in range(a.runs)])):
            tr, te = stratified_split(y_all, a.test_size, np.random.default_rng(a.seed + run))
            n_husps.append(n_train_husps)
            for spec in specs:
                both = {"inductive": res[spec], "transductive": score(spec.split(":")[0], run, trans_X[spec][tr], y_all[tr],
                                                                      trans_X[spec][te], y_all[te], np.unique(y_all))}
                for protocol, (acc, f1, prec, rec, levels) in both.items():
                    per_run[spec][protocol].append((acc, f1, prec, rec))
                    rows_out.append({"run": run, "representation": spec, "protocol": protocol, "accuracy": acc, "macro_f1": f1,
                                     "macro_precision": prec, "macro_recall": rec, "train_husps": n_train_husps, "train_minutil": minutil,
                                     "levels_used": levels})
            print(f"run {run}: {n_train_husps} HUSPs on train; " + "; ".join(
                f"{s} ind {per_run[s]['inductive'][-1][0]:.3f} / tra {per_run[s]['transductive'][-1][0]:.3f}" for s in specs), flush=True)

    path = os.path.join(out, "inductive_runs.csv")
    if os.path.isfile(path):  # representations stored earlier and not computed now
        with open(path) as f:
            old = [r for r in csv.DictReader(f) if r["representation"] not in specs]
        if old and {(int(r["run"]), int(r["train_husps"])) for r in old} != set(enumerate(n_husps)):
            sys.exit(f"{path} comes from other settings (different HUSPs): use another --out-dir")
        for r in old:
            per_run.setdefault(r["representation"], {}).setdefault(r["protocol"], []).append(
                tuple(float(r[m]) for m in ("accuracy", "macro_f1", "macro_precision", "macro_recall")))
        rows_out += old
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        w.writeheader()
        w.writerows(rows_out)
    for run in range(a.runs):
        os.remove(os.path.join(out, f"run{run}", SAVED))

    L = [f"# Inductive vs transductive evaluation: {name}", "",
         (f"minutil ratio {a.minutil_ratio:g} (relative to the training database in the inductive protocol)" if a.minutil_ratio else
          "minimum utility by the elbow method (of the training part of every split in the inductive protocol)") + f", max length {a.max_length}, "
         f"gap {a.gap or 'none'}, support floor {a.support_floor or 'none'}, d = {a.dim}, {a.epochs} epochs, linear SVM with C = {SVM_C:g}, "
         f"{a.runs} stratified splits with {int(a.test_size * 100)}% test. HUSPs mined on training folds: "
         f"{np.mean(n_husps):.0f} on average (min {min(n_husps)}, max {max(n_husps)}). Wall time {time.time() - t0:.0f} s.", "",
         "| representation | inductive accuracy | transductive accuracy | difference | paired t p | Wilcoxon p | "
         "inductive P / R / F1 | transductive P / R / F1 |",
         "|---|---|---|---|---|---|---|---|"]
    for spec in per_run:
        ind, tra = np.array(per_run[spec]["inductive"]), np.array(per_run[spec]["transductive"])
        t_p, w_p = paired_tests({"acc_runs": tra[:, 0]}, {"acc_runs": ind[:, 0]})
        prf = [f"{x[:, 2].mean():.3f} / {x[:, 3].mean():.3f} / {x[:, 1].mean():.3f}" for x in (ind, tra)]
        L.append(f"| {spec} | {ind[:, 0].mean():.4f} ({ind[:, 0].std():.3f}) | {tra[:, 0].mean():.4f} ({tra[:, 0].std():.3f}) | "
                 f"{ind[:, 0].mean() - tra[:, 0].mean():+.4f} | {t_p:.3g} | {w_p:.3g} | {prf[0]} | {prf[1]} |")
    with open(os.path.join(out, "inductive_report.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if "PYTHONHASHSEED" not in os.environ:  # gensim starts the vector of a new document from a hash of its words, which Python changes in every process
        os.execve(sys.executable, [sys.executable, *sys.argv], {**os.environ, "PYTHONHASHSEED": "0"})
    main()
