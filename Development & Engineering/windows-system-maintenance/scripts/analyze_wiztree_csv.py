#!/usr/bin/env python3
"""Analyze a WizTree folder-export CSV (ranked sizes + per-prefix children).

Usage:
    python analyze_wiztree_csv.py <wiztree_folders.csv> [prefix ...]

With no prefix: prints every folder >= 1 GB up to depth 4, ranked.
With prefixes: for each, prints its direct children >= 0.3 GB, ranked.
Prefix matching is case-insensitive; trailing backslash optional.
"""
import csv
import sys

DEFAULT_CSV = r'C:\Users\callz\AppData\Local\Temp\wiztree_folders.csv'


def load(path):
    rows = []
    with open(path, encoding='utf-8', errors='replace') as f:
        f.readline()  # single preamble line; DictReader consumes the header itself
        for row in csv.DictReader(f):
            name = (row.get('File Name') or '').rstrip('\\')
            try:
                size = int(row.get('Size') or 0)
            except ValueError:
                continue
            if not name.lower().startswith('c:'):
                continue
            rows.append((size, name))
    return rows


def children(rows, prefix, min_gb=0.3, limit=25):
    pre = prefix.lower().rstrip('\\')
    n = len(pre) + 1
    out = []
    for size, name in rows:
        if not name.lower().startswith(pre + '\\'):
            continue
        rest = name[n:]
        if '\\' in rest or rest == '':
            continue
        if size >= min_gb * 1024**3:
            out.append((size, rest))
    out.sort(reverse=True)
    print(f'=== {prefix} ===')
    for size, rest in out[:limit]:
        print(f'{size / 1024**3:8.1f}  {rest}')
    print()


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CSV
    rows = load(csv_path)
    if len(sys.argv) > 2:
        for prefix in sys.argv[2:]:
            children(rows, prefix)
        return
    ranked = sorted(rows, reverse=True)
    print(f"{'GB':>8}  PATH")
    shown = 0
    for size, name in ranked:
        gb = size / 1024**3
        if gb < 1 or name.count('\\') > 4:
            continue
        print(f'{gb:8.1f}  {name}')
        shown += 1
        if shown > 60:
            break


if __name__ == '__main__':
    main()
