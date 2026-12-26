#!/usr/bin/env python3
"""Convert UCI Online Retail II into labeled high-utility sequence databases.

Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii (online_retail_II.xlsx,
two sheets, 2009-12-01 to 2011-12-09, columns Invoice, StockCode, Description,
Quantity, InvoiceDate, Price, Customer ID, Country).

Sequence = one customer; itemset = one invoice, in time order; item = StockCode;
utility = quantity x unit price in pence. Rows are dropped when they have no customer
id, are cancellations (invoice starts with C), have quantity or price <= 0, or carry a
non-product code (postage, manual, bank charges, ...: codes not starting with a digit).
Invoices of 1 to 9 December 2010 are in both sheets and are taken once.

Purchases that were cancelled later are kept, on purpose. Matching every cancellation line to
an earlier purchase of the same customer, item, quantity and price finds 6,051 lines worth
549,435 GBP (3.2% of the utility). Removing them changes 26 of 4,908 labels of retail2_value
and 3 of retail2_repeat, and no accuracy, precision or recall significantly.

Three labeled databases are written to <out>/<task>/<task>_{seq,class,items}.txt:

  retail2_country  all invoices; label = "UK" or "other" (customer's country)
  retail2_repeat   invoices before --cutoff; label = "repeat" if the customer buys again
                   on or after the cutoff, else "lapsed"
  retail2_value    same sequences; label = "none" (no later purchase), "low" or "high"
                   (later spend below / at or above the median of the later buyers)

The last two predict the future from the past: nothing on or after the cutoff is in
the sequences.

usage: online_retail2_to_hus2vec.py [--xlsx datasets/OnlineRetailII/online_retail_II.xlsx]
                                    [--out datasets/Benchmark] [--cutoff 2011-06-01]
The other scripts find the files there; they come before datasets/<name>.zip.
"""
import argparse
import csv
import datetime
import os
import statistics
import sys

from hus2vec_io import downloaded

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_rows(xlsx, cache):
    """Rows of both sheets as (invoice, code, description, qty, date, price, customer, country, sheet).
    The workbook is slow to read, so it is converted once to a CSV next to it."""
    if not os.path.isfile(cache):
        import openpyxl
        wb = openpyxl.load_workbook(downloaded(xlsx), read_only=True)
        with open(cache + ".tmp", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["invoice", "code", "description", "quantity", "date", "price", "customer", "country", "sheet"])
            for si, ws in enumerate(wb.worksheets):
                rows = ws.iter_rows(values_only=True)
                next(rows)
                for inv, code, desc, qty, date, price, cust, country in rows:
                    if inv is None or qty is None or price is None or date is None:
                        continue
                    w.writerow([str(inv).strip(), str(code).strip().upper(), "" if desc is None else str(desc).strip(),
                                float(qty), date.isoformat(), float(price), "" if cust is None else str(int(cust)),
                                "" if country is None else str(country).strip(), si])
        os.replace(cache + ".tmp", cache)
    with open(cache, newline="") as f:
        r = csv.reader(f)
        next(r)
        for inv, code, desc, qty, date, price, cust, country, sheet in r:
            yield inv, code, desc, float(qty), datetime.datetime.fromisoformat(date), float(price), cust, country, int(sheet)


