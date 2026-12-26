#!/usr/bin/env python3
"""CoLES as a baseline: a recurrent encoder of event sequences learned without labels (Babaev et al., SIGMOD 2022).

Our implementation in PyTorch, after the paper and the authors' library (pytorch-lifestream): five random slices of every
sequence; slices of one sequence are pulled together, the nearest slices of other sequences are pushed apart (contrastive
loss on unit vectors, margin 0.5, five hard negatives per slice); a GRU reads the slices, Adam trains it. The vector of a
sequence is the last state of the GRU after the whole sequence.

An event is an item occurrence, in the order of the itemsets. Its fields are the item (an embedding with a little noise),
ln(1 + utility) and whether a new itemset starts (both through batch normalisation). So CoLES sees all that HUS2Vec sees.

What the authors set per dataset follows from the lengths here, never from labels: slices have m to M events with
M = 1.5 times the mean length, at most 200, and m = M / 8, at least 2. Shorter sequences are used whole. Training lasts
--epochs epochs, but at least --min-steps batches of 64 sequences, so that small datasets are not cut short. The learning rate
and this minimum were chosen once, on the development tasks.

usage: hus2vec_coles.py --seq <name>.zip [--dim 128] [--epochs 50] [--min-steps 2000] [--rate 0.004] [--seed 1]
                        [--threads 1] [--device cpu] [--store DIR] [--out FILE]
Needs PyTorch.
"""
import argparse
import hashlib
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hus2vec_files import exists, folder, sequence_file  # noqa: E402

SLICES, MARGIN, HARD, NOISE = 5, 0.5, 5, 0.003  # the authors' settings


