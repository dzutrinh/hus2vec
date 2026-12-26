#!/usr/bin/env python3
"""HUS2Vec against known classifiers and embedding methods, on several datasets.

For every dataset the same stratified random splits are used by all methods:

  raw features (per item: occurrence count and total utility), no pattern mining
    XGBoost | Random Forest | linear SVM
  embeddings + linear SVM, learned without labels on all sequences
    Doc2Vec      PV-DBOW on item tokens only
    Sqn2Vec-SEP / -SIM       frequent sequential patterns, utilities ignored
    CoLES                    recurrent network on items and utilities, contrastive learning (hus2vec_coles.py; needs PyTorch)
    HUS2Vec-SEP / -SIM       high-utility sequential patterns, plain PV-DBOW
    HUS2Vec-SEP-U / -SIM-U   the same patterns, utility-weighted PV-DBOW
    HUS2Vec-F                our encoder instead of PV-DBOW, fused with the utilities (hus2vec_represent.py);
                             five folds of the training part decide whether the utility-level vector is used
  HUS2Vec-Sparse tf-idf weighted HUSP indicator features + linear SVM
  HUS2Vec-Size   size features of the sequence (utility, itemsets, item occurrences, distinct items;
                 ln(1+x), standardised) + linear SVM: how far size alone goes, without items or patterns
  HUS2Vec-SEP-U + XGBoost | + Random Forest, CoLES + XGBoost   the same embedding, other classifiers
                 (reported in a separate table; CoLES with 800 dimensions takes hours and only runs with
                 --methods coles800_xgb)
All linear SVMs have C = 0.1 (SVM_C in hus2vec_classify.py).

The minimum utility of the HUSPs and the minimum support of the frequent patterns are selected without labels by the elbow
method (hus2vec_elbow.py). With --budget N the lowest threshold with at most N patterns is taken instead.
No classifier is tuned.

New vectors of HUS2Vec-F are written to datasets/Benchmark/vectors/, named by a hash of what they were trained on, so that
tasks on the same sequences share them. benchmark_info.json tells in which splits the utility-level vector was used.

A dataset is read from datasets/<name>.zip, or from datasets/Benchmark/<name>/<name>_{seq,class}.txt if these files are there
(run the purchase datasets with --support-floor 0.01). Patterns, vectors and results are written to
datasets/Benchmark/<name>/.

Datasets: `synth`, `synth5`, `synthhard`, `synthorder` (generated when they are missing)
and the ten Sqn2Vec datasets (aslbu aslgt auslan2 context news pioneer reuters skating
unix webkb), which carry no utilities: each symbol gets a fixed random unit profit in
1..10 and each occurrence a random quantity in 1..5 (the usual HUSPM benchmark
convention; scripts/sqn2vec_to_hus2vec.py --utility random --seed 1).

Results are stored per method; a later call computes only what is missing, with the settings of
the stored run (it refuses other ones unless --force).

usage: hus2vec_benchmark.py --datasets synth,reuters,... [--runs 10] [--gap 4] [--max-length 5]
                            [--curve-end 10000 | --budget 1000] [--no-report]
       hus2vec_benchmark.py --report-only [--datasets ...]
Outputs: datasets/Benchmark/<name>/benchmark_runs.csv and benchmark_info.json per
dataset; datasets/Benchmark/benchmark_summary.csv, benchmark_report.md, benchmark_*.png.
"""
import argparse
import csv
import importlib.util
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from hus2vec_files import dataset_file, exists, stored_vectors  # noqa: E402
from hus2vec_io import load_labels, load_sequences, load_vectors, stored_embedding_matches  # noqa: E402
from hus2vec_classify import SVM_C, macro_prf, stratified_split  # noqa: E402
from hus2vec_elbow import mine, pattern_count, select  # noqa: E402, F401  (pattern_count for the scripts that import this one)

