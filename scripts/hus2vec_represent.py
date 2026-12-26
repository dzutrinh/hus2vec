#!/usr/bin/env python3
"""HUS2Vec-F, called HUS2Vec in the paper: the representation of a sequence (Definitions 7 to 11) and its classifier.

F(s) = [ I | V | P | U | H | T ]
  I, P   vectors of the items and of the HUSPs of s (hus2vec_encoder.py)
  V      vector of the items at their utility level: what the utilities say beyond the items. Used only if the
         training data ask for it (FusedSVM)
  U      utility profile: 12 totals of s, each piecewise-linear between its octiles (Gorishniy et al., 2022)
  H      one coordinate per HUSP,  ln(1 + u(t,s)) ln(1 + N/sup(t)), unit row norm
  T      one coordinate per item,  ln(1 + u(i,s)) ln(1 + N/sup(i)), unit row norm
I, V, P and U are centred and divided by their mean norm, so that every block has the same scale. Nothing here reads
labels; supports, means and octiles come from the sequences the vectors are trained on. The classifier is a linear SVM
with C = 0.1, the same everywhere and for all methods.

usage: hus2vec_represent.py --seq <name>.zip --patterns <name>_hus2vec_tfidf.txt [--new other_seq.txt] [--out FILE.npz]
Writes a scipy sparse matrix (rows aligned with the sequence file) and <out>.blocks.txt with the column range of each
block. --new maps further sequences with the model learned from --seq (<other>_hus2vec_fused.npz). In Python:
model, X = build(seq, patterns);  FusedSVM().fit(X[train], y[train]).predict(X[test]);  model.transform(new_seqs, new_rows)
"""
import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy import sparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bruteforce_husp import load as load_itemsets  # noqa: E402
from hus2vec_classify import SVM_C  # noqa: E402
from hus2vec_encoder import Encoder, husp_tokens, item_tokens, level_tokens, unit_rows  # noqa: E402
from hus2vec_files import folder, read, sequence_file  # noqa: E402
from hus2vec_io import item_feature_ids, load_pattern_rows  # noqa: E402

PROFILE = ["ln utility", "ln itemsets", "ln item occurrences", "ln distinct items", "ln mean itemset utility",
           "ln largest itemset utility", "ln last itemset utility", "ln utility per occurrence", "share of the largest item",
           "share of the later half", "occurrences per distinct item", "ln HUSPs contained"]
VECTORS = "IVP"
FOLDS, PIECES = 5, 8


# ---------------------------------------------------------------- input
def read_supports(patterns_path):
    """sup(t) of every pattern feature, from the features file next to a sparse file."""
    d, base = os.path.split(patterns_path)
    stem, _, tail = base.partition("_hus2vec_")
    suffix = tail.rsplit(".", 1)[0].partition("_")[2]
    path = os.path.join(d, f"{stem}_hus2vec_features{'_' + suffix if suffix else ''}.txt")
    sup = {}
    with read(path) as f:
        next(f)
        for line in f:
            c = line.rstrip("\n").split("\t")
            if len(c) < 7 or c[6] == "pattern":
                sup[int(c[0])] = int(c[3])
    return np.array([sup[k] for k in sorted(sup)], dtype=float)


def pattern_utilities(rows, seqs, sup, n, weight):
    """Rows of (fid, u(t,s)) from a `utility` or `tfidf` sparse file mined on n sequences."""
    if weight == "utility":
        return rows
    if weight != "tfidf":
        raise ValueError(f"need a utility or tfidf file, got {weight}")
    idf = np.log(1.0 + n / sup)
    return [[(f, v / idf[f - 1] * sum(sum(X.values()) for X in seq)) for f, v in row] for row, seq in zip(rows, seqs)]


def read_patterns(seqs, patterns_path):
    """(rows of (fid, u(t,s)), supports) of the patterns mined on these sequences."""
    rows, skip = load_pattern_rows(patterns_path)[1], item_feature_ids(patterns_path)
    if skip:
        rows = [[(f, v) for f, v in row if f not in skip] for row in rows]
    if len(rows) != len(seqs):
        raise ValueError(f"{patterns_path} has {len(rows)} rows for {len(seqs)} sequences")
    sup = read_supports(patterns_path)
    weight = os.path.basename(patterns_path).partition("_hus2vec_")[2].split(".")[0].split("_")[0]
    return pattern_utilities(rows, seqs, sup, len(seqs), weight), sup


