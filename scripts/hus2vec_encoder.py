"""Tokens and token vectors of HUS2Vec-F.

A sequence is a bag of tokens: its items, its HUSPs, or its items together with the level of their utility. A token p
that occurs c times in sequence s weighs (1 + ln c) ln(1 + N / sup(p)), and the weights of a sequence get unit length.
The vector of a sequence is the weighted sum of its token vectors, for training sequences and new ones alike.

The token vectors are learned by hus2vec.SequenceEncoder (Java, one thread): half of the tokens of a sequence is hidden,
and all of them have to be told from random tokens (hiding and summing: Chen, 2017). For tokens (item, utility level) the
negatives are other levels of the same item, so that these vectors learn what the utilities add to the items.
"""
import collections
import hashlib
import os
import subprocess

import numpy as np
from scipy import sparse

from hus2vec_io import kept, load_packed, save_packed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP = np.log(1.05)  # one utility level is a step of 5%
NEGATIVES = 5
HIDDEN, RATE, TARGETS = 0.5, 0.025, 32  # share of hidden tokens, first learning rate, targets per step


# Definition 7 (utility level): l(u) = round(log_1.05 u)
def level(u):
    """The utility level round(ln u / ln 1.05); it does not depend on the unit up to a shift."""
    return int(round(np.log(u) / STEP)) if u > 0 else -10 ** 9


# Definition 8 (tokens): the items of a sequence, from I
def item_tokens(seqs):
    """seqs: lists of itemsets {item: utility}. One Counter of tokens per sequence."""
    return [collections.Counter(i for X in s for i in X) for s in seqs]


# Definition 8 (tokens): its pairs (i, l(u(i, k))) of an item and the level of its utility, from V
def level_tokens(seqs):
    return [collections.Counter((i, level(u)) for X in s for i, u in X.items()) for s in seqs]


# Definition 8 (tokens): its HUSPs, from P
def husp_tokens(rows):
    """rows: [(HUSP id, u(t, s)), ...] per sequence."""
    return [collections.Counter({f: 1 for f, _ in r}) for r in rows]


def unit_rows(M):
    norm = np.sqrt(np.asarray(M.multiply(M).sum(axis=1)).ravel())
    return sparse.diags(1.0 / np.where(norm > 0, norm, 1.0)) @ M


