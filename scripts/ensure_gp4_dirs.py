#!/usr/bin/env python3
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gp4", required=True)
    args = parser.parse_args()

    path = Path(args.gp4)
    tree = ET.parse(path)
    root = tree.getroot()
    rootdir = root.find("rootdir")
    if rootdir is None:
        rootdir = ET.SubElement(root, "rootdir")

    if not any(node.get("targ_name") == "app0" for node in rootdir.findall("dir")):
        ET.SubElement(rootdir, "dir", targ_name="app0")

    tree.write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
