#!/usr/bin/env python3
import argparse
import struct
from pathlib import Path


EXPECTED_URL = b"https://z8d7ntzhfr-dotcom.github.io/OrbisShell/"
EXPECTED_BROWSER_IMPORT = b"sceSystemServiceLaunchWebBrowser"
HOST_FALLBACK = b"HOST_BUILD: target URL is verified"
SELF_MAGIC = b"\x4f\x15\x3d\x1d"


def fail(message):
    raise ValueError(message)


def validate(path):
    data = path.read_bytes()
    if len(data) < 64:
        fail(f"{path}: truncated SELF")

    magic, version, mode, endian, attributes = struct.unpack_from("<4s4B", data)
    if (magic, version, mode, endian, attributes) != (SELF_MAGIC, 0, 1, 1, 0x12):
        fail(f"{path}: invalid OpenOrbis SELF header")

    key_type, header_size, meta_size, file_size, entry_count, _ = struct.unpack_from(
        "<I2HQ2H4x", data, 8
    )
    if key_type != 0x101 or file_size != len(data):
        fail(f"{path}: unsupported SELF key type or file size")
    if entry_count == 0 or entry_count % 2:
        fail(f"{path}: invalid SELF segment entry count")

    entry_table_end = 32 + entry_count * 32
    if entry_table_end + 64 > header_size or header_size + meta_size > file_size:
        fail(f"{path}: SELF header or metadata range is invalid")

    for index in range(entry_count):
        _, offset, file_bytes, memory_bytes = struct.unpack_from(
            "<4Q", data, 32 + index * 32
        )
        if memory_bytes < file_bytes or offset + file_bytes > file_size:
            fail(f"{path}: SELF segment {index} is outside the file")

    elf_offset = entry_table_end
    if data[elf_offset:elf_offset + 4] != b"\x7fELF":
        fail(f"{path}: embedded ELF header is missing")
    ident = data[elf_offset:elf_offset + 16]
    if ident[4:7] != b"\x02\x01\x01":
        fail(f"{path}: embedded ELF is not 64-bit little-endian")

    (
        elf_type,
        machine,
        elf_version,
        _,
        program_offset,
        _,
        _,
        elf_header_size,
        program_entry_size,
        program_count,
        _,
        _,
        _,
    ) = struct.unpack_from("<HHIQQQIHHHHHH", data, elf_offset + 16)
    if elf_type not in (2, 3, 0xFE00, 0xFE10, 0xFE18) or machine != 0x3E:
        fail(f"{path}: embedded ELF type or machine is invalid")
    if elf_version != 1 or elf_header_size != 64 or program_count == 0:
        fail(f"{path}: embedded ELF header is incomplete")
    if program_entry_size != 56 or program_offset + program_entry_size * program_count > header_size - elf_offset:
        fail(f"{path}: embedded ELF program-header table is out of bounds")

    if EXPECTED_URL not in data:
        fail(f"{path}: target URL is not present in the PS4 executable")
    if EXPECTED_BROWSER_IMPORT not in data:
        fail(f"{path}: PS4 browser-launch import is missing")
    if HOST_FALLBACK in data:
        fail(f"{path}: host-only fallback was packaged as eboot.bin")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("eboot", nargs="?", default="eboot.bin")
    args = parser.parse_args()
    validate(Path(args.eboot))
    print(f"Validated OpenOrbis SELF structure and browser URL in {args.eboot}")


if __name__ == "__main__":
    main()
