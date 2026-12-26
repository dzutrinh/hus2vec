"""PV-DBOW (Paragraph Vector, distributed bag of words) with negative sampling, in numpy.

This is the model behind gensim's Doc2Vec(dm=0) that Sqn2Vec trains on its token
documents (Le and Mikolov, 2014). A document vector f(T) is learned by maximising
log sigma(q(p) . f(T)) for every token p of T and log sigma(-q(n) . f(T)) for K
negative tokens n drawn from the unigram distribution raised to 0.75. Training follows word2vec conventions: linear learning-rate decay,
optional sub-sampling of very frequent tokens, doc vectors initialised uniformly in
[-0.5/d, 0.5/d], token vectors initialised to zero.

Option: a per-token weight w scales the
gradient of that (document, token) pair, so a pattern that captures more utility
in a sequence pulls the sequence vector harder. With all weights equal to one the
model is exactly PV-DBOW. The step of one pair, learning rate x weight, is capped at
max_step (0.25, i.e. weights above 10 at the initial rate): utility shares give the few
tokens of a very short sequence weights in the hundreds, and without the cap the vectors
diverge (Online Retail II: norms near 1e8).
"""
import numpy as np


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


class PVDBOW:
    def __init__(self, dim=128, epochs=50, negative=5, alpha=0.025, min_alpha=1e-4, sample=1e-3,
                 batch=1024, seed=1, power=0.75, verbose=False, max_step=0.25):
        self.dim = dim
        self.epochs = epochs
        self.negative = negative
        self.alpha = alpha
        self.min_alpha = min_alpha
        self.sample = sample
        self.batch = batch
        self.seed = seed
        self.power = power
        self.verbose = verbose
        self.max_step = max_step
        self.vocab = {}
        self.docvecs = None
        self.wordvecs = None
        self.neg_cdf = None
        self.losses = []

    def fit(self, docs, weights=None):
        """docs: list of token lists (strings). weights: same shape floats, or None for plain PV-DBOW."""
        rng = np.random.default_rng(self.seed)
        n_docs = len(docs)
        vocab = {}
        counts = []
        doc_ids, tok_ids, w_list = [], [], []
        for i, doc in enumerate(docs):
            wd = weights[i] if weights is not None else None
            for j, tok in enumerate(doc):
                t = vocab.get(tok)
                if t is None:
                    t = len(vocab)
                    vocab[tok] = t
                    counts.append(0)
                counts[t] += 1
                doc_ids.append(i)
                tok_ids.append(t)
                w_list.append(1.0 if wd is None else float(wd[j]))
        self.vocab = vocab
        V = len(vocab)
        D = np.asarray(doc_ids, dtype=np.int64)
        T = np.asarray(tok_ids, dtype=np.int64)
        W = np.asarray(w_list, dtype=np.float64)
        counts = np.asarray(counts, dtype=np.float64)
        n_pairs = len(D)
        if n_pairs == 0 or V == 0:
            self.docvecs = np.zeros((n_docs, self.dim))
            self.wordvecs = np.zeros((V, self.dim))
            return self

        # word2vec sub-sampling keep probability for frequent tokens
        if self.sample and self.sample > 0:
            freq = counts / counts.sum()
            keep = (np.sqrt(freq / self.sample) + 1.0) * (self.sample / freq)
            keep = np.minimum(keep, 1.0)
        else:
            keep = np.ones(V)
        # negative sampling table: unigram^0.75
        neg_cdf = np.cumsum(counts ** self.power)
        neg_cdf /= neg_cdf[-1]
        self.neg_cdf = neg_cdf  # infer() draws its negatives from the training distribution

        self.docvecs = (rng.random((n_docs, self.dim)) - 0.5) / self.dim
        self.wordvecs = np.zeros((V, self.dim))
        K = self.negative
        self.losses = []
        for ep in range(self.epochs):
            perm = rng.permutation(n_pairs)
            perm = perm[rng.random(n_pairs) < keep[T[perm]]]
            ep_loss, ep_n = 0.0, 0
            for start in range(0, len(perm), self.batch):
                b = perm[start:start + self.batch]
                # linear decay from alpha to min_alpha over the whole run, pairs dropped by
                # sub-sampling included, as word2vec and gensim do
                progress = (ep + start / len(perm)) / self.epochs
                lr = self.alpha - (self.alpha - self.min_alpha) * progress
                d = D[b]
                t = T[b]
                w = W[b]
                negs = np.searchsorted(neg_cdf, rng.random((len(b), K)))
                ctx = np.concatenate([t[:, None], negs], axis=1)          # (B, 1+K)
                label = np.zeros((len(b), 1 + K))
                label[:, 0] = 1.0
                dv = self.docvecs[d]                                        # (B, dim)
                cv = self.wordvecs[ctx]                                     # (B, 1+K, dim)
                score = _sigmoid(np.einsum("bd,bkd->bk", dv, cv))
                # a negative that happens to equal the positive token is skipped, as in word2vec
                valid = np.ones_like(label)
                valid[:, 1:] = negs != t[:, None]
                step = np.minimum(lr * w, self.max_step)
                g = (label - score) * valid * step[:, None]                # (B, 1+K)
                grad_d = np.einsum("bk,bkd->bd", g, cv)
                grad_c = g[:, :, None] * dv[:, None, :]
                np.add.at(self.wordvecs, ctx.ravel(), grad_c.reshape(-1, self.dim))
                np.add.at(self.docvecs, d, grad_d)
                with np.errstate(divide="ignore"):
                    ll = np.log(np.clip(score[:, 0], 1e-10, 1)) + (np.log(np.clip(1 - score[:, 1:], 1e-10, 1)) * valid[:, 1:]).sum(axis=1)
                ep_loss += float(-ll.sum())
                ep_n += len(b)
            self.losses.append(ep_loss / max(1, ep_n))
            if self.verbose:
                print(f"  epoch {ep + 1}/{self.epochs}  loss/pair {self.losses[-1]:.4f}  lr {lr:.5f}", flush=True)
        return self

    def infer(self, docs, weights=None, epochs=None, seed=None):
        """Vectors for unseen documents: token vectors are frozen, only the new document
        vectors are trained (the inductive step, equivalent to gensim's infer_vector).
        Tokens not in the vocabulary are ignored."""
        rng = np.random.default_rng(self.seed if seed is None else seed)
        epochs = epochs or self.epochs
        n_docs = len(docs)
        doc_ids, tok_ids, w_list = [], [], []
        for i, doc in enumerate(docs):
            wd = weights[i] if weights is not None else None
            for j, tok in enumerate(doc):
                t = self.vocab.get(tok)
                if t is None:
                    continue
                doc_ids.append(i)
                tok_ids.append(t)
                w_list.append(1.0 if wd is None else float(wd[j]))
        out = (rng.random((n_docs, self.dim)) - 0.5) / self.dim
        if not doc_ids:
            return out
        D = np.asarray(doc_ids)
        T = np.asarray(tok_ids)
        W = np.asarray(w_list)
        neg_cdf = self.neg_cdf
        K = self.negative
        n_pairs = len(D)
        for ep in range(epochs):
            perm = rng.permutation(n_pairs)
            for start in range(0, n_pairs, self.batch):
                b = perm[start:start + self.batch]
                progress = (ep + start / n_pairs) / epochs
                lr = self.alpha - (self.alpha - self.min_alpha) * progress
                d = D[b]
                t = T[b]
                negs = np.searchsorted(neg_cdf, rng.random((len(b), K)))
                ctx = np.concatenate([t[:, None], negs], axis=1)
                label = np.zeros((len(b), 1 + K))
                label[:, 0] = 1.0
                valid = np.ones_like(label)
                valid[:, 1:] = negs != t[:, None]
                dv = out[d]
                cv = self.wordvecs[ctx]
                score = _sigmoid(np.einsum("bd,bkd->bk", dv, cv))
                g = (label - score) * valid * np.minimum(lr * W[b], self.max_step)[:, None]
                np.add.at(out, d, np.einsum("bk,bkd->bd", g, cv))
        return out