class Encoder:
    """fit() learns from the tokens of the training sequences, transform() maps any sequences.

    levels: the tokens are pairs (item, utility level); those of a single sequence are left out.
    store: a folder where trained vectors are kept, found again by a hash of everything the training depends on."""

    def __init__(self, levels=False, dim=128, epochs=50, seed=1, store=None):
        self.levels, self.dim, self.epochs, self.seed, self.store = levels, dim, epochs, seed, store

    def read(self, rows):
        """The vocabulary: tokens and their supports."""
        sup = collections.Counter(t for r in rows for t in r)
        # Definition 8 (tokens): the set I, V or P; pairs that occur in only one sequence are ignored
        self.tokens = sorted(t for t, c in sup.items() if c > 1 or not self.levels)
        self.index = {t: k for k, t in enumerate(self.tokens)}
        self.idf = np.array([np.log(1.0 + len(rows) / sup[t]) for t in self.tokens])
        return self

    def useful(self):
        """There is something to learn: tokens at all, and for levels an item with two of them."""
        return len(self.tokens) > (len({t[0] for t in self.tokens}) if self.levels else 0)

    def fit(self, rows):
        M = self.read(rows).matrix(rows)
        if not self.useful():
            self.vectors = np.zeros((len(self.tokens), self.dim), np.float32)
            return self
        group = np.array([t[0] for t in self.tokens]) if self.levels else None
        key = self.store and self.identity(M, group)
        if key and kept(self.store, key):
            self.vectors = load_packed(kept(self.store, key))
            return self
        # Theorem 2: all K random tokens of a pair are pairs of the same item
        counts = (0, NEGATIVES) if self.levels else (NEGATIVES, 0)
        self.vectors = train(M, group, *counts, self.dim, self.epochs, self.seed)
        if key:
            save_packed(os.path.join(self.store, key + ".npz"), self.vectors, self.settings(), key)
        return self

    def settings(self):
        return (f"token vectors of HUS2Vec-F: levels={self.levels} dim={self.dim} epochs={self.epochs} seed={self.seed} negatives={NEGATIVES} "
                f"hidden={HIDDEN} rate={RATE} targets={TARGETS}")

    def identity(self, M, group):
        h = hashlib.sha1(repr((M.shape, self.levels, self.dim, self.epochs, self.seed, NEGATIVES, HIDDEN, RATE, TARGETS)).encode())
        for x in (M.indptr, M.indices, M.data.astype("<f4"), group if self.levels else np.zeros(0)):
            h.update(np.ascontiguousarray(x).tobytes())
        return h.hexdigest()[:16]

    # Definition 9 (vector of a sequence): the weights a_sp = c_s (1 + ln n_sp) ln(1 + N / sup(p)), c_s scales them to unit length
    def matrix(self, rows):
        """Token weights, one row of unit length per sequence; unknown tokens are ignored."""
        cells = [(k, self.index[t], (1.0 + np.log(c)) * self.idf[self.index[t]]) for k, r in enumerate(rows) for t, c in r.items() if t in self.index]
        r, c, v = zip(*cells) if cells else ((), (), ())
        M = sparse.csr_matrix((np.array(v, float), (np.array(r, int), np.array(c, int))), shape=(len(rows), len(self.tokens)))
        M = unit_rows(M).tocsr()
        M.sort_indices()
        return M

    # Definition 9 (vector of a sequence): f_s, the sum of a_sp e_p over the tokens p of s
    def transform(self, rows):
        return np.asarray(self.matrix(rows) @ self.vectors, dtype=np.float32)


def train(M, group=None, negatives=NEGATIVES, siblings=0, dim=128, epochs=50, seed=1, hidden=HIDDEN, rate=RATE, targets=TARGETS, start=None):
    """Token vectors for a matrix of token weights (one row per sequence).

    group: a sorted key per column; `siblings` negatives of a token are drawn from the columns with the same key."""
    M = M.tocsr().astype("<f4")
    M.sort_indices()
    n, m = M.shape
    sup = np.bincount(M.indices, minlength=m)
    share = sup ** 0.75
    noise = np.repeat(np.arange(m), np.maximum(1, np.round(share / share.sum() * 1_000_000)).astype(int))
    # Theorem 2: Pr(l | i) is proportional to the support. In np.repeat(..., sup) below every pair (i, l) has sup places, the pairs of i
    # lie side by side from lo to hi, and a random token of i is the pair at a random one of these places
    group = np.arange(m) if group is None else np.asarray(group)
    if (np.diff(group) < 0).any():
        raise ValueError("the columns must be sorted by their group")
    end = np.concatenate([[0], np.cumsum(sup)])
    lo, hi = end[np.searchsorted(group, group, "left")], end[np.searchsorted(group, group, "right")]
    if start is None:
        start = (np.random.default_rng(seed).random((m, dim)) - 0.5) / np.sqrt(dim)
    ints = lambda *x: np.concatenate([np.atleast_1d(v) for v in x]).astype("<i4").tobytes()  # noqa: E731
    parts = [ints(n, m, dim, M.nnz, epochs, negatives, siblings, targets, len(noise), M.nnz, seed), np.array([hidden, rate], "<f4").tobytes(),
             ints(M.indptr, M.indices), M.data.tobytes(), ints(noise, np.repeat(np.arange(m), sup), lo, hi), np.asarray(start, "<f4").tobytes()]
    out = subprocess.run(["java", "-cp", os.path.join(ROOT, "out"), "hus2vec.SequenceEncoder"], input=b"".join(parts),
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(out, "<f4").reshape(m, dim)
