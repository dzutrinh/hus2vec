"""Shared readers and writers for the HUS2Vec Python stage. All readers take paths into zip files (hus2vec_files.py)."""
import csv
import functools
import os
import sys

import numpy as np

from hus2vec_files import BENCH, VECTORS, exists, read, sequence_file

DENSE_HEADER = "#hus2vec-dense"
TENS = np.array([float(f"1e{k}") for k in range(60)])


def load_sequences(path):
    """SPMF quantitative sequences -> list of (items, utils) with one entry per occurrence, in order."""
    seqs = []
    for line in read(sequence_file(path)):
        line = line.strip()
        if not line or line[0] in "#%@":
            continue
        items, utils = [], []
        for tok in line.split():
            if tok == "-2":
                break
            if tok == "-1" or tok.startswith("SUtility"):
                continue
            item, util = tok[:-1].split("[")
            items.append(int(item))
            utils.append(int(util))
        seqs.append((items, utils))
    return seqs


def downloaded(path):
    """The path of an original file of a dataset. The repository only keeps the converted databases."""
    if not os.path.isfile(path):
        sys.exit(f"{path} is missing. The original files of the datasets are not part of the repository. "
                 "Sources: datasets/README.md, checksums: datasets/DOWNLOADS.sha256")
    return path


def load_labels(path):
    labels = []
    for line in read(path):
        if line.strip():
            labels.append(line.split("\t")[0].strip())
    return labels


def load_pattern_rows(path):
    """HUS2Vec sparse (label<TAB>fid:val ...) or bag (label<TAB>fid ...) file -> (labels, rows).

    rows[i] is a list of (fid, value); bag files get value 1.0.
    """
    labels, rows = [], []
    for line in read(path):
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t")
        labels.append(parts[0])
        row = []
        if len(parts) > 1 and parts[1].strip():
            for tok in parts[1].split():
                if ":" in tok:
                    f, v = tok.split(":")
                    row.append((int(f), float(v)))
                else:
                    row.append((int(tok), 1.0))
        rows.append(row)
    return labels, rows


def item_feature_ids(patterns_path):
    """Feature ids that are item tokens (HUS2Vec --item-tokens), read from the features file
    written next to a sparse/bag file; empty when there is none."""
    import re
    d, base = os.path.split(patterns_path)
    m = re.match(r"(.*)_hus2vec_(?:binary|utility|share|tfidf|gtfidf)(.*)\.(?:txt|csv)$", base)
    if not m:
        return set()
    feats = os.path.join(d, f"{m.group(1)}_hus2vec_features{m.group(2)}.txt")
    if not exists(feats):
        return set()
    ids = set()
    with read(feats) as f:
        header = f.readline().rstrip("\n").split("\t")
        if "kind" not in header:
            return ids
        k = header.index("kind")
        for line in f:
            cols = line.rstrip("\n").split("\t")
            if cols[k] == "item":
                ids.add(int(cols[0]))
    return ids


