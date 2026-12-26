#!/usr/bin/env python3
"""Selects the minimum utility of the HUSPs, or the minimum support of the frequent patterns, by the elbow method. No class label is used.

The threshold starts at 50% of the total utility, or 90% of the sequences, and is lowered by a factor of 0.8 until more than --curve-end patterns are found
(10,000), or until it is negligible. A pattern belongs to the result of every threshold up to its own utility or support, so this last run tells how many
patterns there are at every higher threshold. The curve of these numbers ends at the last threshold with at most --curve-end patterns, so the start and the
factor only change the run time. The elbow is its point farthest from the straight line between the two ends, with the threshold on a logarithmic axis and
both axes scaled to [0, 1] (Section 4.2 of the paper).

usage: hus2vec_elbow.py --seq <name>.zip [--support] [--gap 4] [--max-length 5] [--support-floor 0.01] [--curve-end 10000] [--chart FILE.png]
Prints the threshold for the Java program (--minutil, with --support --minsup). hus2vec_benchmark.py and the scripts after it select their thresholds in
this way; its older rule, the lowest threshold with at most --budget patterns, is lowest_threshold().
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from hus2vec_files import exists, sequence_file  # noqa: E402

SETTINGS = {"gap": 4, "max_length": 5, "budget": 0, "curve_end": 10000, "support_floor": 0.0}  # budget 0: the elbow method
FLAG, START = {"husp": "--minutil", "frequent": "--minsup"}, {"husp": 0.5, "frequent": 0.9}
NAME = {"husp": "HUSPs", "frequent": "frequent patterns"}


# ---------------------------------------------------------------- the curve and its elbow
def knee_index(x, y):
    """Index of the point farthest from the chord between the first and last points."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 3:
        return int(np.argmax(y)) if len(x) else 0
    xn = (x - x.min()) / (x.max() - x.min() or 1.0)
    yn = (y - y.min()) / (y.max() - y.min() or 1.0)
    x0, y0, x1, y1 = xn[0], yn[0], xn[-1], yn[-1]
    denom = np.hypot(x1 - x0, y1 - y0) or 1.0
    dist = np.abs((y1 - y0) * xn - (x1 - x0) * yn + x1 * y0 - y1 * x0) / denom
    return int(np.argmax(dist))


def curve(values, end):
    """Thresholds, descending, and their numbers of patterns, down to the last threshold with at most `end` patterns.

    values: the utilities (or supports) of all patterns at some threshold with more than `end` patterns, or of all patterns there are."""
    x, number = np.unique(np.asarray(values, dtype=np.int64), return_counts=True)
    x, y = x[::-1], np.cumsum(number[::-1])
    return x[y <= end], y[y <= end]


def elbow(values, end):
    """(threshold, number of patterns) at the elbow of the curve"""
    x, y = curve(values, end)
    if not len(x):
        raise ValueError(f"already the highest threshold gives more than {end} patterns")
    k = knee_index(np.log10(x), y)
    return int(x[k]), int(y[k])


# ---------------------------------------------------------------- the miner
def statistic(out_dir, name, key):
    with open(os.path.join(out_dir, name + "_hus2vec_stats.txt")) as f:
        return int(re.search(rf"^{key}\s*:\s*(\d+)", f.read(), re.M)[1])


def pattern_count(stats_path):
    for line in open(stats_path):
        if line.startswith("HUSPs  "):
            return int(line.split(":")[1])
    raise ValueError("no pattern count in " + stats_path)


def mine(seq, cls, out_dir, a, flag, value, weight=None, limit=0):
    """Runs the miner; flag: --minutil, --minsup or one of them with -ratio. With a weight it writes the vectors, with a limit it only counts the patterns
    and stops when there are more; otherwise it writes the list of the patterns."""
    cmd = ["java", "-Xmx8g", "-cp", os.path.join(ROOT, "out"), "hus2vec.HUS2Vec", "--input", seq, *(["--classes", cls] if cls else []),
           flag, f"{value:.8g}" if flag.endswith("-ratio") else str(value), "--gap", str(a.gap), "--max-length", str(a.max_length), "--out-dir", out_dir, "--quiet"]
    cmd += ["--weight", weight, "--no-patterns"] if weight else ["--no-embed"]
    if limit:
        cmd += ["--no-patterns", "--max-patterns", str(limit)]
    if a.support_floor > 0 and flag.startswith("--minutil"):
        cmd += ["--pattern-support-ratio", str(a.support_floor)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=a.mine_timeout if limit else None)


def ladder(seq, cls, out_dir, a, family, most, start=None):
    """[(threshold as a share, number of patterns)] while the threshold is lowered step by step, up to the first one with more than `most` patterns.
    The number is None if the time limit ended the count."""
    name, value, steps = os.path.basename(seq)[:-8], start or START[family], []
    lowest = 1e-7 if family == "husp" else None
    while lowest is None or value >= lowest:
        try:
            mine(seq, cls, out_dir, a, FLAG[family] + "-ratio", value, limit=most)
        except subprocess.TimeoutExpired:
            return steps + [(value, None)]
        steps.append((value, pattern_count(os.path.join(out_dir, name + "_hus2vec_stats.txt"))))
        if steps[-1][1] > most or family == "husp" and statistic(out_dir, name, "minutil") == 1:
            return steps
        lowest = lowest or 1.5 / statistic(out_dir, name, "sequences")  # a frequent pattern occurs in at least two sequences
        value *= a.ladder
    return steps


