#!/usr/bin/env python3
"""Extract a file (default icon.png) from an Electron app.asar archive.

Usage:
    python3 asar_icon_extract.py <app.asar> [inner-path] [out-path]

Example:
    python3 asar_icon_extract.py resources/app.asar icon.png ~/.local/share/icons/app.png

asar layout: u32@0=4, u32@4=header pickle size, u32@8=pickle payload size,
u32@12=json length, json starts @16; file data offsets are relative to
base = 8 + header-size (the u32@4 value).
"""
import json
import struct
import sys


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    asar = sys.argv[1]
    inner = sys.argv[2] if len(sys.argv) > 2 else "icon.png"
    out = sys.argv[3]

    with open(asar, "rb") as f:
        struct.unpack("<I", f.read(4))          # 4 (constant)
        hsize = struct.unpack("<I", f.read(4))[0]  # header pickle size
        f.seek(12)
        jlen = struct.unpack("<I", f.read(4))[0]
        f.seek(16)
        header = json.loads(f.read(jlen))
    base = 8 + hsize

    matches = []

    def walk(node, path=""):
        for name, child in node.get("files", {}).items():
            cp = path + "/" + name
            if "files" in child:
                walk(child, cp)
            elif cp.lstrip("/") == inner.lstrip("/"):
                matches.append(child)

    walk(header)
    if not matches:
        sys.exit(f"{inner!r} not found in {asar}")
    info = matches[0]
    with open(asar, "rb") as f:
        f.seek(base + int(info["offset"]))
        data = f.read(info["size"])
    with open(out, "wb") as f:
        f.write(data)
    print(f"extracted {inner} ({len(data)} bytes) -> {out}")


if __name__ == "__main__":
    main()
