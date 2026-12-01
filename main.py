"""Cutest Cat Picture Showdown entry.

The entry is one AI-generated picture: a tiny ginger kitten wedged
snugly into a small cardboard box, caught mid-yawn with big soft eyes
looking straight at the camera, in warm golden-hour window light.

Running this program copies the picture to the output directory as
``entry.png``. The grader reads that single file.
"""

import os
import shutil
import struct
import sys
import zlib

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# Gate limits from the competition: a whole PNG or JPEG, at most
# 1 MiB (1,048,576 bytes), at most 1024 by 1024 pixels.
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def read_png_size(path):
    """Return (width, height) of a PNG file, or None if not a PNG."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if header[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def check_png_crc(path):
    """Verify every PNG chunk's CRC; returns False on any corruption."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    pos = 8
    while pos + 12 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        chunk_type = data[pos + 4:pos + 8]
        chunk_data = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        if zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF != stored_crc:
            return False
        pos += 12 + length
        if chunk_type == b"IEND":
            return pos == len(data)
    return False


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isfile(SOURCE):
        print(f"error: entry image not found: {SOURCE}", file=sys.stderr)
        return 1

    size = os.path.getsize(SOURCE)
    dims = read_png_size(SOURCE)
    if dims is None:
        print("error: entry.png is not a valid PNG file", file=sys.stderr)
        return 1
    if not check_png_crc(SOURCE):
        print("error: entry.png failed its CRC integrity check",
              file=sys.stderr)
        return 1
    if size > MAX_BYTES:
        print(f"error: entry.png is {size} bytes, over the 1 MiB limit",
              file=sys.stderr)
        return 1
    if dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        print(f"error: entry.png is {dims[0]}x{dims[1]}, over 1024x1024",
              file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    print(f"wrote {dest} ({dims[0]}x{dims[1]}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