# ---------------------------------------------------------------- the two rules
def pattern_values(path, family):
    """The utility, or the support, of every pattern in a list of the miner."""
    key = re.compile(r"#UTIL:\s*(\d+)" if family == "husp" else r"#SUP:\s*(\d+)")
    with open(path) as f:
        return np.array([int(key.search(line)[1]) for line in f if line.strip()], dtype=np.int64)


def curve_values(seq, cls, out_dir, a, family):
    """The utilities, or supports, that give the curve down to a.curve_end patterns."""
    name, last = os.path.basename(seq)[:-8], None
    if family == "husp" and a.support_floor > 0:  # perhaps the minimum support alone leaves no more patterns than that
        try:
            mine(seq, cls, out_dir, a, "--minutil", 1, limit=a.curve_end)
            last = ("--minutil", 1) if pattern_count(os.path.join(out_dir, name + "_hus2vec_stats.txt")) <= a.curve_end else None
        except subprocess.TimeoutExpired:
            pass
    if not last:
        steps = ladder(seq, cls, out_dir, a, family, a.curve_end)
        if steps[-1][1] is None:
            print(f"  {name}: the time limit of {a.mine_timeout} s ends the curve of the {NAME[family]} early", flush=True)
            steps.pop()
        if not steps or not steps[-1][1]:
            raise ValueError(f"{name}: no {NAME[family]} found")
        last = (FLAG[family] + "-ratio", steps[-1][0])
    mine(seq, cls, out_dir, a, *last)
    path = os.path.join(out_dir, name + "_husp.txt")
    values = pattern_values(path, family)
    os.remove(path)
    return values


def lowest_threshold(seq, cls, out_dir, a, family):
    """The older rule: the lowest threshold of the ladder with at most a.budget patterns, as a whole number."""
    name = os.path.basename(seq)[:-8]
    good = [s for s in ladder(seq, cls, out_dir, a, family, a.budget) if s[1] and s[1] <= a.budget]
    if not good:
        raise ValueError(f"{name}: no threshold gives 1 to {a.budget} {NAME[family]}")
    mine(seq, cls, out_dir, a, FLAG[family] + "-ratio", good[-1][0], limit=a.budget)
    return statistic(out_dir, name, FLAG[family][2:]), good[-1][1]


def select(seq, cls, out_dir, a, family):
    """(threshold, share of the total utility or of the sequences, number of patterns) for the settings a; a.budget > 0 asks for the older rule."""
    t, n = lowest_threshold(seq, cls, out_dir, a, family) if a.budget else elbow(curve_values(seq, cls, out_dir, a, family), a.curve_end)
    return t, t / statistic(out_dir, os.path.basename(seq)[:-8], "total utility" if family == "husp" else "sequences"), n


def stored_threshold(info, family):
    """(option of the miner, value) for the threshold in benchmark_info.json; older runs stored only the share."""
    key = FLAG[family][2:]
    return (FLAG[family], info[key]) if key in info else (FLAG[family] + "-ratio", info[key + "_ratio"])


# ---------------------------------------------------------------- command line
def chart(values, end, total, family, title, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x, y = curve(values, end)
    t, n = elbow(values, end)
    fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=160)
    ax.plot(100 * x / total, y, color="#2a78d6", linewidth=1.8)
    ax.plot([100 * x[0] / total, 100 * x[-1] / total], [y[0], y[-1]], color="#52514e", linewidth=0.8, linestyle="--")
    ax.plot([100 * t / total], [n], marker="o", markersize=7, color="#eb6834", markeredgecolor="white", linestyle="none", label=f"elbow: {100 * t / total:.3g}%, {n:,} patterns")
    ax.set_xscale("log")
    ax.set_xlabel(("minimum utility, % of the total utility" if family == "husp" else "minimum support, % of the sequences") + " (log axis)", color="#52514e")
    ax.set_ylabel(NAME[family], color="#52514e")
    ax.set_title(title, loc="left", fontsize=10)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seq", type=sequence_file, required=True)
    ap.add_argument("--support", action="store_true", help="the minimum support of the frequent patterns instead of the minimum utility")
    ap.add_argument("--gap", type=int, default=4)
    ap.add_argument("--max-length", type=int, default=5)
    ap.add_argument("--support-floor", type=float, default=0.0, help="HUSPs must also occur in this share of the sequences (0.01 for purchase data)")
    ap.add_argument("--curve-end", type=int, default=SETTINGS["curve_end"])
    ap.add_argument("--chart")
    a = ap.parse_args()
    a.budget, a.ladder, a.mine_timeout = 0, 0.8, 1800
    family, name = "frequent" if a.support else "husp", os.path.basename(a.seq)[:-8]
    with tempfile.TemporaryDirectory() as d:
        cls = a.seq[:-8] + "_class.txt"
        values = curve_values(a.seq, cls if exists(cls) else None, d, a, family)
        total = statistic(d, name, "sequences" if a.support else "total utility")
    (x, y), (t, n) = curve(values, a.curve_end), elbow(values, a.curve_end)
    floor = f" --pattern-support-ratio {a.support_floor:g}" if a.support_floor and not a.support else ""
    print(f"{name}: elbow at {t} ({t / total:.4%} of {'the sequences' if a.support else 'the total utility'}), {n} {NAME[family]}; the curve ends at {x[-1]} with {y[-1]}\n"
          f"options for the miner: {FLAG[family]} {t} --gap {a.gap} --max-length {a.max_length}{floor}")
    if a.chart:
        chart(values, a.curve_end, total, family, name, a.chart)


if __name__ == "__main__":
    main()
