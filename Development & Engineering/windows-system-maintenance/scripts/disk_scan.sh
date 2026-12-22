#!/bin/bash
# Incremental disk-usage scan for git-bash on Windows.
# Appends one line per subdirectory as it goes, so partial results are
# readable while the scan runs (full-drive scans can take hours on a full disk).
#
# Usage: disk_scan.sh <output-file> <dir> [<dir>...]
#   Writes "<size_GB>\t<path>" lines for each direct child of each dir,
#   a "--- done: <dir>" marker per dir, and DONE at the end.

out="$1"; shift
if [ -z "$out" ] || [ $# -eq 0 ]; then
  echo "usage: disk_scan.sh <output-file> <dir> [<dir>...]" >&2
  exit 1
fi
for d in "$@"; do
  for sub in "$d"/*; do
    [ -e "$sub" ] || continue
    du -s -BG "$sub" 2>/dev/null >> "$out"
  done
  echo "--- done: $d" >> "$out"
done
echo DONE >> "$out"
