#!/usr/bin/env python3
"""HUS2Vec learning stage: sequence embeddings from item and HUSP tokens with PV-DBOW.

Follows Sqn2Vec (ECML-PKDD 2018), with HUSPs instead of frequent patterns:
  * a sequence is a document; its tokens are its item occurrences ("i<item>") and
    the ids of the HUSPs it contains ("p<fid>", from the HUS2Vec sparse or bag file);
  * --model sep  (as Sqn2Vec-SEP): one PV-DBOW model on item documents,
    one on pattern documents, final vector = average of the two;
  * --model sim  (as Sqn2Vec-SIM): one PV-DBOW model on the union;
  * --model items / patterns: single-source ablations;
  * d = 128, 50 epochs, 5 negatives by default, as in Sqn2Vec.

Utility, which Sqn2Vec does not have, can enter through --utility-mode:
  none    tokens are binary presence (faithful reproduction);
  weight  each (sequence, token) pair scales its gradient by a normalised weight:
          item tokens by their utility share in the sequence, pattern tokens by the
          value in the sparse file (utility, share, tfidf or gtfidf); weights are divided by
          their mean so the effective learning rate matches the binary model;
  repeat  a token is repeated round(k * weight) times (k = --repeat-scale); works with
          the gensim backend too.

Backend: numpy (bundled PV-DBOW) by default, or gensim Doc2Vec(dm=0) when installed and
--backend gensim|auto is given (gensim ignores --utility-mode weight).

usage: hus2vec_embed.py --seq <name>.zip --patterns <name>_hus2vec_<weight>.txt
                        [--classes <name>_class.txt] [--model sim] [--utility-mode none]
                        [--dim 128] [--epochs 50] [--negative 5] [--out FILE] [--seed 1]
"""
import argparse
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hus2vec_files import exists, folder, sequence_file  # noqa: E402
from hus2vec_io import (item_feature_ids, load_labels, load_pattern_rows, load_sequences, training_data_id,  # noqa: E402
                        write_dense)
from pvdbow import PVDBOW  # noqa: E402


def item_documents(seqs):
    docs, weights = [], []
    for items, utils in seqs:
        su = float(sum(utils)) or 1.0
        docs.append([f"i{it}" for it in items])
        weights.append([u / su for u in utils])
    return docs, weights


def pattern_documents(rows):
    docs, weights = [], []
    for row in rows:
        docs.append([f"p{f}" for f, _ in row])
        weights.append([v for _, v in row])
    return docs, weights


def normalise(weights):
    flat = [w for row in weights for w in row]
    mean = float(np.mean(flat)) if flat else 1.0
    if mean <= 0:
        return [[1.0 for _ in row] for row in weights]
    return [[w / mean for w in row] for row in weights]


def apply_repeat(docs, weights, scale):
    out = []
    for doc, wd in zip(docs, weights):
        row = []
        for tok, w in zip(doc, wd):
            row.extend([tok] * max(1, int(round(scale * w))))
        out.append(row)
    return out