SQN2VEC = ["aslbu", "aslgt", "auslan2", "context", "news", "pioneer", "reuters", "skating", "unix", "webkb"]
SYNTHETIC = {  # generator arguments
    "synth": ["--sequences", "3000", "--classes", "3", "--items", "300", "--seed", "42"],
    "synth5": ["--sequences", "4000", "--classes", "5", "--items", "500", "--seed", "11"],
    "synthhard": ["--sequences", "3000", "--classes", "4", "--items", "300", "--plant-prob", "0.5",
                  "--cross-plant-prob", "0.2", "--seed", "23"],
    # same planted itemsets in every class, in a class-specific order (bag-of-items cannot separate them)
    "synthorder": ["--sequences", "3000", "--classes", "3", "--items", "300", "--order-classes", "--seed", "31"],
}
# key, label, family (families group the columns of the report and colour the charts)
METHODS = [
    ("raw_xgb", "XGBoost", "raw"),
    ("raw_rf", "Random Forest", "raw"),
    ("raw_svm", "Linear SVM", "raw"),
    ("d2v_items", "Doc2Vec (items)", "embedding"),
    ("sqn_sep", "Sqn2Vec-SEP", "embedding"),
    ("sqn_sim", "Sqn2Vec-SIM", "embedding"),
    ("coles", "CoLES", "embedding"),
    ("hus_size", "HUS2Vec-Size", "hus2vec"),
    ("husp_sparse", "HUS2Vec-Sparse", "hus2vec"),
    ("hus_sep", "HUS2Vec-SEP", "hus2vec"),
    ("hus_sim", "HUS2Vec-SIM", "hus2vec"),
    ("hus_sep_u", "HUS2Vec-SEP-U", "hus2vec"),
    ("hus_sim_u", "HUS2Vec-SIM-U", "hus2vec"),
    ("hus_f", "HUS2Vec-F", "hus2vec"),
    ("hus_sep_u_xgb", "HUS2Vec-SEP-U + XGBoost", "aux"),
    ("hus_sep_u_rf", "HUS2Vec-SEP-U + RF", "aux"),
    ("coles_xgb", "CoLES + XGBoost", "aux"),
    ("coles800_xgb", "CoLES (800) + XGBoost", "aux"),
    ("raw_rf_u", "Random Forest + profile U", "aux"),
    ("raw_xgb_u", "XGBoost + profile U", "aux"),
]
ON_REQUEST = {"coles800_xgb", "raw_rf_u", "raw_xgb_u"}  # only when named by --methods: the first takes hours, the others are controls
LABEL = {k: lab for k, lab, _ in METHODS}
FAMILY = {k: fam for k, _, fam in METHODS}
MAIN = [k for k, _, fam in METHODS if fam != "aux"]
OURS = ["hus_f", "hus_sep", "hus_sim", "hus_sep_u", "hus_sim_u"]
METRICS = [("acc", "accuracy"), ("prec", "macro_precision"), ("rec", "macro_recall"), ("macro", "macro_f1")]


def sh(cmd, timeout=None):
    return subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)


# ---------------------------------------------------------------- data
def prepare(name, bench_dir):
    """Returns (seq path, class path, work dir), creating the dataset when needed."""
    work = os.path.join(bench_dir, name)
    os.makedirs(work, exist_ok=True)
    seq, cls = (dataset_file(name, name + end, work=work) for end in ("_seq.txt", "_class.txt"))
    if not exists(seq):
        seq, cls = os.path.join(work, name + "_seq.txt"), os.path.join(work, name + "_class.txt")
        if name in SYNTHETIC:
            sh(["java", "-cp", os.path.join(ROOT, "out"), "hus2vec.SyntheticSequenceGenerator", "--out", work,
                "--name", name, *SYNTHETIC[name]])
        elif name in SQN2VEC:
            sh([sys.executable, os.path.join(HERE, "sqn2vec_to_hus2vec.py"),
                os.path.join(ROOT, "sqn2vec", "data", name, name + ".txt"), work, name, "--utility", "random",
                "--seed", "1"])
        else:
            sys.exit(f"unknown dataset {name}: put {name}_seq.txt and {name}_class.txt in {work}, or both into datasets/{name}.zip")
    return seq, cls, work


def raw_features(seqs):
    """CSR matrix with two columns per item: occurrence count and total utility."""
    from scipy.sparse import csr_matrix
    index = {}
    rows, cols, vals = [], [], []
    for r, (items, utils) in enumerate(seqs):
        acc = {}
        for it, u in zip(items, utils):
            c = index.setdefault(it, len(index))
            cnt, tot = acc.get(c, (0, 0))
            acc[c] = (cnt + 1, tot + u)
        for c, (cnt, tot) in acc.items():
            rows += [r, r]
            cols += [2 * c, 2 * c + 1]
            vals += [cnt, tot]
    return csr_matrix((vals, (rows, cols)), shape=(len(seqs), 2 * len(index)), dtype=np.float32)


# ---------------------------------------------------------------- classifiers
def make_classifier(kind, run, jobs):
    if kind == "svm":
        from sklearn.svm import LinearSVC
        return LinearSVC(C=SVM_C, random_state=0)
    if kind == "fused":
        from hus2vec_represent import FusedSVM
        return FusedSVM(run, jobs=jobs)
    if kind == "rf":
        from sklearn.ensemble import RandomForestClassifier
        return RandomForestClassifier(n_estimators=500, n_jobs=jobs, random_state=run)
    from xgboost import XGBClassifier
    return XGBClassifier(n_estimators=300, learning_rate=0.1, max_depth=6, subsample=0.8, colsample_bytree=0.8,
                         tree_method="hist", n_jobs=jobs, random_state=run, verbosity=0)


