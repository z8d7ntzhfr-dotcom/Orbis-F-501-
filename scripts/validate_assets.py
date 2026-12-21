#!/usr/bin/env python3
import struct
from pathlib import Path


def main():
    sfo = Path("sce_sys/param.sfo")
    icon = Path("sce_sys/icon0.png")
    assert sfo.is_file(), "sce_sys/param.sfo is missing"
    assert icon.is_file(), "sce_sys/icon0.png is missing"

    data = sfo.read_bytes()
    magic, version, key_offset, data_offset, entries = struct.unpack("<IIIII", data[:20])
    assert magic == 0x46535000
    assert version == 0x00000101
    assert key_offset == 20 + entries * 16
    assert data_offset <= len(data)

    fields = {}
    for index in range(entries):
        offset = 20 + index * 16
        key, _, size, _, value_offset = struct.unpack("<HHIII", data[offset:offset + 16])
        key_start = key_offset + key
        key_end = data.index(b"\0", key_start)
        name = data[key_start:key_end].decode("ascii")
        value_start = data_offset + value_offset
        raw = data[value_start:value_start + size]
        fields[name] = raw.split(b"\0", 1)[0].decode("utf-8")
    assert fields.get("TITLE") == "Orbis F-501"
    assert fields.get("TITLE_ID") == "ORBF00501"

    icon_data = icon.read_bytes()
    assert icon_data.startswith(b"\x89PNG\r\n\x1a\n")
    assert struct.unpack(">II", icon_data[16:24]) == (512, 512)
    assert icon_data[25] == 2

    print("Validated Orbis F-501 SFO identity and 512x512 icon")


if __name__ == "__main__":
    main()
