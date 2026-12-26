"""Where the files of a dataset are.

datasets/<name>.zip holds the sequences and classes of a dataset. Runs write plain files to datasets/Benchmark/<name>/, and a
plain file comes first. Trained vectors may also be in vectors/<name>/, a folder that is not part of the repository.
A path may lead into a zip file, datasets/tiny.zip/tiny_seq.txt; the Java program reads such paths as well.
"""
import io
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASETS, VECTORS = os.path.join(ROOT, "datasets"), os.path.join(ROOT, "vectors")
BENCH = os.path.join(DATASETS, "Benchmark")
VECTOR_FILES = {  # emb_<key>.txt of a new run -> its name in vectors/<dataset>/
    "items": "Doc2Vec", "sqn_sep": "Sqn2Vec-SEP", "sqn_sim": "Sqn2Vec-SIM", "coles": "CoLES-128", "hus_sep": "HUS2Vec-SEP",
    "hus_sim": "HUS2Vec-SIM", "hus_sep_u": "variants/HUS2Vec-SEP-U", "hus_sim_u": "variants/HUS2Vec-SIM-U",
    "hus_patterns": "variants/HUS2Vec-HUSPs", "opt_sim_filter": "variants/HUS2Vec-SIM_filter",
    "opt_sim_u_filter": "variants/HUS2Vec-SIM-U_filter", "opt_sim_u_gtfidf": "variants/HUS2Vec-SIM-U_gtfidf"}


def inside(path):
    """(zip file, name in it) of a path that leads into a zip file, None for any other."""
    head, found, tail = path.partition(".zip" + os.sep)
    return (head + ".zip", tail.replace(os.sep, "/")) if found else None


def exists(path):
    at = inside(path)
    if not at:
        return os.path.isfile(path)
    if not os.path.isfile(at[0]):
        return False
    with zipfile.ZipFile(at[0]) as z:
        return at[1] in z.namelist()


def read(path, mode="r"):
    """Opens a file for reading, as text or with mode "rb"."""
    at = inside(path)
    if not at:
        return open(path, mode)
    with zipfile.ZipFile(at[0]) as z:
        try:
            f = z.open(at[1])  # stays open when z is closed
        except KeyError:
            raise FileNotFoundError(f"{at[1]} is not in {at[0]}") from None
    return f if mode == "rb" else io.TextIOWrapper(f, "utf-8")


def sequence_file(path):
    """A zip file of a dataset stands for the sequences in it: datasets/tiny.zip -> datasets/tiny.zip/tiny_seq.txt."""
    return os.path.join(path, os.path.basename(path)[:-4] + "_seq.txt") if path.endswith(".zip") else path


def folder(path):
    """Default folder for results: the one of the file, for datasets/tiny.zip the folder datasets/tiny."""
    at = inside(path)
    return at[0][:-4] if at else os.path.dirname(os.path.abspath(path))


def dataset_file(name, *parts, work=None):
    """A file of a benchmark dataset: the plain one of a new run, else the one in datasets/<name>.zip.

    work: the folder of the run if it is another one than datasets/Benchmark/<name>; its patterns are never taken from the zip file."""
    home = os.path.join(BENCH, name)
    plain = os.path.join(work or home, *parts)
    if os.path.isfile(plain) or len(parts) > 1 and os.path.abspath(work or home) != home:
        return plain
    return os.path.join(DATASETS, name + ".zip", *parts)


def stored_vectors(path):
    """Where the vectors of datasets/Benchmark/<name>/emb_<key>.txt are: in this file of a new run or packed in vectors/<name>/."""
    work, file = os.path.split(os.path.abspath(path))
    name = VECTOR_FILES.get(file[4:-4])
    if name and not os.path.isfile(path) and os.path.dirname(work) == BENCH:
        packed = os.path.join(VECTORS, os.path.basename(work), name + ".npz")
        return packed if os.path.isfile(packed) else path
    return path