def one_split(X, y, kind, run, split, jobs, scale, classes, fits=None):
    """(accuracy, macro-F1, macro-precision, macro-recall) on the test part of one split."""
    from sklearn.preprocessing import LabelEncoder, MaxAbsScaler, StandardScaler
    tr, te = split
    x_tr, x_te = X[tr], X[te]
    if scale:
        sc = (StandardScaler() if scale == "standard" else MaxAbsScaler()).fit(x_tr)
        x_tr, x_te = sc.transform(x_tr), sc.transform(x_te)
    enc = LabelEncoder().fit(y[tr])
    clf = make_classifier(kind, run, jobs)
    with np.errstate(all="ignore"):
        clf.fit(x_tr, enc.transform(y[tr]))
        pred = enc.inverse_transform(np.asarray(clf.predict(x_te)).astype(int))
    if fits is not None:
        fits.append(clf)
    prec, rec, f1 = macro_prf(y[te], pred, classes)
    return float(np.mean(pred == y[te])), f1, prec, rec


def evaluate(X, y, kind, splits, jobs, scale=False, fits=None):
    """Per split: (accuracy, macro-F1, macro-precision, macro-recall).

    scale: True divides by the maximum (keeps sparse input sparse), "standard" standardises; both fitted on the training part.
    fits: a list that receives the fitted classifiers."""
    classes = np.unique(y)
    if kind == "xgb" and jobs > 1 and fits is None:  # threads hardly speed up XGBoost on data of this size: one process per split instead
        from joblib import Parallel, delayed
        return Parallel(n_jobs=jobs)(delayed(one_split)(X, y, kind, run, split, 1, scale, classes) for run, split in enumerate(splits))
    return [one_split(X, y, kind, run, split, jobs, scale, classes, fits) for run, split in enumerate(splits)]


# ---------------------------------------------------------------- settings
DEFAULTS = {"gap": 4, "max_length": 5, "budget": 0, "curve_end": 10000, "support_floor": 0.0, "runs": 10, "test_size": 0.1, "dim": 128,
            "epochs": 50, "seed": 1}  # budget 0: thresholds by the elbow method


def resolve_settings(a, name, stored):
    """Settings for one dataset: the command line, else those of its stored results, else the defaults.

    `stored` is the info of an earlier run or {}. Adding methods to stored results under other
    settings would mix two experiments in one table, so that is refused."""
    s = argparse.Namespace(**vars(a))
    clash = []
    for key, default in DEFAULTS.items():
        asked, old = getattr(a, key), stored.get(key, default) if stored else None
        if asked is not None and old is not None and asked != old:
            clash.append(f"--{key.replace('_', '-')} {asked} (stored: {old})")
        setattr(s, key, asked if asked is not None else old if old is not None else default)
    if stored and stored.get("svm_c", 1.0) != SVM_C:  # results stored without C have C = 1
        clash.append(f"C = {SVM_C:g} of the linear SVMs (stored: {stored.get('svm_c', 1.0):g})")
    if clash and not a.force:
        sys.exit(f"{name}: stored results were made with other settings: {', '.join(clash)}.\n"
                 "Use --force to redo this dataset, or another --out-dir to keep both.")
    return s


# ---------------------------------------------------------------- one dataset
def embed(seq, cls, patterns, out, model, mode, a):
    stored = stored_vectors(out)
    usable, why = stored_embedding_matches(stored, seq, patterns, model=model, utility=mode, dim=a.dim, epochs=a.epochs, seed=a.seed)
    if not usable and why != "missing" and not a.force:
        print(f"  retraining {os.path.basename(out)}: {why}", flush=True)
    if not usable or a.force:
        sh([sys.executable, os.path.join(HERE, "hus2vec_embed.py"), "--seq", seq, "--classes", cls, "--patterns",
            patterns, "--model", model, "--utility-mode", mode, "--dim", str(a.dim), "--epochs", str(a.epochs),
            "--seed", str(a.seed), "--backend", "gensim", "--out", out])
        stored = out
    return load_vectors(stored)[1]


def coles(seq, cls, out, store, a, *more):
    """Vectors of the recurrent baseline, in a process of its own: PyTorch brings another OpenMP than XGBoost and scikit-learn."""
    sh([sys.executable, os.path.join(HERE, "hus2vec_coles.py"), "--seq", seq, "--classes", cls, "--dim", str(a.dim), "--epochs", str(a.epochs),
        "--seed", str(a.seed), "--store", store, "--out", out, *more])
    return np.load(out) if out.endswith(".npy") else load_vectors(out)[1]


