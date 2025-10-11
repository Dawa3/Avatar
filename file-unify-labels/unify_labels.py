#!/usr/bin/env python3
import os, re, shutil, argparse, hashlib, sys

CANON = ["backward","forward","left","right","takeoff","landing"]

RX = {
    "backward": re.compile(r"\b(backward|back)\b", re.I),
    "forward":  re.compile(r"\b(forward|fwd)\b", re.I),
    "left":     re.compile(r"\bleft\b", re.I),
    "right":    re.compile(r"\bright\b", re.I),
    "takeoff":  re.compile(r"\b(take[\s_-]?off)\b", re.I),
    "landing":  re.compile(r"\b(landing|land)\b", re.I),
}

def sha256sum(path, chunk=1024*1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""): h.update(b)
    return h.hexdigest()

def infer_label(name):
    for label, rx in RX.items():
        if rx.search(name):
            return label
    return None

def unique_dest(dest_path):
    if not os.path.exists(dest_path):
        return dest_path
    root, ext = os.path.splitext(dest_path)
    i = 2
    while True:
        cand = f"{root}_v{i}{ext}"
        if not os.path.exists(cand):
            return cand
        i += 1

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", default=".", help="folder containing file-unify-labels")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    base = os.path.abspath(args.base)
    data_dir = os.path.join(base, "data")
    if not os.path.isdir(data_dir):
        print(f"ERROR: expected data dir at {data_dir}", file=sys.stderr); sys.exit(2)

    for c in CANON:
        os.makedirs(os.path.join(base, c), exist_ok=True)

    moves, skips, unknown = 0, 0, 0

    for root, _, files in os.walk(data_dir):
        for fn in files:
            if not (fn.lower().endswith(".txt") or fn.lower().endswith(".csv")):
                continue
            src = os.path.join(root, fn)