def write_db(out, task, customers, sequences, labels, items):
    d = os.path.join(out, task)
    os.makedirs(d, exist_ok=True)
    n = 0
    with open(os.path.join(d, task + "_seq.txt"), "w") as seq_w, open(os.path.join(d, task + "_class.txt"), "w") as cls_w:
        for c in customers:
            invoices = sequences.get(c)
            if not invoices:
                continue
            parts, su = [], 0
            for basket in invoices:
                for it in sorted(basket):
                    parts.append(f"{it}[{basket[it]}]")
                    su += basket[it]
                parts.append("-1")
            seq_w.write(" ".join(parts) + f" -2 SUtility:{su}\n")
            cls_w.write(labels[c] + "\n")
            n += 1
    with open(os.path.join(d, task + "_items.txt"), "w") as f:
        f.writelines(f"{i}\t{code}\t{desc}\n" for code, (i, desc) in items.items())
    counts = {}
    for c in customers:
        if sequences.get(c):
            counts[labels[c]] = counts.get(labels[c], 0) + 1
    print(f"{task}: {n} sequences, labels {dict(sorted(counts.items()))} -> {d}")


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
    ap.add_argument("--xlsx", default=os.path.join(ROOT, "datasets", "OnlineRetailII", "online_retail_II.xlsx"))
    ap.add_argument("--out", default=os.path.join(ROOT, "datasets", "Benchmark"))
    ap.add_argument("--cutoff", default="2011-06-01")
    ap.add_argument("--store", default=os.path.join(ROOT, "datasets", "Benchmark", "online_retail2"),
                    help="folder for the full database in SPMF format (all sequences, no task filter)")
    a = ap.parse_args()
    cutoff = datetime.datetime.fromisoformat(a.cutoff)
    cache = os.path.splitext(a.xlsx)[0] + ".csv"

    items = {}                      # code -> (id, description)
    baskets = {}                    # (customer, invoice) -> [date, {item: utility}]
    country = {}
    first_sheet = {}                # invoice -> sheet it was first seen in
    total = kept = 0
    for inv, code, desc, qty, date, price, cust, ctry, sheet in read_rows(a.xlsx, cache):
        total += 1
        if first_sheet.setdefault(inv, sheet) != sheet:
            continue                # the December 2010 overlap between the two sheets
        if not cust or inv.startswith("C") or qty <= 0 or price <= 0 or not code[:1].isdigit():
            continue
        kept += 1
        it = items.setdefault(code, (len(items) + 1, desc))[0]
        b = baskets.setdefault((cust, inv), [date, {}])
        b[0] = min(b[0], date)
        b[1][it] = b[1].get(it, 0) + max(1, int(round(qty * price * 100)))
        country[cust] = ctry
    print(f"{total} rows read, {kept} kept, {len(baskets)} invoices, {len(country)} customers, {len(items)} items")

    by_customer = {}
    for (cust, inv), (date, basket) in baskets.items():
        by_customer.setdefault(cust, []).append((date, inv, basket))
    for cust in by_customer:
        by_customer[cust].sort(key=lambda t: (t[0], t[1]))
    customers = sorted(by_customer, key=int)

    # task 1: country, all invoices
    full = {c: [b for _, _, b in by_customer[c]] for c in customers}
    write_db(a.out, "retail2_country", customers, full,
             {c: "UK" if country[c] == "United Kingdom" else "other" for c in customers}, items)

    # tasks 2 and 3: the past predicts the future
    past = {c: [b for d, _, b in by_customer[c] if d < cutoff] for c in customers}
    later = {c: sum(sum(b.values()) for d, _, b in by_customer[c] if d >= cutoff) for c in customers}
    observed = [c for c in customers if past[c]]
    write_db(a.out, "retail2_repeat", observed, past,
             {c: "repeat" if later[c] > 0 else "lapsed" for c in observed}, items)
    median = statistics.median(later[c] for c in observed if later[c] > 0)
    write_db(a.out, "retail2_value", observed, past,
             {c: "none" if later[c] == 0 else ("high" if later[c] >= median else "low") for c in observed}, items)
    write_store(a.store, "online_retail2", customers, full, ["customer_id", "country", "invoices", "first_invoice", "last_invoice"],
                lambda c: (c, country[c], len(by_customer[c]), by_customer[c][0][0].date(), by_customer[c][-1][0].date()))
    with open(os.path.join(a.store, "online_retail2_items.txt"), "w") as f:
        f.writelines(f"{i}\t{code}\t{desc}\n" for code, (i, desc) in items.items())
    print(f"cutoff {a.cutoff}; median later spend of the later buyers: {median / 100:.2f} GBP")


if __name__ == "__main__":
    sys.exit(main())
