#!/usr/bin/env python3
import argparse
import struct
import zlib
from pathlib import Path


EXPECTED_TITLE = "Orbis F-501"
EXPECTED_TITLE_ID = "ORBF00501"
EXPECTED_CONTENT_ID = "EP9000-ORBF00501_00-ORBISF5010000000"


def parse_sfo(path):
    data = path.read_bytes()
    if len(data) < 20:
        raise ValueError(f"{path}: truncated SFO header")

    magic, version, key_offset, data_offset, entries = struct.unpack("<IIIII", data[:20])
    if magic != 0x46535000 or version != 0x00000101:
        raise ValueError(f"{path}: unsupported SFO magic/version")
    if key_offset != 20 + entries * 16 or not key_offset <= data_offset <= len(data):
        raise ValueError(f"{path}: invalid SFO table offsets")

    values = {}
    formats = {}
    for index in range(entries):
        entry_offset = 20 + index * 16
        key, fmt, size, max_size, value_offset = struct.unpack(
            "<HHIII", data[entry_offset:entry_offset + 16]
        )
        key_start = key_offset + key
        if key_start >= data_offset:
            raise ValueError(f"{path}: SFO key offset is outside the key table")
        try:
            key_end = data.index(b"\0", key_start, data_offset)
        except ValueError as exc:
            raise ValueError(f"{path}: unterminated SFO key") from exc

        value_start = data_offset + value_offset
        if size > max_size or value_start + size > len(data):
            raise ValueError(f"{path}: invalid SFO value bounds")
        name = data[key_start:key_end].decode("ascii")
        if name in values:
            raise ValueError(f"{path}: duplicate SFO key {name}")
        values[name] = data[value_start:value_start + size]
        formats[name] = fmt
    return values, formats


def text_value(values, key):
    try:
        return values[key].split(b"\0", 1)[0].decode("utf-8")
    except KeyError as exc:
        raise ValueError(f"param.sfo is missing {key}") from exc


def integer_value(values, formats, key):
    raw = values.get(key)
    if formats.get(key) != 0x0404 or raw is None or len(raw) != 4:
        raise ValueError(f"param.sfo has an invalid integer field {key}")
    return struct.unpack("<I", raw)[0]


def validate_sfo(path):
    values, formats = parse_sfo(path)
    for key in ("TITLE", "TITLE_ID", "CONTENT_ID", "CATEGORY", "APP_VER", "VERSION"):
        if formats.get(key) != 0x0204:
            raise ValueError(f"param.sfo has an invalid string field {key}")
    if text_value(values, "TITLE") != EXPECTED_TITLE:
        raise ValueError("param.sfo TITLE must be Orbis F-501")
    if text_value(values, "TITLE_ID") != EXPECTED_TITLE_ID:
        raise ValueError("param.sfo TITLE_ID must be ORBF00501")
    if text_value(values, "CONTENT_ID") != EXPECTED_CONTENT_ID:
        raise ValueError("param.sfo CONTENT_ID does not match the GP4")
    if text_value(values, "CATEGORY") != "gd":
        raise ValueError("param.sfo CATEGORY must be gd")
    if integer_value(values, formats, "APP_TYPE") != 1:
        raise ValueError("param.sfo APP_TYPE must be 1")
    integer_value(values, formats, "DOWNLOAD_DATA_SIZE")
    integer_value(values, formats, "SYSTEM_VER")


def validate_icon(path):
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"{path}: invalid PNG signature")

    cursor = 8
    image_data = bytearray()
    saw_header = False
    saw_end = False
    while cursor < len(data):
        if cursor + 12 > len(data):
            raise ValueError(f"{path}: truncated PNG chunk")
        length = struct.unpack_from(">I", data, cursor)[0]
        chunk_type = data[cursor + 4:cursor + 8]
        chunk_end = cursor + 12 + length
        if chunk_end > len(data):
            raise ValueError(f"{path}: PNG chunk extends past end of file")
        payload = data[cursor + 8:cursor + 8 + length]
        stored_crc = struct.unpack_from(">I", data, cursor + 8 + length)[0]
        if zlib.crc32(chunk_type + payload) & 0xFFFFFFFF != stored_crc:
            raise ValueError(f"{path}: invalid PNG chunk checksum")

        if chunk_type == b"IHDR":
            if saw_header or length != 13:
                raise ValueError(f"{path}: invalid PNG IHDR")
            width, height, depth, color_type, compression, filtering, interlace = (
                struct.unpack(">IIBBBBB", payload)
            )
            if (width, height, depth, color_type) != (512, 512, 8, 2):
                raise ValueError(f"{path}: expected a 512x512 24-bit RGB icon0.png")
            if (compression, filtering, interlace) != (0, 0, 0):
                raise ValueError(f"{path}: unsupported PNG encoding")
            saw_header = True
        elif chunk_type == b"IDAT":
            if not saw_header:
                raise ValueError(f"{path}: IDAT precedes IHDR")
            image_data.extend(payload)
        elif chunk_type == b"IEND":
            if length != 0 or chunk_end != len(data):
                raise ValueError(f"{path}: malformed PNG IEND")
            saw_end = True
            break
        cursor = chunk_end

    if not saw_header or not image_data or not saw_end:
        raise ValueError(f"{path}: incomplete PNG")
    decoded = zlib.decompress(image_data)
    if len(decoded) != 512 * (1 + 512 * 3):
        raise ValueError(f"{path}: invalid PNG image data length")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sfo", default="sce_sys/param.sfo")
    parser.add_argument("--icon", default="sce_sys/icon0.png")
    args = parser.parse_args()

    validate_sfo(Path(args.sfo))
    validate_icon(Path(args.icon))
    print(f"Validated {args.sfo} identity and {args.icon} structure")


if __name__ == "__main__":
    main()
