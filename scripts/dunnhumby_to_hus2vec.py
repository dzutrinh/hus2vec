#!/usr/bin/env python3
"""Convert dunnhumby "The Complete Journey" into labeled high-utility sequence databases.

Source: the data files of the R package completejourney
(https://github.com/bradleyboehmke/completejourney, data/transactions.rds,
data/demographics.rda): one year of grocery purchases of 2,469 households, with
demographics for 801 of them. Reading the R files needs the `rdata` package.

Sequence = one household; itemset = one basket (basket_id), in time order; item =
product_id; utility = sales_value in cents (real). Rows with quantity or sales value
not above zero are dropped.

Four labeled databases are written to <out>/<task>/<task>_{seq,class,items}.txt:

  dunnhumby_age     households with demographics; label = age group (native, 6 classes)
  dunnhumby_income  same; label = income, the 12 native bands merged into
                    "under 35K", "35-74K", "75K+"
  dunnhumby_kids    same; label = "kids" if kids_count is 1 or more, else "none"
  dunnhumby_spend   all households, baskets of weeks 1..--cutoff-week only; label =
                    "high" if the household's spend after that week is at or above the
                    median, else "low" (the future predicted from the past)

usage: dunnhumby_to_hus2vec.py [--dir datasets/Dunnhumby] [--out datasets/Benchmark] [--cutoff-week 39]
The other scripts find the files there; they come before datasets/<name>.zip.
"""
import argparse
import collections
import os
import statistics
import warnings

from hus2vec_io import downloaded

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INCOME = {"Under 15K": "under 35K", "15-24K": "under 35K", "25-34K": "under 35K", "35-49K": "35-74K", "50-74K": "35-74K"}


def read_r(path):
    import rdata
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        conv = rdata.conversion.convert(rdata.parser.parse_file(downloaded(path)))
    return next(iter(conv.values())) if isinstance(conv, dict) else conv


def write_db(out, task, households, sequences, labels, items):
    d = os.path.join(out, task)
    os.makedirs(d, exist_ok=True)
    counts = collections.Counter()
    with open(os.path.join(d, task + "_seq.txt"), "w") as seq_w, open(os.path.join(d, task + "_class.txt"), "w") as cls_w:
        for h in households:
            parts, su = [], 0
            for basket in sequences[h]:
                for it in sorted(basket):
                    parts.append(f"{it}[{basket[it]}]")
                    su += basket[it]
                parts.append("-1")
            seq_w.write(" ".join(parts) + f" -2 SUtility:{su}\n")
            cls_w.write(labels[h] + "\n")
            counts[labels[h]] += 1
    with open(os.path.join(d, task + "_items.txt"), "w") as f:
        f.writelines(f"{i}\t{code}\n" for code, i in items.items())
    print(f"{task}: {len(households)} sequences, labels {dict(sorted(counts.items()))} -> {d}")


def write_store(store, name, ids, sequences, header, info):
    """Full database in SPMF format for later use: <store>/<name>_seq.txt and a row-aligned
    <name>_info.tsv (one line per sequence: its id and whatever attributes the source has)."""
    os.makedirs(store, exist_ok=True)
    with open(os.path.join(store, name + "_seq.txt"), "w") as seq_w, open(os.path.join(store, name + "_info.tsv"), "w") as inf_w:
        inf_w.write("\t".join(header) + "\n")
        for c in ids:
            parts, su = [], 0
            for basket in sequences[c]:
                for it in sorted(basket):
                    parts.append(f"{it}[{basket[it]}]")
                    su += basket[it]
                parts.append("-1")
            seq_w.write(" ".join(parts) + f" -2 SUtility:{su}\n")
            inf_w.write("\t".join(str(x) for x in info(c)) + "\n")
    print(f"store: {len(ids)} sequences -> {os.path.join(store, name + '_seq.txt')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=os.path.join(ROOT, "datasets", "Dunnhumby"))
    ap.add_argument("--out", default=os.path.join(ROOT, "datasets", "Benchmark"))
    ap.add_argument("--cutoff-week", type=int, default=39)
    ap.add_argument("--store", default=os.path.join(ROOT, "datasets", "Benchmark", "dunnhumby"),
                    help="folder for the full database in SPMF format (all sequences, no task filter)")
    a = ap.parse_args()

    tx = read_r(os.path.join(a.dir, "transactions.rds"))
    demo = read_r(os.path.join(a.dir, "demographics.rda"))
    items = {}
    baskets = collections.defaultdict(dict)     # household -> {basket_id: [timestamp, week, {item: utility}]}
    rows = kept = 0
    for h, b, p, q, v, w, t in zip(tx["household_id"], tx["basket_id"], tx["product_id"], tx["quantity"],
                                   tx["sales_value"], tx["week"], tx["transaction_timestamp"]):
        rows += 1
        if not (q > 0 and v > 0):
            continue
        kept += 1
        it = items.setdefault(str(p), len(items) + 1)
        rec = baskets[str(h)].setdefault(str(b), [t, int(w), {}])
        rec[0] = min(rec[0], t)
        rec[2][it] = rec[2].get(it, 0) + max(1, int(round(v * 100)))
    households = sorted(baskets, key=int)
    ordered = {h: sorted(baskets[h].items(), key=lambda kv: (kv[1][0], kv[0])) for h in households}
    print(f"{rows} rows read, {kept} kept, {len(households)} households, "
          f"{sum(len(v) for v in ordered.values())} baskets, {len(items)} products")

    full = {h: [rec[2] for _, rec in ordered[h]] for h in households}
    age, income, kids, raw = {}, {}, {}, {}
    for h, ag, inc, kc in zip(demo["household_id"], demo["age"], demo["income"], demo["kids_count"]):
        h = str(h)
        if h in full:
            raw[h] = (str(ag), str(inc), str(kc))
            age[h] = str(ag)
            income[h] = INCOME.get(str(inc), "75K+")
            kids[h] = "none" if str(kc) == "0" else "kids"
    known = [h for h in households if h in age]
    write_db(a.out, "dunnhumby_age", known, full, age, items)
    write_db(a.out, "dunnhumby_income", known, full, income, items)
    write_db(a.out, "dunnhumby_kids", known, full, kids, items)

    past = {h: [rec[2] for _, rec in ordered[h] if rec[1] <= a.cutoff_week] for h in households}
    later = {h: sum(sum(rec[2].values()) for _, rec in ordered[h] if rec[1] > a.cutoff_week) for h in households}
    observed = [h for h in households if past[h]]
    median = statistics.median(later[h] for h in observed)
    write_db(a.out, "dunnhumby_spend", observed, past, {h: "high" if later[h] >= median else "low" for h in observed}, items)
    write_store(a.store, "dunnhumby", households, full, ["household_id", "age", "income", "kids_count", "baskets"],
                lambda h: (h, *raw.get(h, ("", "", "")), len(full[h])))
    with open(os.path.join(a.store, "dunnhumby_items.txt"), "w") as f:
        f.writelines(f"{i}\t{code}\n" for code, i in items.items())
    print(f"cutoff week {a.cutoff_week}; median later spend {median / 100:.2f} USD")


if __name__ == "__main__":
    main()
