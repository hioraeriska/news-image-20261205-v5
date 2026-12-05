#!/usr/bin/env python3
"""Entrypoint: place the rendered front page in the output directory.

Stdlib only. No network, no dynamic code, no shell. The image is rendered
at build time by draw.py (Pillow) and shipped in assets/entry.png.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "assets", "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(SRC, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
