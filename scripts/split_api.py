#!/usr/bin/env python3
"""Split the full API corpus into extraction slices.

Usage:
    python3 scripts/split_api.py [slice_size]
    python3 scripts/split_api.py --src data/issues_raw_api_2020.json \
        --outdir data/api_slices_2020 100
Default slice size is 100 issues. Reads the raw API JSON and writes
slice_N.json files (each a JSON array of raw issue objects, in
issue-number order) into the output directory. Re-runnable: overwrites
the output directory.
"""
import argparse
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'issues_raw_api.json')
OUTDIR = os.path.join(ROOT, 'data', 'api_slices')


def main():
    ap = argparse.ArgumentParser(description='Split API corpus into slices.')
    ap.add_argument('size', nargs='?', type=int, default=100)
    ap.add_argument('--src', default=SRC)
    ap.add_argument('--outdir', default=OUTDIR)
    args = ap.parse_args()
    size, src, outdir = args.size, args.src, args.outdir
    raw = json.load(open(src))
    raw.sort(key=lambda x: x['number'])
    if os.path.exists(outdir):
        shutil.rmtree(outdir)
    os.makedirs(outdir)
    for i in range(0, len(raw), size):
        part = raw[i:i + size]
        path = os.path.join(outdir, f'slice_{i // size + 1:02d}.json')
        json.dump(part, open(path, 'w'), ensure_ascii=False)
        print(f'{path}: {len(part)} issues '
              f'#{part[0]["number"]}-#{part[-1]["number"]}')
    print(f'total: {len(raw)} issues in '
          f'{(len(raw) + size - 1) // size} slices')


if __name__ == '__main__':
    main()
