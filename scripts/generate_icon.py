#!/usr/bin/env python3
import argparse
import struct
import zlib
from pathlib import Path


def png_chunk(kind, payload):
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload) & 0xffffffff)
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--size", type=int, default=512)
    args = parser.parse_args()

    size = args.size
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            dx = x - size // 2
            dy = y - size // 2
            radius = (dx * dx + dy * dy) ** 0.5
            ring = abs(radius - size * 0.31) < size * 0.035
            if radius < size * 0.39:
                r, g, b = (18, 52, 86)
            else:
                r, g, b = (8, 18, 32)
            if ring:
                r, g, b = (58, 180, 220)
            rows.extend((r, g, b))

    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
    png += png_chunk(b"IDAT", zlib.compress(bytes(rows), 9))
    png += png_chunk(b"IEND", b"")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(png)
    print(f"Wrote {output} ({len(png)} bytes)")


if __name__ == "__main__":
    main()
