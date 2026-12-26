#!/usr/bin/env python3
"""Classification protocol of Sqn2Vec applied to HUS2Vec vectors.

For every input file (dense vectors from hus2vec_embed.py, or a HUS2Vec sparse/bag
file used as a baseline): repeat --runs times a stratified random split with
--test-size held out (0.1, as in Sqn2Vec), fit a linear-kernel SVM without
tuning, and report mean (std) accuracy, micro-F1 and macro-F1. C is 0.1 for the
linear SVMs of all methods in the paper.

The SVM is scikit-learn's LinearSVC when scikit-learn is installed; otherwise a
one-vs-rest L2-regularised squared-hinge linear SVM (the same objective as
LinearSVC's default) solved with scipy L-BFGS.

usage: hus2vec_classify.py FILE [FILE ...] [--runs 10] [--test-size 0.1] [--C 0.1] [--seed 0] [--csv OUT]
"""
import argparse
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hus2vec_io import load_vectors  # noqa: E402

SVM_C = 0.1  # the linear SVM of every method


def stratified_split(y, test_size, rng):
    train_idx, test_idx = [], []
    for c in np.unique(y):
        idx = np.where(y == c)[0]
        rng.shuffle(idx)
        n_test = int(round(test_size * len(idx)))
        n_test = min(max(n_test, 1 if len(idx) > 1 else 0), len(idx) - 1)
        test_idx.extend(idx[:n_test])
        train_idx.extend(idx[n_test:])
    return np.array(train_idx), np.array(test_idx)


class NumpyLinearSVC:
    """One-vs-rest linear SVM, squared hinge, L2 penalty, C=1 (LinearSVC defaults), via L-BFGS."""

    def __init__(self, C=1.0):
        self.C = C
        self.W = None
        self.classes_ = None

    def fit(self, X, y):
        from scipy.optimize import minimize
        Xb = np.hstack([X, np.ones((X.shape[0], 1))])
        self.classes_ = np.unique(y)
        d = Xb.shape[1]
        Ws = []
        # np.errstate: numpy on macOS (Accelerate BLAS) raises spurious divide/overflow warnings
        # from matmul on finite inputs; the solution is checked for finiteness below instead.
        with np.errstate(all="ignore"):
            for c in self.classes_:
                t = np.where(y == c, 1.0, -1.0)

                def obj(w):
                    m = 1.0 - t * (Xb @ w)
                    act = m > 0
                    loss = 0.5 * np.dot(w[:-1], w[:-1]) + self.C * np.sum(m[act] ** 2)
                    grad = np.concatenate([w[:-1], [0.0]]) - 2.0 * self.C * (Xb[act].T @ (t[act] * m[act]))
                    return loss, grad

                res = minimize(obj, np.zeros(d), jac=True, method="L-BFGS-B", options={"maxiter": 500})
                Ws.append(res.x)
        self.W = np.vstack(Ws).T
        if not np.isfinite(self.W).all():
            raise FloatingPointError("linear SVM solve produced non-finite weights")
        return self

    def predict(self, X):
        Xb = np.hstack([X, np.ones((X.shape[0], 1))])
        with np.errstate(all="ignore"):
            return self.classes_[np.argmax(Xb @ self.W, axis=1)]


def make_svm(C=SVM_C):
    try:
        from sklearn.svm import LinearSVC
        return LinearSVC(C=C, random_state=0), "sklearn LinearSVC"
    except ImportError:
        return NumpyLinearSVC(C=C), "numpy/scipy squared-hinge SVM"