class Events:
    """All sequences as flat arrays: item number (1-based), the two numeric fields, first event and length of every sequence."""

    def __init__(self, seqs):
        """seqs: lists of itemsets {item: utility}."""
        index = {i: k + 1 for k, i in enumerate(sorted({i for s in seqs for X in s for i in X}))}
        self.items = len(index)
        self.item = np.array([index[i] for s in seqs for X in s for i in sorted(X)], np.int64)
        self.number = np.array([(np.log1p(X[i]), float(k == 0)) for s in seqs for X in s for k, i in enumerate(sorted(X))], np.float32)
        self.length = np.array([sum(map(len, s)) for s in seqs], np.int64)
        self.first = np.concatenate([[0], np.cumsum(self.length)[:-1]]).astype(np.int64)
        self.long = int(min(200, max(2, round(1.5 * self.length.mean()))))
        self.short = max(2, self.long // 8)

    def slices(self, rows, rng):
        """SLICES random slices of every sequence in rows: (first events, lengths); a sequence of at most `short` events is used whole."""
        T = np.repeat(self.length[rows], SLICES)
        n = np.where(T <= self.short, T, rng.integers(self.short, np.maximum(np.minimum(T, self.long), self.short) + 1))
        return np.repeat(self.first[rows], SLICES) + rng.integers(0, T - n + 1), n


def pairs_loss(z, groups):
    """Contrastive loss of unit vectors z; vectors of one group are positive pairs, and every vector is pushed away
    from the HARD nearest ones of other groups (a sum, as in the authors' library)."""
    import torch
    same = groups[:, None] == groups[None, :]
    d2 = (2 - 2 * z @ z.T).clamp_min(1e-12)
    positive = d2[torch.triu(same, 1)].sum()
    d = d2.sqrt()
    near = d.detach().masked_fill(same, float("inf")).topk(min(HARD, int((~same).sum(1).min())), largest=False).indices
    return positive + torch.relu(MARGIN - d.gather(1, near)).pow(2).sum()


def make_model(items, dim, item_dim):
    import torch
    from torch import nn

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.item = nn.Embedding(items + 1, item_dim, padding_idx=0)
            self.norm = nn.BatchNorm1d(2)
            self.gru = nn.GRU(item_dim + 2, dim, batch_first=True)
            self.start = nn.Parameter(torch.randn(1, 1, dim))

        def forward(self, item, number, length, state=None, packed=True):
            """item (B, T), number (B, T, 2), length (B); returns the state after the last event of every row."""
            x = self.item(item)
            if self.training:
                x = x + NOISE * torch.randn(x.shape[2], device=x.device)
            real = item > 0
            y = torch.zeros_like(number)
            y[real] = self.norm(number[real])  # statistics without the padding
            x = torch.cat([x, y], 2)
            if state is None:
                state = torch.tanh(self.start).expand(1, len(x), -1).contiguous()
            if packed:
                return self.gru(nn.utils.rnn.pack_padded_sequence(x, length.cpu(), batch_first=True, enforce_sorted=False), state)[1][0]
            return self.gru(x, state)[0][torch.arange(len(x), device=x.device), length - 1]
    return Model()


class Coles:
    def __init__(self, dim=128, item_dim=64, epochs=50, min_steps=2000, batch=64, rate=0.004, seed=1, threads=1, device="cpu"):
        self.dim, self.item_dim, self.epochs, self.min_steps = dim, item_dim, epochs, min_steps
        self.batch, self.rate, self.seed, self.threads, self.device = batch, rate, seed, threads, device

    def load(self, ev, first, length, width=None):
        """Padded tensors for events first .. first + length - 1 of every row, `width` events wide or as wide as the longest."""
        import torch
        n = np.arange(width or length.max())[None, :]
        at = n < length[:, None]
        idx = np.where(at, first[:, None] + n, 0)
        return (torch.from_numpy(np.where(at, ev.item[idx], 0)).to(self.device),
                torch.from_numpy(np.where(at[:, :, None], ev.number[idx], 0).astype(np.float32)).to(self.device), torch.from_numpy(length).to(self.device))

    def fit(self, ev, steps=None, log=None):
        import torch
        torch.set_num_threads(self.threads)
        torch.manual_seed(self.seed)
        some = np.where(ev.length > 0)[0]  # an empty sequence has no slices
        rng, n = np.random.default_rng(self.seed), len(some)
        self.model = make_model(ev.items, self.dim, self.item_dim).to(self.device)
        opt = torch.optim.Adam(self.model.parameters(), lr=self.rate)
        per_epoch = max(1, n // self.batch)
        self.steps = steps or max(self.epochs * per_epoch, self.min_steps)
        decay = torch.optim.lr_scheduler.StepLR(opt, max(1, self.steps // 5), 0.9025)
        self.model.train()
        done, self.losses = 0, []
        width = None if self.device == "cpu" else ev.long  # one shape for all batches: the graphics unit prepares every new shape anew
        while done < self.steps:
            order = some[rng.permutation(n)]
            for k in range(per_epoch):
                rows = order[k * self.batch:(k + 1) * self.batch]
                first, length = ev.slices(rows, rng)
                z = self.model(*self.load(ev, first, length, width), packed=self.device == "cpu")
                z = z / (z.norm(dim=1, keepdim=True) + 1e-9)
                loss = pairs_loss(z, torch.arange(len(rows), device=z.device).repeat_interleave(SLICES))
                opt.zero_grad()
                loss.backward()
                opt.step()
                decay.step()
                self.losses.append(float(loss.detach()) / len(z))
                done += 1
                if log and done % log == 0:
                    print(f"  step {done} of {self.steps}: loss {np.mean(self.losses[-log:]):.4f}", flush=True)
                if done == self.steps:
                    break
        return self

    def transform(self, ev, chunk=256):
        """The last state of the GRU for whole sequences (its start for an empty one); long ones are read in pieces of 1,000 events."""
        import torch
        self.model.eval()
        out = np.tile(torch.tanh(self.model.start).detach().cpu().numpy()[0], (len(ev.length), 1))
        order = np.argsort(-ev.length, kind="stable")[:int((ev.length > 0).sum())]
        with torch.no_grad():
            for k in range(0, len(order), chunk):
                rows, state = order[k:k + chunk], None
                first, left = ev.first[rows], ev.length[rows]
                while len(left):  # rows are sorted by length, so the finished ones are the last
                    now = np.minimum(left, 1000)
                    state = self.model(*self.load(ev, first, now), state=state, packed=self.device == "cpu")
                    more = left > 1000
                    out[rows[~more]] = state[torch.from_numpy(~more).to(state.device)].cpu().numpy()
                    keep = torch.from_numpy(np.where(more)[0]).to(state.device)
                    rows, first, left, state = rows[more], first[more] + 1000, left[more] - 1000, state[keep][None]
        return out

    def settings(self):
        return f"CoLES: dim={self.dim} epochs={self.epochs} min_steps={self.min_steps} rate={self.rate} seed={self.seed} device={self.device}"

    def identity(self, ev):
        h = hashlib.sha1(repr((self.dim, self.item_dim, self.epochs, self.min_steps, self.batch, self.rate, self.seed, SLICES, MARGIN, HARD, NOISE,
                               ev.items, ev.short, ev.long) + ((self.device,) if self.device != "cpu" else ())).encode())
        for x in (ev.item, ev.number, ev.length):
            h.update(np.ascontiguousarray(x).tobytes())
        return h.hexdigest()[:16]


def vectors(seq_path, store=None, log=None, **settings):
    """One vector per sequence of a file. store: a folder where they are kept, found again by a hash of all they depend on."""
    from bruteforce_husp import load
    from hus2vec_io import kept, load_packed, save_packed
    ev, c = Events(load(seq_path)), Coles(**settings)
    key = store and "coles_" + c.identity(ev)
    if key and kept(store, key):
        return load_packed(kept(store, key))
    if log:
        print(f"{os.path.basename(seq_path)}: {len(ev.length)} sequences, {ev.items} items, slices of {ev.short} to {ev.long} events", flush=True)
    V = c.fit(ev, log=log).transform(ev)
    if not np.isfinite(V).all():
        raise FloatingPointError("CoLES: vectors are not finite")
    if key:
        save_packed(os.path.join(store, key + ".npz"), V, c.settings(), key)
    return V


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seq", type=sequence_file, required=True)
    ap.add_argument("--classes", help="labels, only copied into the output (default <name>_class.txt)")
    ap.add_argument("--dim", type=int, default=128)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--min-steps", type=int, default=2000)
    ap.add_argument("--rate", type=float, default=0.004, help="learning rate")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--device", default="cpu", help="cpu, or mps for the graphics unit of a Mac")
    ap.add_argument("--threads", type=int, default=1, help="more threads change the last digits")
    ap.add_argument("--store", help="folder that keeps the vectors under a hash of all they depend on; found there, they are not learned again")
    ap.add_argument("--out", help="default <name>_coles.txt; a name that ends with .npy gets the bare matrix")
    a = ap.parse_args()
    from hus2vec_io import load_labels, write_dense
    stem, start = a.seq[:-8] if a.seq.endswith("_seq.txt") else os.path.splitext(a.seq)[0], time.time()
    V = vectors(a.seq, a.store, log=500, dim=a.dim, epochs=a.epochs, min_steps=a.min_steps, rate=a.rate, seed=a.seed,
                threads=a.threads, device=a.device)
    cls, out = a.classes or stem + "_class.txt", a.out or os.path.join(folder(a.seq), os.path.basename(stem) + "_coles.txt")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if out.endswith(".npy"):
        np.save(out, V)
    else:
        write_dense(out, load_labels(cls) if exists(cls) else ["?"] * len(V), V,
                    {"model": "coles", "dim": a.dim, "epochs": a.epochs, "min_steps": a.min_steps, "rate": a.rate, "seed": a.seed})
    print(f"{len(V)} vectors of length {a.dim}, {time.time() - start:.0f} s -> {out}")


if __name__ == "__main__":
    main()