# ---------------------------------------------------------------- blocks
# Definition 11 (utility profile): the 12 totals of U(s), nine of them on the scale ln(1 + x)
def profile(seqs, rows):
    """The 12 totals of every sequence."""
    out = np.zeros((len(seqs), len(PROFILE)))
    for k, (seq, row) in enumerate(zip(seqs, rows)):
        if not seq:
            continue
        sets = np.array([sum(X.values()) for X in seq], dtype=float)
        su, m, occ = sets.sum(), len(seq), sum(len(X) for X in seq)
        per_item = {}
        for X in seq:
            for i, u in X.items():
                per_item[i] = per_item.get(i, 0) + u
        half = max(1, m // 2)
        out[k] = [np.log1p(su), np.log1p(m), np.log1p(occ), np.log1p(len(per_item)), np.log1p(sets.mean()),
                  np.log1p(sets.max()), np.log1p(sets[-1]), np.log1p(su / occ), max(per_item.values()) / su,
                  sets[-half:].sum() / su, occ / len(per_item), np.log1p(len(row))]
    return out


def size_features(seqs):
    """HUS2Vec-Size: the first four entries of the profile, ln(1+x) of total utility, itemsets, item occurrences, distinct items."""
    return profile(seqs, [[]] * len(seqs))[:, :4]


class Scale:
    """Centres a dense block and divides it by its mean row norm, both from the training sequences."""

    def fit(self, X):
        self.mean = X.mean(axis=0)
        self.norm = max(float(np.linalg.norm(X - self.mean, axis=1).mean()), 1e-12)
        return self

    def transform(self, X):
        return (X - self.mean) / self.norm


# Definition 11 (utility profile): every total divided into eight intervals at its octiles in D and encoded piecewise linearly
class Profile:
    """Piecewise-linear totals: between two octiles of the training sequences a column rises from 0 to 1."""

    def fit(self, X):
        self.edges = [np.unique(np.quantile(x, np.linspace(0, 1, PIECES + 1))) for x in X.T]
        self.entry = [k for k, e in enumerate(self.edges) for _ in e[1:]]  # which total a column belongs to
        self.scale = Scale().fit(self.encode(X))
        return self

    def encode(self, X):
        columns = [np.clip((x - a) / (b - a), 0, 1) for x, e in zip(X.T, self.edges) for a, b in zip(e[:-1], e[1:])]
        return np.array(columns).T if columns else np.zeros((len(X), 0))

    def transform(self, X):
        return self.scale.transform(self.encode(X))


class Blocks:
    """Named blocks side by side. X[rows] takes rows, as for a matrix."""

    def __init__(self, parts):
        self.parts = {k: b.tocsr() if sparse.issparse(b) else np.asarray(b) for k, b in parts.items()}

    def __getitem__(self, rows):
        return Blocks({k: b[rows] for k, b in self.parts.items()})

    def without(self, names):
        return Blocks({k: b for k, b in self.parts.items() if k not in names})

    def matrix(self):
        return sparse.hstack([sparse.csr_matrix(b) for b in self.parts.values()]).tocsr()

    def ranges(self):
        """{name: (first column, last column + 1)}"""
        end = np.cumsum([0] + [b.shape[1] for b in self.parts.values()]).tolist()
        return dict(zip(self.parts, zip(end[:-1], end[1:])))


# Definition 8 (tokens): the tokens of every sequence of one kind, items (I), pairs of an item and a level (V) or HUSPs (P)
def tokens(block, seqs, rows):
    return {"I": lambda: item_tokens(seqs), "V": lambda: level_tokens(seqs), "P": lambda: husp_tokens(rows)}[block]()


class FusedRepresentation:
    """fit() on the reference sequences, transform() on any. rows: the HUSPs of every sequence with u(t,s).

    jobs: vectors trained at the same time; settings: dim, epochs, seed and store of the encoders."""

    def __init__(self, vectors=VECTORS, jobs=1, **settings):
        self.vectors, self.jobs, self.settings = vectors, jobs, settings

    def fit(self, seqs, rows, sup):
        self.idf_pattern = np.log(1.0 + len(seqs) / np.asarray(sup, dtype=float))
        self.items = Encoder().read(item_tokens(seqs))
        self.encoders, self.scales = {}, {}
        bags = {b: tokens(b, seqs, rows) for b in self.vectors}
        with ThreadPoolExecutor(self.jobs) as ex:
            fits = dict(zip(bags, ex.map(lambda b: Encoder(b == "V", **self.settings).fit(bags[b]), bags)))
        for b, e in fits.items():
            if e.useful():
                self.encoders[b], self.scales[b] = e, Scale().fit(e.transform(bags[b]).astype(float))
        self.profile = Profile().fit(profile(seqs, rows))
        return self

    def transform(self, seqs, rows):
        # Definition 9 (vector of a sequence): the learned vectors f_s^I, f_s^V and f_s^P, centred and scaled
        parts = {b: self.scales[b].transform(e.transform(tokens(b, seqs, rows)).astype(float)) for b, e in self.encoders.items()}
        # Definition 11 (utility profile): U(s)
        parts["U"] = self.profile.transform(profile(seqs, rows))
        # Definition 10 (utility features): H(s), from the utility of every HUSP in s
        parts["H"] = coordinates(rows, self.idf_pattern, lambda f: f - 1)
        # Definition 10 (utility features): T(s), from the total utility of every item in s
        totals = []
        for seq in seqs:
            total = {}
            for X in seq:
                for i, u in X.items():
                    if i in self.items.index:  # items never seen in fit() are ignored
                        total[i] = total.get(i, 0) + u
            totals.append(total.items())
        parts["T"] = coordinates(totals, self.items.idf, self.items.index.__getitem__)
        return Blocks(parts)


def build(seq_path, patterns_path, **settings):
    """(model, blocks) learned from all sequences of a file."""
    seqs = load_itemsets(seq_path)
    rows, sup = read_patterns(seqs, patterns_path)
    model = FusedRepresentation(**settings).fit(seqs, rows, sup)
    return model, model.transform(seqs, rows)


# Definition 10 (utility features): ln(1 + u(t, s)) ln(1 + N / sup(t)) for every HUSP t, the same for every item, scaled to unit length
def coordinates(rows, idf, column):
    """ln(1 + u) idf for every (key, u) of a row, rows of unit length."""
    r, c, v = [], [], []
    for k, row in enumerate(rows):
        for key, u in row:
            j = column(key)
            r.append(k), c.append(j), v.append(np.log1p(u) * idf[j])
    return unit_rows(sparse.csr_matrix((v, (r, c)), shape=(len(rows), len(idf))))


# ---------------------------------------------------------------- classifier
def make_svm(C=SVM_C):
    from sklearn.svm import LinearSVC
    return LinearSVC(C=C, max_iter=2000, random_state=0)


def stratified_folds(y, rng):
    fold = np.empty(len(y), int)
    for c in np.unique(y):
        i = rng.permutation(np.where(y == c)[0])
        fold[i] = (np.arange(len(i)) + rng.integers(FOLDS)) % FOLDS
    return fold


class FusedSVM:
    """Linear SVM on Blocks that decides from its training data whether it uses V.

    The training data are split into five stratified folds. V is used if it raises the accuracy on the left-out fold, on
    average, by more than the standard error of that gain. levels=True or False fixes the decision; uses_levels tells it."""

    def __init__(self, seed=0, levels=None, jobs=1, C=SVM_C):
        self.seed, self.levels, self.jobs, self.C = seed, levels, jobs, C

    def fit(self, X, y):
        y = np.asarray(y)
        self.uses_levels = "V" in X.parts and (self.gain(X, y) if self.levels is None else self.levels)
        self.svm = make_svm(self.C).fit(self.used(X), y)
        return self

    def gain(self, X, y):
        fold, versions = stratified_folds(y, np.random.default_rng(1000 + self.seed)), (X.without("V").matrix(), X.matrix())

        def accuracy(job):
            k, M = job
            return np.mean(make_svm(self.C).fit(M[fold != k], y[fold != k]).predict(M[fold == k]) == y[fold == k])
        with ThreadPoolExecutor(self.jobs) as ex:
            acc = list(ex.map(accuracy, [(k, M) for k in range(FOLDS) for M in versions]))
        gain = np.array(acc[1::2]) - acc[::2]
        return bool(gain.mean() > gain.std(ddof=1) / np.sqrt(FOLDS))

    def used(self, X):
        return (X if self.uses_levels else X.without("V")).matrix()

    def predict(self, X):
        return self.svm.predict(self.used(X))


# ---------------------------------------------------------------- command line
def save(X, path):
    M = X.matrix()
    sparse.save_npz(path, M)
    with open(path + ".blocks.txt", "w") as f:
        for name, (a, b) in X.ranges().items():
            f.write(f"{name}\t{a}\t{b}\n")
    print(f"{M.shape[0]} sequences, columns " + ", ".join(f"{k} {b.shape[1]}" for k, b in X.parts.items()) + f" -> {path}")


def mined_gap(stem):
    with read(stem + "_hus2vec_stats.txt") as f:
        gap = next(line.split(":")[1].strip() for line in f if line.startswith("gap constraint"))
    return int(gap) if gap.isdigit() else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seq", type=sequence_file, required=True)
    ap.add_argument("--patterns", required=True, help="<name>_hus2vec_tfidf.txt or _utility.txt, rows aligned with --seq")
    ap.add_argument("--new", type=sequence_file, help="further sequences, mapped with the model learned from --seq")
    ap.add_argument("--dim", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=3, help="vectors trained at the same time")
    ap.add_argument("--out")
    a = ap.parse_args()

    def default(path):
        os.makedirs(folder(path), exist_ok=True)
        name = os.path.basename(path)
        return os.path.join(folder(path), (name[:-8] if name.endswith("_seq.txt") else os.path.splitext(name)[0]) + "_hus2vec_fused.npz")
    model, X = build(a.seq, a.patterns, dim=a.dim, epochs=a.epochs, seed=a.seed, jobs=a.jobs)
    save(X, a.out or default(a.seq))
    if a.new:
        from hus2vec_inductive import match_rows, read_features
        stem, new, m = a.patterns.rpartition("_hus2vec_")[0], load_itemsets(a.new), len(model.idf_pattern)
        patterns = [f for f in read_features(stem + "_hus2vec_features.txt") if f[0] <= m]  # item tokens come after the patterns
        save(model.transform(new, match_rows(new, patterns, mined_gap(stem), 0, "utility")), default(a.new))


if __name__ == "__main__":
    main()
