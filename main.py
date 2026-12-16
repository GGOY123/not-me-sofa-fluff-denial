#!/usr/bin/env python3
"""Write the Sofa Fluff Denial entry image to the grader output.

The repository ships the finished picture as entry.png (JPEG bytes,
1024x1024). This program validates it against the competition gate
(whole PNG or JPEG, at most 1 MiB, exactly 1024 by 1024), then copies
it byte for byte to the output path so repeated runs are identical.
"""

import os
import struct
import sys
from pathlib import Path

SIZE_LIMIT = 1_048_576
EXPECTED = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SIGNATURE = b"\xff\xd8\xff"


def resolve_output_directory() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path("/output")


def png_dimensions(data: bytes) -> tuple[int, int]:
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    if not data.startswith(JPEG_SIGNATURE):
        raise ValueError("not a JPEG")
    index = 2
    while index + 9 < len(data):
        if data[index] != 0xFF:
            index += 1
            continue
        marker = data[index + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[index + 5 : index + 9])
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            index += 2
            continue
        length = struct.unpack(">H", data[index + 2 : index + 4])[0]
        index += 2 + length
    raise ValueError("no JPEG frame header found")


def load_entry(repo_root: Path) -> bytes:
    data = (repo_root / "entry.png").read_bytes()
    if len(data) > SIZE_LIMIT:
        raise ValueError(f"entry is {len(data)} bytes, over the 1 MiB gate")
    if data.startswith(PNG_SIGNATURE):
        dimensions = png_dimensions(data)
    elif data.startswith(JPEG_SIGNATURE):
        dimensions = jpeg_dimensions(data)
    else:
        raise ValueError("entry is neither PNG nor JPEG")
    if dimensions != EXPECTED:
        raise ValueError(f"entry is {dimensions}, gate wants {EXPECTED}")
    return data


def main() -> int:
    repo_root = Path(__file__).resolve().parent
    data = load_entry(repo_root)
    output_dir = resolve_output_directory()
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.png").write_bytes(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
