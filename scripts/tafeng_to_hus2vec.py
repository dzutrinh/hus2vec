#!/usr/bin/env python3
"""Convert the Ta-Feng grocery dataset into labeled high-utility sequence databases.

Source file: ta_feng_all_months_merged.csv (November 2000 to February 2001; columns
TRANSACTION_DT, CUSTOMER_ID, AGE_GROUP, PIN_CODE, PRODUCT_SUBCLASS, PRODUCT_ID, AMOUNT,
ASSET, SALES_PRICE).

Sequence = one customer; itemset = one shopping day, in date order; item = PRODUCT_ID;
utility = SALES_PRICE (the amount paid for the line, in NT$). Rows with a quantity or
price not above zero are dropped.

Three labeled databases are written to <out>/<task>/<task>_{seq,class,items}.txt:

  tafeng_age     customers with >= --min-visits shopping days and a known age group;
                 label = AGE_GROUP (native, 10 classes)
  tafeng_area    same customers with a known residence area; label = PIN_CODE (native)
  tafeng_repeat  shopping days before --cutoff, customers with >= 2 of them;
                 label = "repeat" if the customer shops on or after the cutoff, else "lapsed"

usage: tafeng_to_hus2vec.py [--csv datasets/TaFeng/ta_feng_all_months_merged.csv]
                            [--out datasets/Benchmark] [--min-visits 3] [--cutoff 2001-02-01]
The other scripts find the files there; they come before datasets/<name>.zip.
"""
import argparse
import collections
import csv
import datetime
import os

from hus2vec_io import downloaded

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def write_db(out, task, customers, sequences, labels, items):
    d = os.path.join(out, task)
    os.makedirs(d, exist_ok=True)
    counts = collections.Counter()
    with open(os.path.join(d, task + "_seq.txt"), "w") as seq_w, open(os.path.join(d, task + "_class.txt"), "w") as cls_w:
        for c in customers:
            parts, su = [], 0
            for basket in sequences[c]:
                for it in sorted(basket):
                    parts.append(f"{it}[{basket[it]}]")
                    su += basket[it]
                parts.append("-1")
            seq_w.write(" ".join(parts) + f" -2 SUtility:{su}\n")
            cls_w.write(labels[c] + "\n")
            counts[labels[c]] += 1
    with open(os.path.join(d, task + "_items.txt"), "w") as f:
        f.writelines(f"{i}\t{code}\n" for code, i in items.items())
    print(f"{task}: {len(customers)} sequences, labels {dict(sorted(counts.items()))} -> {d}")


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
    ap.add_argument("--csv", default=os.path.join(ROOT, "datasets", "TaFeng", "ta_feng_all_months_merged.csv"))
    ap.add_argument("--out", default=os.path.join(ROOT, "datasets", "Benchmark"))
    ap.add_argument("--min-visits", type=int, default=3)
    ap.add_argument("--cutoff", default="2001-02-01")
    ap.add_argument("--store", default=os.path.join(ROOT, "datasets", "Benchmark", "tafeng"),
                    help="folder for the full database in SPMF format (all sequences, no task filter)")
    a = ap.parse_args()
    cutoff = datetime.datetime.strptime(a.cutoff, "%Y-%m-%d")

    items = {}
    baskets = collections.defaultdict(dict)        # customer -> {date: {item: utility}}
    age = collections.defaultdict(collections.Counter)
    area = collections.defaultdict(collections.Counter)
    rows = kept = 0
    with open(downloaded(a.csv), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows += 1
            qty, price = float(r["AMOUNT"] or 0), float(r["SALES_PRICE"] or 0)
            if qty <= 0 or price <= 0:
                continue
            kept += 1
            c = r["CUSTOMER_ID"]
            date = datetime.datetime.strptime(r["TRANSACTION_DT"], "%m/%d/%Y")
            it = items.setdefault(r["PRODUCT_ID"], len(items) + 1)
            b = baskets[c].setdefault(date, {})
            b[it] = b.get(it, 0) + max(1, int(round(price)))
            age[c][r["AGE_GROUP"].strip()] += 1
            area[c][r["PIN_CODE"].strip()] += 1
    print(f"{rows} rows read, {kept} kept, {len(baskets)} customers, {len(items)} products")

    full = {c: [baskets[c][d] for d in sorted(baskets[c])] for c in baskets}
    customers = sorted(baskets)
    age_of = {c: age[c].most_common(1)[0][0] for c in customers}
    area_of = {c: area[c].most_common(1)[0][0] for c in customers}
    regular = [c for c in customers if len(full[c]) >= a.min_visits]
    write_db(a.out, "tafeng_age", [c for c in regular if age_of[c]], full, age_of, items)
    write_db(a.out, "tafeng_area", [c for c in regular if area_of[c] and area_of[c] != "Unknown"], full, area_of, items)

    past = {c: [baskets[c][d] for d in sorted(baskets[c]) if d < cutoff] for c in customers}
    later = {c: any(d >= cutoff for d in baskets[c]) for c in customers}
    observed = [c for c in customers if len(past[c]) >= 2]
    write_db(a.out, "tafeng_repeat", observed, past, {c: "repeat" if later[c] else "lapsed" for c in observed}, items)
    write_store(a.store, "tafeng", customers, full, ["customer_id", "age_group", "area", "shopping_days"],
                lambda c: (c, age_of[c], area_of[c], len(full[c])))
    with open(os.path.join(a.store, "tafeng_items.txt"), "w") as f:
        f.writelines(f"{i}\t{code}\n" for code, i in items.items())


if __name__ == "__main__":
    main()
