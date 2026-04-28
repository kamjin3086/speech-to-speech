#!/usr/bin/env python3
"""Download required NLTK tokenizer assets deterministically.

Usage:
  python scripts/ensure_nltk_data.py --dest /usr/local/share/nltk_data
"""
from __future__ import annotations

import argparse
import os
import sys

import nltk

REQUIRED_PACKAGES = ("punkt", "punkt_tab", "averaged_perceptron_tagger_eng")


def ensure(dest: str) -> None:
    os.makedirs(dest, exist_ok=True)
    for pkg in REQUIRED_PACKAGES:
        ok = nltk.download(pkg, download_dir=dest, quiet=False)
        if not ok:
            raise RuntimeError(f"Failed to download NLTK package: {pkg}")
    print(f"[ensure_nltk_data] ready at {dest}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", default=os.environ.get("NLTK_DATA", "/usr/local/share/nltk_data"))
    args = parser.parse_args()

    try:
        ensure(args.dest)
        return 0
    except Exception as exc:
        print(f"[ensure_nltk_data] ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