def coles800(seq, cls, store, a):
    """The same with the vector length and learning rate of its authors. COLES_DEVICE=mps trains on the graphics unit of a Mac."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        return coles(seq, cls, os.path.join(d, "vectors.npy"), store, a, "--dim", "800", "--rate", "0.001",
                     "--threads", os.environ.get("COLES_THREADS", "2"), "--device", os.environ.get("COLES_DEVICE", "cpu"))


def run_dataset(name, a):
    seq, cls, work = prepare(name, a.out_dir)
    runs_csv, info_json = os.path.join(work, "benchmark_runs.csv"), os.path.join(work, "benchmark_info.json")
    a = resolve_settings(a, name, json.load(open(info_json)) if os.path.isfile(info_json) else {})
    done = {}  # method -> rows already computed (kept unless --force)
    known = [k for k, _, _ in METHODS if not k.startswith("coles") or importlib.util.find_spec("torch")]  # without PyTorch no CoLES
    if not set(a.methods.split(",")) - {""} <= set(known):
        sys.exit("CoLES needs PyTorch: .venv/bin/python3 -m pip install -r requirements.txt")
    if os.path.isfile(runs_csv) and os.path.isfile(info_json) and not a.force:
        for r in csv.DictReader(open(runs_csv)):
            done.setdefault(r["method"], []).append((name, r["method"], int(r["run"]), float(r["accuracy"]),
                                                     float(r["macro_f1"]), r.get("macro_precision") or "",
                                                     r.get("macro_recall") or ""))
        done = {k: v for k, v in done.items() if len(v) == a.runs}
        stale = [k for k in done if a.fill_metrics and k in MAIN and not done[k][0][5] or k in a.redo.split(",")]
        only = [k for k in a.methods.split(",") if k]
        redo = {k for k in known if (k not in done or k in stale) and (k in only if only else k not in ON_REQUEST or k in stale)}
        if not redo:
            print(f"{name}: results exist, skipping (use --force to redo)", flush=True)
            return
    else:
        only = [k for k in a.methods.split(",") if k]
        redo = {k for k in known if (k in only if only else k not in ON_REQUEST)}
    t_start = time.time()
    seqs = load_sequences(seq)
    y = np.array(load_labels(cls))
    n = len(seqs)
    base = os.path.basename(seq)[:-8]
    info = {"dataset": name, "sequences": n, "classes": int(len(np.unique(y))),
            "items": len({it for items, _ in seqs for it in items}),
            "avg_length": round(sum(len(items) for items, _ in seqs) / n, 1),
            "gap": a.gap, "max_length": a.max_length, "budget": a.budget, "curve_end": a.curve_end, "runs": a.runs, "test_size": a.test_size,
            "support_floor": a.support_floor, "dim": a.dim, "epochs": a.epochs, "seed": a.seed, "svm_c": SVM_C}
    print(f"== {name}: {n} sequences, {info['classes']} classes, {info['items']} items, "
          f"avg length {info['avg_length']} ==", flush=True)

    # 1. patterns: HUSPs (utility) and frequent sequential patterns (support), thresholds selected by the same rule
    t0 = time.time()
    hu_dir, fs_dir = os.path.join(work, "husp"), os.path.join(work, "frequent")
    hu_file = dataset_file(name, "husp", base + "_hus2vec_tfidf.txt", work=work)
    fs_file = dataset_file(name, "frequent", base + "_hus2vec_binary.txt", work=work)
    if done and exists(hu_file) and exists(fs_file):
        info = json.load(open(info_json))  # methods are being added: keep the patterns and settings already used
        mu, n_hu, ms, n_fs = (info[k] for k in ("minutil_ratio", "husps", "minsup_ratio", "frequent_patterns"))
    else:
        utility, mu, n_hu = select(seq, cls, hu_dir, a, "husp")
        mine(seq, cls, hu_dir, a, "--minutil", utility, "tfidf")
        support, ms, n_fs = select(seq, cls, fs_dir, a, "frequent")
        mine(seq, cls, fs_dir, a, "--minsup", support, "binary")
        hu_file, fs_file = os.path.join(hu_dir, base + "_hus2vec_tfidf.txt"), os.path.join(fs_dir, base + "_hus2vec_binary.txt")
        info.update(minutil=utility, minutil_ratio=mu, husps=n_hu, minsup=support, minsup_ratio=ms, frequent_patterns=n_fs,
                    seconds_mining=round(time.time() - t0, 1))
    print(f"  patterns: {n_hu} HUSPs at minutil ratio {mu:.3g}; {n_fs} frequent at minsup ratio {ms:.3g} "
          f"({info.get('seconds_mining', '-')} s incl. threshold search)", flush=True)

    # 2. embeddings (unsupervised, all sequences)
    t0 = time.time()
    models = {  # method -> (file, patterns, model, utility mode)
        "d2v_items": ("emb_items.txt", fs_file, "items", "none"), "sqn_sep": ("emb_sqn_sep.txt", fs_file, "sep", "none"),
        "sqn_sim": ("emb_sqn_sim.txt", fs_file, "sim", "none"), "hus_sep": ("emb_hus_sep.txt", hu_file, "sep", "none"),
        "hus_sim": ("emb_hus_sim.txt", hu_file, "sim", "none"), "hus_sep_u": ("emb_hus_sep_u.txt", hu_file, "sep", "repeat"),
        "hus_sim_u": ("emb_hus_sim_u.txt", hu_file, "sim", "repeat")}
    needs = {"hus_sep_u_xgb": ("hus_sep_u",), "hus_sep_u_rf": ("hus_sep_u",)}
    wanted = {m for k in redo for m in needs.get(k, (k,)) if m in models}
    emb = {k: embed(seq, cls, pat, os.path.join(work, f), model, mode, a) for k, (f, pat, model, mode) in models.items() if k in wanted}
    info["seconds_embedding"] = round(info.get("seconds_embedding", 0) + time.time() - t0, 1)
    print(f"  embeddings: {len(emb)} models, d={a.dim}, {time.time() - t0:.1f} s", flush=True)

    # 3. classification, same splits for every method
    from scipy.sparse import csr_matrix
    splits = [stratified_split(y, a.test_size, np.random.default_rng(a.seed + r)) for r in range(a.runs)]
    raw = raw_features(seqs) if redo & {"raw_xgb", "raw_rf", "raw_svm", "raw_rf_u", "raw_xgb_u"} else None

    def size():
        from bruteforce_husp import load
        from hus2vec_represent import size_features
        return size_features(load(seq))

    def with_profile():
        """The features of the items and, beside them, the 12 totals of the utility profile, which HUS2Vec-F knows as well."""
        from scipy.sparse import hstack
        from bruteforce_husp import load
        from hus2vec_represent import profile, read_patterns
        sets = load(seq)
        return hstack([raw, csr_matrix(profile(sets, read_patterns(sets, hu_file)[0]).astype(np.float32))], format="csr")

    def fused():
        from hus2vec_represent import build
        return build(seq, hu_file, dim=a.dim, epochs=a.epochs, seed=a.seed, jobs=min(a.jobs, 3), store=os.path.join(a.out_dir, "vectors"))[1]

    def recurrent():
        if "coles" not in emb:
            emb["coles"] = coles(seq, cls, os.path.join(work, "emb_coles.txt"), os.path.join(a.out_dir, "vectors"), a)
        return emb["coles"]
    plan = {"raw_xgb": (lambda: raw, "xgb", False), "raw_rf": (lambda: raw, "rf", False), "raw_svm": (lambda: raw, "svm", True),
            "raw_rf_u": (with_profile, "rf", False), "raw_xgb_u": (with_profile, "xgb", False),
            "hus_size": (size, "svm", "standard"),
            "husp_sparse": (lambda: csr_matrix(load_vectors(hu_file)[1]), "svm", False), "hus_f": (fused, "fused", False),
            "coles": (recurrent, "svm", False), "coles_xgb": (recurrent, "xgb", False),
            "coles800_xgb": (lambda: coles800(seq, cls, os.path.join(a.out_dir, "vectors"), a), "xgb", False),
            "hus_sep_u_xgb": (lambda: emb["hus_sep_u"], "xgb", False), "hus_sep_u_rf": (lambda: emb["hus_sep_u"], "rf", False)}
    rows = []
    info["seconds_classify"] = json.load(open(info_json)).get("seconds_classify", {}) if done else {}
    for key, _, _ in METHODS:
        if key not in redo:
            rows += done.get(key, [])
            continue
        X, kind, scale = plan.get(key, (lambda: emb[key], "svm", False))
        x, t0, fits = X(), time.time(), []
        res = evaluate(x, y, kind, splits, a.jobs, scale, fits)
        info["seconds_classify"][key] = round(time.time() - t0, 1)
        if kind == "fused":
            info["levels_used"] = [int(f.uses_levels) for f in fits]
        acc, f1, prec, rec = np.mean(res, axis=0)
        drift = ""
        if key in done and not np.allclose([r[0] for r in res], [r[3] for r in done[key]], atol=1e-9):
            drift = f"  (stored accuracy was {np.mean([r[3] for r in done[key]]):.4f})"
        print(f"  {LABEL[key]:<24} accuracy {acc:.4f} ({np.std([r[0] for r in res]):.3f})  P {prec:.3f} R {rec:.3f} F1 {f1:.3f}  "
              f"[{info['seconds_classify'][key]} s]{drift}", flush=True)
        rows += [(name, key, run, *r) for run, r in enumerate(res)]
    info["seconds_total"] = round(time.time() - t_start, 1)
    with open(runs_csv + ".tmp", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "method", "run", "accuracy", "macro_f1", "macro_precision", "macro_recall"])
        w.writerows(rows)
    with open(info_json + ".tmp", "w") as f:
        json.dump(info, f, indent=1)
    for path in (runs_csv, info_json):  # a stopped run must not leave half a file
        os.replace(path + ".tmp", path)


# ---------------------------------------------------------------- report over datasets
def load_results(names, bench_dir):
    data, infos = {}, {}
    for name in names:
        work = os.path.join(bench_dir, name)
        runs_csv = os.path.join(work, "benchmark_runs.csv")
        if not os.path.isfile(runs_csv):
            continue
        infos[name] = json.load(open(os.path.join(work, "benchmark_info.json")))
        data[name] = {}
        for r in csv.DictReader(open(runs_csv)):
            m = data[name].setdefault(r["method"], {k: [] for k, _ in METRICS})
            for k, col in METRICS:  # precision and recall are missing from older runs
                m[k].append(float(r.get(col) or "nan"))
    return data, infos


def average_ranks(data, keys, metric="acc"):
    from scipy.stats import rankdata
    ranks = np.array([rankdata([-np.mean(data[d][k][metric]) for k in keys]) for d in data])
    return dict(zip(keys, ranks.mean(axis=0)))


def split_test(x, o, test_size=0.0):
    """Paired t-test over the splits. test_size > 0: the variance is corrected for training sets that overlap
    between the splits (corrected resampled t-test, Nadeau and Bengio, 2003)."""
    from scipy import stats
    d = np.array(x) - np.array(o)
    if np.allclose(d, 0, atol=1e-5):  # the result files hold six digits
        return 1.0
    scale = 1 / len(d) + (test_size / (1 - test_size))
    return float(2 * stats.t.sf(abs(d.mean()) / np.sqrt(d.var(ddof=1) * scale), len(d) - 1))


def win_tie_loss(data, ours, other, alpha=0.05, metric="acc", test_size=0.0):
    """Per dataset: test on per-split values (same splits)."""
    w = t = l = 0
    for d in data:
        x, o = np.array(data[d][ours][metric]), np.array(data[d][other][metric])
        p = split_test(x, o, test_size)
        if p < alpha and x.mean() > o.mean():
            w += 1
        elif p < alpha and x.mean() < o.mean():
            l += 1
        else:
            t += 1
    return w, t, l


def holm_wilcoxon(data, ours, others, metric, by_source=False):
    """Wilcoxon signed-rank test over the tasks (Demsar, 2006), p-values adjusted by Holm's method.
    by_source: tasks from the same data (retail2_*, tafeng_*, ..., the generated databases) count once, with their mean."""
    from scipy import stats
    groups = {}
    for d in data:
        source = "synth" if d.startswith("synth") else d.split("_")[0]
        groups.setdefault(source if by_source else d, []).append(d)
    value = lambda k: [np.mean([np.mean(data[d][k][metric]) for d in ds]) for ds in groups.values()]
    # rounded, so that equal differences tie and equal means give zero whatever the rounding error of the means
    p = {k: float(stats.wilcoxon(np.round(np.subtract(value(ours), value(k)), 9)).pvalue) for k in others}
    out, top = {}, 0.0
    for i, k in enumerate(sorted(p, key=p.get)):
        top = max(top, min(1.0, p[k] * (len(p) - i)))
        out[k] = top
    return out, len(groups)


def report(names, a):
    data, infos = load_results(names, a.out_dir)
    if not data:
        sys.exit("no results to report")
    order = [d for d in names if d in data]
    keys = [k for k in MAIN if all(k in data[d] for d in order)]
    if len(keys) < len(MAIN):
        print(f"left out, not stored for every dataset: {', '.join(LABEL[k] for k in MAIN if k not in keys)}\n")
    ours = [k for k in OURS if k in keys]
    aux = [k for k, _, fam in METHODS if fam == "aux" and all(k in data[d] for d in order)]
    ranks = average_ranks(data, keys)
    mean_acc = {k: float(np.mean([np.mean(data[d][k]["acc"]) for d in order])) for k in keys}

    with open(os.path.join(a.out_dir, a.report_prefix + "_summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "method"] + [c for _, col in METRICS for c in (col, col + "_std")])
        for d in order:
            for k in keys + aux:
                r = data[d][k]
                w.writerow([d, LABEL[k]] + [f"{f(r[m]):.4f}" for m, _ in METRICS for f in (np.mean, np.std)])

    lines = ["## Datasets", "",
             "| dataset | sequences | classes | items | avg length | minutil ratio | HUSPs | minsup ratio | frequent patterns |",
             "|---|---|---|---|---|---|---|---|---|"]
    for d in order:
        i = infos[d]
        lines.append(f"| {d} | {i['sequences']} | {i['classes']} | {i['items']} | {i['avg_length']} | "
                     f"{i['minutil_ratio']:.3g} | {i['husps']} | {i['minsup_ratio']:.3g} | {i['frequent_patterns']} |")
    lines += ["", "## Accuracy, mean over the splits (best per dataset in bold)", "",
              "| dataset | " + " | ".join(LABEL[k] for k in keys) + " |", "|---|" + "---|" * len(keys)]
    for d in order:
        means = {k: np.mean(data[d][k]["acc"]) for k in keys}
        top = max(means.values())
        cells = [(f"**{means[k]:.3f}**" if means[k] >= top - 1e-12 else f"{means[k]:.3f}") for k in keys]
        lines.append(f"| {d} | " + " | ".join(cells) + " |")
    lines.append("| **mean accuracy** | " + " | ".join(f"{mean_acc[k]:.3f}" for k in keys) + " |")
    lines.append("| **average rank** | " + " | ".join(f"{ranks[k]:.2f}" for k in keys) + " |")
    for m, title in (("prec", "Macro-precision"), ("rec", "Macro-recall"), ("macro", "Macro-F1")):
        lines += ["", f"## {title}, mean over the splits (best per dataset in bold; - = not recorded)", "",
                  "| dataset | " + " | ".join(LABEL[k] for k in keys) + " |", "|---|" + "---|" * len(keys)]
        table = {d: {k: float(np.mean(data[d][k][m])) for k in keys} for d in order}
        for d in order:
            top = np.nanmax(list(table[d].values()))
            lines.append(f"| {d} | " + " | ".join("-" if np.isnan(v) else f"**{v:.3f}**" if v >= top - 1e-12 else f"{v:.3f}"
                                                  for v in table[d].values()) + " |")
        means = [float(np.mean([table[d][k] for d in order])) for k in keys]
        lines.append("| **mean** | " + " | ".join("-" if np.isnan(v) else f"{v:.3f}" for v in means) + " |")
    lines += ["", "## Wins / ties / losses per dataset (paired t-test on the splits, p < 0.05)", "",
              "| against | " + " | ".join(LABEL[o] for o in ours) + " |", "|---|" + "---|" * len(ours)]
    for k in keys:
        if k in ours:
            continue
        lines.append(f"| {LABEL[k]} | " + " | ".join("%d / %d / %d" % win_tie_loss(data, o, k) for o in ours) + " |")
    if "hus_f" in keys and len(order) >= 6:
        others = [k for k in keys if k != "hus_f"]
        size = infos[order[0]].get("test_size", 0.1)
        tests = [holm_wilcoxon(data, "hus_f", others, m, src) for src in (False, True) for m in ("acc", "macro")]
        tests = [t for t in tests if t[1] >= 6]  # with fewer pairs the test cannot reach 0.05
        names = [f"p {m}, {t[1]} {unit}" for t, (unit, m) in zip(tests, [(u, m) for u in ("tasks", "sources")
                                                                         for m in ("accuracy", "F1")])]
        lines += ["", "## HUS2Vec-F under stricter tests", "",
                  "Corrected resampled t-test per dataset (p < 0.05), and Wilcoxon signed-rank test over the datasets with",
                  "Holm-adjusted p. Sources: tasks built from the same data count once, with their mean.", "",
                  "| against | accuracy W / T / L | F1 W / T / L | " + " | ".join(names) + " |", "|---" * (3 + len(names)) + "|"]
        for k in others:
            wtl = ["%d / %d / %d" % win_tie_loss(data, "hus_f", k, metric=m, test_size=size) for m in ("acc", "macro")]
            lines.append(f"| {LABEL[k]} | " + " | ".join(wtl + [f"{t[0][k]:.3f}" for t in tests]) + " |")
    pairs = [k for k in ("hus_sep_u", "hus_sep_u_xgb", "hus_sep_u_rf", "coles", "coles_xgb", "coles800_xgb") if k in keys + aux]
    lines += ["", "## Other classifiers on the same embedding (accuracy)", "",
              "| dataset | " + " | ".join(LABEL[k] for k in pairs) + " |", "|---" * (1 + len(pairs)) + "|"]
    for d in order:
        lines.append(f"| {d} | " + " | ".join(f"{np.mean(data[d][k]['acc']):.3f}" for k in pairs) + " |")
    text = "\n".join(lines) + "\n"
    with open(os.path.join(a.out_dir, a.report_prefix + "_report.md"), "w") as f:
        f.write(text)
    print(text)
    plots(data, order, keys, ranks, a)


# ---------------------------------------------------------------- charts
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e5e4e0", "#fcfcfb"
FAMILY_COLOR = {"raw": "#2a78d6", "embedding": "#1baf7a", "hus2vec": "#eb6834"}
FAMILY_NAME = {"raw": "raw item features", "embedding": "earlier embeddings + linear SVM", "hus2vec": "HUS2Vec"}


def plots(data, order, keys, ranks, a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Patch
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                         "ytick.color": INK, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
                         "savefig.facecolor": SURFACE})

    # 1. average rank: one bar per method, colour = method family
    by_rank = sorted(keys, key=lambda k: ranks[k])
    fig, ax = plt.subplots(figsize=(8.2, 0.42 * len(keys) + 1.5))
    pos = np.arange(len(by_rank))[::-1]
    ax.barh(pos, [ranks[k] for k in by_rank], height=0.62, color=[FAMILY_COLOR[FAMILY[k]] for k in by_rank])
    for p, k in zip(pos, by_rank):
        ax.text(ranks[k] + 0.08, p, f"{ranks[k]:.2f}", va="center", ha="left", color=INK)
    ax.set_yticks(pos)
    ax.set_yticklabels([LABEL[k] for k in by_rank])
    ax.set_xlim(0, max(ranks.values()) + 0.9)
    ax.set_xlabel(f"average rank by accuracy over {len(order)} datasets (1 = best)")
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0)
    ax.legend(handles=[Patch(color=FAMILY_COLOR[f], label=FAMILY_NAME[f]) for f in ("hus2vec", "embedding", "raw")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, borderaxespad=0.2,
              handlelength=1.2, columnspacing=1.6)
    ax.set_title("Which method ranks best across the datasets", loc="left", color=INK, fontsize=12, pad=28)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out_dir, a.report_prefix + "_ranks.png"), dpi=160)
    plt.close(fig)

    # 2. accuracy table as a heatmap: gap to the best method of each dataset (one hue, light = close)
    acc = np.array([[np.mean(data[d][k]["acc"]) for k in keys] for d in order])
    gap = acc.max(axis=1, keepdims=True) - acc
    cmap = LinearSegmentedColormap.from_list("gap", ["#eaf2fc", "#2a78d6", "#123a6b"])
    fig, ax = plt.subplots(figsize=(1.02 * len(keys) + 1.8, 0.46 * len(order) + 2.4))
    vmax = max(0.25, float(np.quantile(gap, 0.95)))
    ax.imshow(gap, cmap=cmap, vmin=0, vmax=vmax, aspect="auto")
    for i in range(len(order)):
        for j in range(len(keys)):
            best = gap[i, j] < 1e-12
            ax.text(j, i, f"{acc[i, j]:.3f}", ha="center", va="center", fontsize=9,
                    color="#ffffff" if gap[i, j] > 0.3 * vmax else INK, fontweight="bold" if best else "normal")
    ax.set_xticks(range(len(keys)))
    ax.set_xticklabels([LABEL[k].replace(" + ", "\n+ ").replace(" (", "\n(") for k in keys], rotation=0, fontsize=8.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.set_xticks(np.arange(-0.5, len(keys)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(order)), minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=2)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel("accuracy (bold = best of the dataset); darker cell = further below that dataset's best", labelpad=10)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out_dir, a.report_prefix + "_accuracy.png"), dpi=160)
    plt.close(fig)


def main():
    np.seterr(all="ignore")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datasets", default="synth,synth5,synthhard,synthorder," + ",".join(SQN2VEC))
    ap.add_argument("--runs", type=int, help="default 10")
    ap.add_argument("--test-size", type=float, help="default 0.1")
    ap.add_argument("--curve-end", type=int, help="number of patterns at which the curve of the elbow method ends (default 10000)")
    ap.add_argument("--budget", type=int, help="the lowest threshold with at most this many patterns instead of the elbow method (default 0: elbow)")
    ap.add_argument("--ladder", type=float, default=0.8, help="threshold multiplier per step of the search")
    ap.add_argument("--gap", type=int, help="default 4")
    ap.add_argument("--max-length", type=int, help="default 5")
    ap.add_argument("--support-floor", type=float,
                    help="HUSPs must also occur in at least this fraction of the sequences (default 0 = off); needed on "
                         "skewed real data such as Online Retail II, where a few sequences hold most of the utility")
    ap.add_argument("--dim", type=int, help="default 128")
    ap.add_argument("--epochs", type=int, help="default 50")
    ap.add_argument("--seed", type=int, help="default 1")
    ap.add_argument("--jobs", type=int, default=4, help="threads for Random Forest and XGBoost")
    ap.add_argument("--mine-timeout", type=int, default=1800, help="time limit in seconds for one count of the threshold search")
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "datasets", "Benchmark"))
    ap.add_argument("--report-prefix", default="benchmark",
                    help="file name prefix of the summary, report and figures (use another one for a subset)")
    ap.add_argument("--methods", default="", help="compute only these method keys (comma separated); others are left as stored")
    ap.add_argument("--fill-metrics", action="store_true",
                    help="recompute stored methods that lack macro-precision and macro-recall (older runs)")
    ap.add_argument("--redo", default="", help="compute these stored methods again, with the stored settings and patterns")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-report", action="store_true")
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    names = [d for d in a.datasets.split(",") if d]
    unknown = [k for k in a.methods.split(",") if k and k not in LABEL]
    if unknown:
        sys.exit(f"unknown method(s) {', '.join(unknown)}; choose from {', '.join(LABEL)}")
    os.makedirs(a.out_dir, exist_ok=True)
    if not a.report_only:
        for name in names:
            run_dataset(name, a)
    if not a.no_report:
        report(names, a)


if __name__ == "__main__":
    main()