def fingerprint(*paths):
    """Short hash of file contents: which data an embedding was trained on."""
    import hashlib
    h = hashlib.sha1()
    for p in paths:
        with read(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()[:12]


def training_data_id(model, seq, patterns):
    """Fingerprint of what a model reads: the items model does not look at the patterns."""
    return fingerprint(seq) if model == "items" else fingerprint(seq, patterns)


def stored_embedding_matches(path, seq, patterns, **settings):
    """(usable, reason) for reusing the dense file `path`: it must have been trained with these
    settings (model, utility, dim, epochs, seed, ...) on these very files. Older files
    record neither seed nor data; what they do record is still compared."""
    if not exists(path):
        return False, "missing"
    first = about(path).split()
    if not first or first[0] != DENSE_HEADER:
        return False, "not a dense embedding file"
    meta = dict(t.split("=", 1) for t in first[1:] if "=" in t)
    for k, v in settings.items():
        if k in meta and meta[k] != str(v):
            return False, f"{k} is {meta[k]}, not {v}"
    if "data" in meta and meta["data"] != training_data_id(settings.get("model"), seq, patterns):
        return False, "trained on other sequences or patterns"
    return True, "" if "data" in meta else "no record of its training data (an older file)"


def about(path):
    """How the vectors of a dense file or of a file in vectors/ were trained."""
    if path.endswith(".npz"):
        return load_packed(path, "about")
    with read(path) as f:
        return f.readline().rstrip("\n")


def dense_lines(labels, X, header):
    yield header + "\n"
    for lab, row in zip(labels, X):
        yield lab + "\t" + " ".join([f"{v:.6g}" for v in row.tolist()]) + "\n"


def write_dense(path, labels, X, meta):
    with open(path, "w") as f:
        f.writelines(dense_lines(labels, np.asarray(X), DENSE_HEADER + " " + " ".join(f"{k}={v}" for k, v in meta.items())))


# ---------------------------------------------------------------- vectors/: compressed files, found again by a hash of all they depend on
def save_packed(path, X, about="", key=""):
    """np.load(path)["vectors"] gives the matrix; about: how it was trained; id: hash of everything the training depends on."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    part = f"{path}.{os.getpid()}.npz"
    np.savez_compressed(part, vectors=np.ascontiguousarray(X, dtype=np.float32), about=about, id=key)
    os.replace(part, path)


def load_packed(path, entry="vectors"):
    with np.load(path) as f:
        return f[entry] if entry == "vectors" else str(f[entry])


@functools.lru_cache(maxsize=None)
def packed_index():
    """{hash: file} of vectors/."""
    path = os.path.join(VECTORS, "index.csv")
    if not os.path.isfile(path):
        return {}
    with open(path, newline="") as f:
        return {r["id"]: os.path.join(VECTORS, r["dataset"], r["file"]) for r in csv.DictReader(f) if r["id"]}


def kept(store, key):
    """The file with the vectors of this hash, None if there is none. New runs put them into the store, a folder; those of
    datasets/Benchmark/vectors may also be in vectors/."""
    path = os.path.join(store, key + ".npz")
    if not os.path.isfile(path) and os.path.abspath(store) == os.path.join(BENCH, "vectors"):
        path = packed_index().get(key, path)
    return path if os.path.isfile(path) else None


def six_digits(X):
    """The numbers of a text file with six digits, from which the stored results were computed."""
    X = X.astype(float)
    k = 5 - np.floor(np.log10(np.abs(np.where(X == 0, 1.0, X)))).astype(int)
    ten = TENS[np.abs(k)]
    return np.where(k < 0, np.rint(X / ten) * ten, np.rint(X * ten) / ten)


def load_vectors(path):
    """Loads a dense file written by write_dense, a sparse/bag file or a file of vectors/. Returns (labels, X, kind)."""
    if path.endswith(".npz"):
        X = load_packed(path).astype(float) if not about(path).startswith(DENSE_HEADER) else six_digits(load_packed(path))
        d = os.path.dirname(os.path.abspath(path))
        classes = [c for c in (os.path.join(d, "classes.txt"), os.path.join(os.path.dirname(d), "classes.txt")) if os.path.isfile(c)]
        labels = load_labels(classes[0]) if classes else ["NA"] * len(X)  # the second place: a file in variants/
        if len(labels) != len(X):
            raise ValueError(f"{path}: {len(X)} rows for {len(labels)} sequences")
        return labels, X, "dense"
    if about(path).startswith(DENSE_HEADER):
        labels, rows = [], []
        with read(path) as f:
            next(f)
            for line in f:
                line = line.rstrip("\n")
                if not line:
                    continue
                lab, _, vec = line.partition("\t")
                labels.append(lab)
                rows.append(np.fromstring(vec, sep=" "))
        return labels, np.vstack(rows), "dense"
    labels, rows = load_pattern_rows(path)
    dim = max((f for row in rows for f, _ in row), default=0)
    X = np.zeros((len(rows), dim))
    for i, row in enumerate(rows):
        for f, v in row:
            X[i, f - 1] = v
    return labels, X, "sparse"