def f1_scores(y, p, classes):
    tp = np.array([np.sum((p == c) & (y == c)) for c in classes], dtype=float)
    fp = np.array([np.sum((p == c) & (y != c)) for c in classes], dtype=float)
    fn = np.array([np.sum((p != c) & (y == c)) for c in classes], dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        prec = np.where(tp + fp > 0, tp / (tp + fp), 0.0)
        rec = np.where(tp + fn > 0, tp / (tp + fn), 0.0)
        f1 = np.where(prec + rec > 0, 2 * prec * rec / (prec + rec), 0.0)
        micro_p = tp.sum() / max(1.0, tp.sum() + fp.sum())
        micro_r = tp.sum() / max(1.0, tp.sum() + fn.sum())
        micro = 2 * micro_p * micro_r / (micro_p + micro_r) if micro_p + micro_r > 0 else 0.0
    return float(micro), float(f1.mean())


def macro_prf(y, p, classes):
    """Macro-averaged precision, recall and F1 (a class never predicted has precision 0)."""
    tp = np.array([np.sum((p == c) & (y == c)) for c in classes], dtype=float)
    pred = np.array([np.sum(p == c) for c in classes], dtype=float)
    true = np.array([np.sum(y == c) for c in classes], dtype=float)
    prec, rec = tp / np.maximum(pred, 1.0), tp / np.maximum(true, 1.0)
    f1 = 2 * prec * rec / np.maximum(prec + rec, 1e-12)
    return float(prec.mean()), float(rec.mean()), float(f1.mean())


def evaluate(path, runs, test_size, C, seed):
    labels, X, kind = load_vectors(path)
    y = np.array(labels)
    classes = np.unique(y)
    accs, mics, macs = [], [], []
    svm_name = None
    for run in range(runs):
        rng = np.random.default_rng(seed + run)
        tr, te = stratified_split(y, test_size, rng)
        clf, svm_name = make_svm(C)
        clf.fit(X[tr], y[tr])
        p = clf.predict(X[te])
        accs.append(float(np.mean(p == y[te])))
        mic, mac = f1_scores(y[te], p, classes)
        mics.append(mic)
        macs.append(mac)
    return {
        "file": path, "kind": kind, "rows": X.shape[0], "dim": X.shape[1], "classes": len(classes),
        "acc": np.mean(accs), "acc_std": np.std(accs), "micro": np.mean(mics), "micro_std": np.std(mics),
        "macro": np.mean(macs), "macro_std": np.std(macs), "svm": svm_name,
        "acc_runs": accs, "macro_runs": macs,
    }


def paired_tests(base, other):
    """Paired t-test and Wilcoxon signed-rank test on per-split accuracies (same seeds => same splits)."""
    from scipy import stats
    a = np.asarray(base["acc_runs"])
    b = np.asarray(other["acc_runs"])
    if np.allclose(a, b):
        return 1.0, 1.0
    t_p = float(stats.ttest_rel(b, a).pvalue)
    try:
        w_p = float(stats.wilcoxon(np.round(b - a, 9)).pvalue)  # rounded: equal differences must tie
    except ValueError:
        w_p = float("nan")
    return t_p, w_p


def main():
    # numpy on macOS (Accelerate BLAS) emits spurious divide/overflow/invalid warnings from
    # matmul on finite inputs, also from inside scikit-learn; results are checked for
    # finiteness where they are produced, so the warnings are silenced process-wide here.
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--test-size", type=float, default=0.1)
    ap.add_argument("--C", type=float, default=SVM_C)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--baseline", help="file to test every other file against (paired t-test and Wilcoxon on "
                                       "per-split accuracy); default: the first file")
    ap.add_argument("--csv")
    a = ap.parse_args()
    results = [evaluate(f, a.runs, a.test_size, a.C, a.seed) for f in a.files]
    base_path = a.baseline or a.files[0]
    base = next((r for r in results if r["file"] == base_path), None)
    if base is None:
        base = evaluate(base_path, a.runs, a.test_size, a.C, a.seed)
    print(f"protocol: {a.runs} stratified random splits, test size {a.test_size}, linear SVM C={a.C} "
          f"({results[0]['svm']}); p-values vs {os.path.basename(base_path)} (paired t / Wilcoxon)")
    print(f"{'file':<52} {'dim':>6} {'accuracy':>16} {'micro-F1':>16} {'macro-F1':>16} {'p_t':>8} {'p_w':>8}")
    names = [os.path.basename(f) for f in a.files]
    collide = len(set(names)) < len(names)
    for r in results:
        # when several inputs share a basename, show the parent folder too
        name = os.path.join(*r["file"].rstrip("/").split(os.sep)[-2:]) if collide else os.path.basename(r["file"])
        if len(name) > 52:
            name = "..." + name[-49:]
        t_p, w_p = paired_tests(base, r)
        r["p_t_vs_baseline"] = t_p
        r["p_wilcoxon_vs_baseline"] = w_p
        r["baseline"] = os.path.basename(base_path)
        print(f"{name:<52} {r['dim']:>6} {r['acc']:>9.4f} ({r['acc_std']:.3f}) {r['micro']:>9.4f} ({r['micro_std']:.3f}) "
              f"{r['macro']:>9.4f} ({r['macro_std']:.3f}) {t_p:>8.3g} {w_p:>8.3g}")
    if a.csv:
        fields = [k for k in results[0].keys() if not k.endswith("_runs")]
        with open(a.csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(results)


if __name__ == "__main__":
    main()
