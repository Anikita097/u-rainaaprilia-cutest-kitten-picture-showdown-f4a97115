#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown entry.

Produces one AI-generated picture of a kitten, as endearing as we can
make it, and writes it as a single image to /output/entry.png.

The picture itself (kitten.png, shipped beside this file) is the entry:
a tiny ginger tabby kitten curled in a cream knitted blanket in a wicker
basket, looking straight up at the viewer with huge amber eyes, one little
paw reaching out, warm golden morning light, a few daisies beside the
basket. Charm first, craft second, one clear fresh moment, readable in
the first second, no text in the picture.

This program copies that picture to the output path the bounty requires
and verifies it against the gate before it exits: a whole PNG, at most
1 MiB (1,048,576 bytes) and at most 1024 by 1024 pixels.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kitten.png")
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_png_dimensions(path):
    """Return (width, height) of a PNG by parsing its IHDR chunk."""
    with open(path, "rb") as f:
        header = f.read(33)
    if header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file: bad magic bytes")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def sha256_of(path):
    """SHA-256 of a file, read in chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not os.path.isfile(SOURCE):
        print(f"missing bundled picture: {SOURCE}", file=sys.stderr)
        return 1

    # /output already exists in the grader (a mount point owned by root):
    # never chmod it — that fails EPERM as a non-root user and exits 1.
    # Only files inside it may be created and chmodded.
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    shutil.copyfile(SOURCE, OUTPUT_PATH)

    # The copy must be byte-identical to the bundled picture: the judge
    # sees exactly the image we made, never a truncated or altered copy.
    if sha256_of(SOURCE) != sha256_of(OUTPUT_PATH):
        print("output differs from bundled picture", file=sys.stderr)
        return 1

    size = os.path.getsize(OUTPUT_PATH)
    if size > MAX_BYTES:
        print(f"output too large: {size} bytes > {MAX_BYTES}", file=sys.stderr)
        return 1

    width, height = read_png_dimensions(OUTPUT_PATH)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"output too big: {width}x{height} > {MAX_DIMENSION}x{MAX_DIMENSION}",
              file=sys.stderr)
        return 1

    os.chmod(OUTPUT_PATH, 0o644)
    print(f"wrote {OUTPUT_PATH}: PNG {width}x{height}, {size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
