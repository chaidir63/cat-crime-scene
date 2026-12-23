#!/usr/bin/env python3
"""Validate bundled entry.png and copy it to the output directory."""

import hashlib
import os
import shutil
import struct
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(SCRIPT_DIR, "entry.png")

# Expected values (computed at build time)
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_SIZE = 379601
EXPECTED_SHA256 = "1d69a2ec1073dc52216860586e2386b46f45dd23654c06a6ec5c325da13228a1"

# Output preference: /output/ first, then ./output/
OUTPUT_PATHS = ["/output/entry.png", os.path.join(SCRIPT_DIR, "output", "entry.png")]


def validate_png(path: str) -> None:
    """Run all validation checks on the PNG file. Exit 1 on failure."""
    if not os.path.isfile(path):
        sys.exit(f"ERROR: {path} not found")

    with open(path, "rb") as f:
        data = f.read()

    # 1. PNG magic signature (8 bytes)
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit("ERROR: invalid PNG signature")

    # 2. IHDR: width x height
    width = struct.unpack(">I", data[16:20])[0]
    height = struct.unpack(">I", data[20:24])[0]
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        sys.exit(f"ERROR: IHDR {width}x{height} != {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")

    # 3. Size <= 1 MiB
    size = len(data)
    if size > 1048576:
        sys.exit(f"ERROR: PNG too large ({size} bytes > 1048576)")

    # 4. SHA-256 pinned hash
    actual_hash = hashlib.sha256(data).hexdigest()
    if actual_hash != EXPECTED_SHA256:
        sys.exit(f"ERROR: SHA-256 mismatch {actual_hash}")

    print(f"entry.png OK: {width}x{height}, {size} bytes, sha256={actual_hash}")


def main() -> None:
    validate_png(SOURCE)

    for output_path in OUTPUT_PATHS:
        out_dir = os.path.dirname(output_path)
        os.makedirs(out_dir, exist_ok=True)  # never remove the dir
        shutil.copy2(SOURCE, output_path)
        print(f"Copied entry.png -> {output_path}")
        return  # success after first writable target

    sys.exit("ERROR: no writable output path found")


if __name__ == "__main__":
    main()
