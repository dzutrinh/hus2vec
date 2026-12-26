#!/usr/bin/env python3
"""Convert the Instacart 2017 dataset into labeled sequence databases.

Source files: orders.csv, order_products__prior.csv (the Kaggle "Instacart Market Basket
Analysis" release). Sequence = one user; itemset = one prior order, in order_number
order; item = product_id. The terms of the dataset do not allow passing it on, so datasets/
has no Instacart files: download the data and run this script.

Instacart publishes NO prices and NO quantities, so there is no real utility. As for the
other utility-free datasets, each product gets a fixed random unit profit in 1..10 and
each occurrence a random quantity in 1..5 (seeded). Results on this data say nothing
about the value of utility; they test HUS2Vec on large real purchase sequences.

A random sample of --users users whose last order is in the "train" set is taken. The
labels describe that last order, which is not part of the sequence:

  instacart_return  "week" if the last order came within 7 days of the one before it,
                    else "later"
  instacart_basket  "large" if the last order has at least the median number of products
                    (median over the sampled users), else "small"

The full database (every user's prior orders, 206,209 users) is also written in SPMF
format to --store as instacart_seq.txt with a row-aligned instacart_info.tsv, using its
own seeded utilities; pass --store "" to skip it.

usage: instacart_to_hus2vec.py [--dir datasets/Instacart] [--out datasets/Benchmark]
                               [--users 10000] [--seed 1] [--store datasets/Benchmark/instacart]
The other scripts find the files there; they come before datasets/<name>.zip.
"""
import argparse
import array
import collections
import csv
import os
import random
import statistics

from hus2vec_io import downloaded

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=os.path.join(ROOT, "datasets", "Instacart"))
    ap.add_argument("--out", default=os.path.join(ROOT, "datasets", "Benchmark"))
    ap.add_argument("--users", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--store", default=os.path.join(ROOT, "datasets", "Benchmark", "instacart"))
    a = ap.parse_args()

    prior = collections.defaultdict(list)   # user -> [(order_number, order_id)]
    last = {}                                # user -> (order_id, days_since_prior_order)
    final = {}                               # every user -> (eval_set, order_id, days_since_prior_order)
    with open(downloaded(os.path.join(a.dir, "orders.csv"))) as f:
        for r in csv.DictReader(f):
            if r["eval_set"] == "prior":
                prior[r["user_id"]].append((int(r["order_number"]), r["order_id"]))
            else:
                final[r["user_id"]] = (r["eval_set"], r["order_id"], r["days_since_prior_order"])
                if r["eval_set"] == "train":
                    last[r["user_id"]] = (r["order_id"], float(r["days_since_prior_order"]))
    rnd = random.Random(a.seed)
    users = sorted(rnd.sample(sorted(last, key=int), a.users), key=int)
    order_user = {oid: u for u in users for _, oid in prior[u]}
    last_order = {last[u][0]: u for u in users}

    basket = {}                              # order_id -> array of product ids
    with open(os.path.join(a.dir, "order_products__prior.csv")) as f:
        r = csv.reader(f)
        next(r)
        for oid, pid, _, _ in r:
            if a.store or oid in order_user:
                b = basket.get(oid)
                if b is None:
                    b = basket[oid] = array.array("i")
                b.append(int(pid))
    last_size = collections.Counter()
    all_last_size = collections.Counter()   # train order_id -> size, for the full store
    with open(os.path.join(a.dir, "order_products__train.csv")) as f:
        r = csv.reader(f)
        next(r)
        for oid, _, _, _ in r:
            all_last_size[oid] += 1
            if oid in last_order:
                last_size[last_order[oid]] += 1
    median = statistics.median(last_size[u] for u in users)

    profit = {}
    lines = []
    for u in users:
        parts, su = [], 0
        for _, oid in sorted(prior[u]):
            for pid in sorted(set(basket.get(oid, ()))):
                if pid not in profit:
                    profit[pid] = rnd.randint(1, 10)
                util = profit[pid] * rnd.randint(1, 5)
                su += util
                parts.append(f"{pid}[{util}]")
            parts.append("-1")
        lines.append(" ".join(parts) + f" -2 SUtility:{su}\n")
    tasks = {
        "instacart_return": {u: "week" if last[u][1] <= 7 else "later" for u in users},
        "instacart_basket": {u: "large" if last_size[u] >= median else "small" for u in users},
    }
    for task, labels in tasks.items():
        d = os.path.join(a.out, task)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, task + "_seq.txt"), "w") as f:
            f.writelines(lines)
        with open(os.path.join(d, task + "_class.txt"), "w") as f:
            f.writelines(labels[u] + "\n" for u in users)
        print(f"{task}: {len(users)} sequences, labels {dict(sorted(collections.Counter(labels.values()).items()))} -> {d}")
    print(f"{len(profit)} products, {sum(len(prior[u]) for u in users)} orders; median size of the last order: {median}")

    if a.store:
        # full database: every user, own seeded utilities (independent of the sample above)
        os.makedirs(a.store, exist_ok=True)
        rnd2 = random.Random(a.seed + 1000)
        profit2 = {}
        everyone = sorted(prior, key=int)
        with open(os.path.join(a.store, "instacart_seq.txt"), "w") as seq_w, \
                open(os.path.join(a.store, "instacart_info.tsv"), "w") as inf_w:
            inf_w.write("user_id\tprior_orders\tlast_order_set\tlast_order_days_since_prior\tlast_order_size\n")
            for u in everyone:
                parts, su = [], 0
                for _, oid in sorted(prior[u]):
                    for pid in sorted(set(basket.get(oid, ()))):
                        if pid not in profit2:
                            profit2[pid] = rnd2.randint(1, 10)
                        util = profit2[pid] * rnd2.randint(1, 5)
                        su += util
                        parts.append(f"{pid}[{util}]")
                    parts.append("-1")
                seq_w.write(" ".join(parts) + f" -2 SUtility:{su}\n")
                ev, oid, days = final.get(u, ("", "", ""))
                inf_w.write(f"{u}\t{len(prior[u])}\t{ev}\t{days}\t{all_last_size.get(oid, '') if ev == 'train' else ''}\n")
        print(f"store: {len(everyone)} sequences -> {os.path.join(a.store, 'instacart_seq.txt')}")


if __name__ == "__main__":
    main()