def train(docs, weights, a, backend):
    if backend == "gensim":
        from gensim.models import Doc2Vec
        from gensim.models.doc2vec import TaggedDocument
        tagged = [TaggedDocument(d, [i]) for i, d in enumerate(docs)]
        m = Doc2Vec(vector_size=a.dim, min_count=0, dm=0, epochs=a.epochs, negative=a.negative,
                    sample=a.sample, alpha=a.alpha, min_alpha=a.min_alpha, seed=a.seed, workers=1)
        m.build_vocab(tagged)
        m.train(tagged, total_examples=m.corpus_count, epochs=m.epochs)
        return np.vstack([m.dv[i] for i in range(len(docs))])
    m = PVDBOW(dim=a.dim, epochs=a.epochs, negative=a.negative, alpha=a.alpha, min_alpha=a.min_alpha,
               sample=a.sample, batch=a.batch, seed=a.seed, verbose=a.verbose)
    m.fit(docs, weights)
    return m.docvecs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seq", type=sequence_file, required=True)
    ap.add_argument("--patterns", required=True, help="HUS2Vec sparse or bag file, rows aligned with --seq")
    ap.add_argument("--classes")
    ap.add_argument("--model", choices=["sim", "sep", "items", "patterns"], default="sim")
    ap.add_argument("--utility-mode", choices=["none", "weight", "repeat"], default="none")
    ap.add_argument("--repeat-scale", type=float, default=3.0)
    ap.add_argument("--item-weight", type=float, default=1.0,
                    help="multiplier on item-token weights relative to pattern tokens (source balance in SIM; "
                         "numpy backend, or an integer >= 1 with gensim where it becomes a repetition count)")
    ap.add_argument("--dim", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--negative", type=int, default=5)
    ap.add_argument("--alpha", type=float, default=0.025)
    ap.add_argument("--min-alpha", type=float, default=1e-4)
    ap.add_argument("--sample", type=float, default=1e-3)
    ap.add_argument("--batch", type=int, default=1024)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--backend", choices=["auto", "numpy", "gensim"], default="numpy")
    ap.add_argument("--out")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()

    backend = a.backend
    if backend in ("auto", "gensim"):
        try:
            import gensim  # noqa: F401
            backend = "gensim"
        except ImportError:
            if a.backend == "gensim":
                sys.exit("gensim is not installed; use --backend numpy")
            backend = "numpy"
    if backend == "gensim" and a.utility_mode == "weight":
        sys.exit("--utility-mode weight needs --backend numpy (gensim cannot weight pairs); use repeat instead")

    seqs = load_sequences(a.seq)
    pat_labels, rows = load_pattern_rows(a.patterns)
    if len(rows) != len(seqs):
        sys.exit(f"{a.patterns} has {len(rows)} rows but {a.seq} has {len(seqs)} sequences "
                 "(run HUS2Vec without --drop-empty)")
    # a file written with --item-tokens already holds one feature per item; the sim, sep and
    # items models add their own item tokens (one per occurrence), so those features are left out
    item_fids = item_feature_ids(a.patterns)
    if item_fids and a.model != "patterns":
        rows = [[(f, v) for f, v in row if f not in item_fids] for row in rows]
        print(f"note: {len(item_fids)} item features of {os.path.basename(a.patterns)} ignored for model {a.model}")
    elif item_fids:
        print(f"note: {os.path.basename(a.patterns)} holds {len(item_fids)} item features; the documents of "
              "model patterns contain them (items and patterns in one document)")
    if a.classes:
        labels = load_labels(a.classes)
    else:
        guess = a.seq[:-8] + "_class.txt" if a.seq.endswith("_seq.txt") else None
        labels = load_labels(guess) if guess and exists(guess) else pat_labels

    i_docs, i_w = item_documents(seqs)
    p_docs, p_w = pattern_documents(rows)
    if a.utility_mode == "none":
        i_w = [[1.0] * len(d) for d in i_docs]
        p_w = [[1.0] * len(d) for d in p_docs]
    else:
        i_w = normalise(i_w)
        p_w = normalise(p_w)
    if a.item_weight != 1.0:
        if backend == "gensim" and a.utility_mode != "repeat":
            if a.item_weight < 1 or a.item_weight != int(a.item_weight):
                sys.exit("--item-weight with the gensim backend must be an integer >= 1 (used as a repetition count)")
            i_docs = apply_repeat(i_docs, [[1.0] * len(d) for d in i_docs], a.item_weight)
            i_w = [[1.0] * len(d) for d in i_docs]
        else:
            i_w = [[w * a.item_weight for w in row] for row in i_w]
    if a.utility_mode == "repeat":
        i_docs = apply_repeat(i_docs, i_w, a.repeat_scale)
        p_docs = apply_repeat(p_docs, p_w, a.repeat_scale)
        i_w = [[1.0] * len(d) for d in i_docs]
        p_w = [[1.0] * len(d) for d in p_docs]

    t0 = time.time()
    if a.model == "items":
        X = train(i_docs, i_w, a, backend)
    elif a.model == "patterns":
        X = train(p_docs, p_w, a, backend)
    elif a.model == "sep":
        X = (train(i_docs, i_w, a, backend) + train(p_docs, p_w, a, backend)) / 2.0
    else:
        docs = [di + dp for di, dp in zip(i_docs, p_docs)]
        w = [wi + wp for wi, wp in zip(i_w, p_w)]
        X = train(docs, w, a, backend)
    secs = time.time() - t0

    out = a.out
    if out is None:
        base = os.path.basename(a.seq)
        base = base[:-8] if base.endswith("_seq.txt") else os.path.splitext(base)[0]
        os.makedirs(folder(a.seq), exist_ok=True)
        out = os.path.join(folder(a.seq), f"{base}_hus2vec_{a.model}_{a.utility_mode}_d{a.dim}.txt")
    meta = {"model": a.model, "utility": a.utility_mode, "dim": a.dim, "epochs": a.epochs,
            "negative": a.negative, "backend": backend, "item_weight": a.item_weight,
            "seed": a.seed, "patterns": os.path.basename(a.patterns).replace(" ", "_"),
            "data": training_data_id(a.model, a.seq, a.patterns)}
    write_dense(out, labels, X, meta)
    n_tokens_i = sum(len(d) for d in i_docs)
    n_tokens_p = sum(len(d) for d in p_docs)
    print(f"model {a.model} utility {a.utility_mode} backend {backend}: {len(seqs)} sequences, "
          f"{n_tokens_i} item tokens, {n_tokens_p} pattern tokens, d={a.dim}, {a.epochs} epochs, "
          f"{secs:.1f} s -> {out}")


if __name__ == "__main__":
    main()
