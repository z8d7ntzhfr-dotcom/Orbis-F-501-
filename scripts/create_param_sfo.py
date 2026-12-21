#!/usr/bin/env python3
import argparse
import struct
from pathlib import Path


def align(value, boundary=4):
    return (value + boundary - 1) // boundary * boundary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    entries = [
        ("APP_TYPE", 0x0404, 4, b"\x01\0\0\0"),
        ("APP_VER", 0x0204, 8, b"01.00\0"),
        ("ATTRIBUTE", 0x0404, 4, b"\0\0\0\0"),
        ("CATEGORY", 0x0204, 4, b"gd\0"),
        ("CONTENT_ID", 0x0204, 48, b"EP9000-ORBF00501_00-ORBISF5010000000\0"),
        ("DOWNLOAD_DATA_SIZE", 0x0404, 4, b"\0\0\0\0"),
        ("SYSTEM_VER", 0x0404, 4, b"\0\0\0\0"),
        ("TITLE", 0x0204, 128, b"Orbis F-501\0"),
        ("TITLE_ID", 0x0204, 16, b"ORBF00501\0"),
        ("VERSION", 0x0204, 8, b"01.00\0"),
    ]

    key_table = bytearray()
    key_offsets = {}
    for name, _, _, _ in entries:
        key_offsets[name] = len(key_table)
        key_table.extend(name.encode("ascii") + b"\0")

    data_table_offset = align(20 + 16 * len(entries) + len(key_table), 8)
    data_table = bytearray()
    data_table_offsets = {}

    for name, _, max_size, raw in entries:
        data_table_offsets[name] = len(data_table)
        if len(raw) > max_size:
            raise ValueError(f"{name} exceeds maximum size")
        data_table.extend(raw)
        data_table.extend(b"\0" * (max_size - len(raw)))

    header = struct.pack(
        "<IIIII",
        0x46535000,
        0x00000101,
        20 + 16 * len(entries),
        data_table_offset,
        len(entries),
    )
    index = bytearray()
    for name, fmt, max_size, raw in entries:
        index.extend(
            struct.pack(
                "<HHIII",
                key_offsets[name],
                fmt,
                len(raw),
                max_size,
                data_table_offsets[name],
            )
        )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    blob = header + index + key_table
    blob += b"\0" * (data_table_offset - len(blob))
    blob += data_table
    output.write_bytes(blob)
    print(f"Wrote {output} ({len(blob)} bytes)")


if __name__ == "__main__":
    main()
