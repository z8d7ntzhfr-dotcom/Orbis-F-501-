#!/usr/bin/env python3
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gp4", required=True)
    parser.add_argument("--package-root", required=True)
    parser.add_argument("--content-id", required=True)
    args = parser.parse_args()

    path = Path(args.gp4)
    package_root = Path(args.package_root)
    tree = ET.parse(path)
    root = tree.getroot()
    package = root.find("./volume/package")
    if package is None or package.get("content_id") != args.content_id:
        raise ValueError("GP4 content ID does not match the package metadata")

    files = root.find("files")
    if files is None:
        raise ValueError("GP4 has no files list")
    expected_files = {
        "eboot.bin",
        "sce_sys/param.sfo",
        "sce_sys/icon0.png",
        "app0/index.html",
    }
    mapped_files = {
        (node.get("targ_path"), node.get("orig_path"))
        for node in files.findall("file")
    }
    if mapped_files != {(name, name) for name in expected_files}:
        raise ValueError("GP4 file map does not match the required package layout")
    for name in expected_files:
        if not (package_root / name).is_file():
            raise FileNotFoundError(package_root / name)

    rootdir = root.find("rootdir")
    if rootdir is None:
        rootdir = ET.SubElement(root, "rootdir")

    if not any(node.get("targ_name") == "app0" for node in rootdir.findall("dir")):
        ET.SubElement(rootdir, "dir", targ_name="app0")

    directories = {node.get("targ_name") for node in rootdir.findall("dir")}
    if not {"sce_sys", "app0"}.issubset(directories):
        raise ValueError("GP4 does not declare required sce_sys/app0 directories")

    tree.write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
