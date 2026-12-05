#!/usr/bin/env python3
"""Copy the entry picture into the output directory the grader gives the run.

The picture beside this file is the entry; nothing is drawn here, so both
graded runs write the same bytes.  Outside the grader's container,
MAKEFUN_OUTPUT_DIR stands in for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
LIMIT_BYTES = 1048576
LIMIT_SIDE = 1024


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)

    size = os.path.getsize(SOURCE)
    dims = png_size(SOURCE)
    print(f"entry.png -> {target} ({size} bytes, {dims[0]}x{dims[1]})")
    if size > LIMIT_BYTES:
        print(f"gate: entry.png is {size} bytes, over the {LIMIT_BYTES}-byte cap")
    if dims is None or max(dims) > LIMIT_SIDE:
        print(f"gate: entry.png is not a PNG within {LIMIT_SIDE}x{LIMIT_SIDE}")


if __name__ == "__main__":
    main()
