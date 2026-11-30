#!/usr/bin/env python3

import argparse
import glob
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image
from pypdf import PdfReader, PdfWriter


def colour_pages_from(
    target_pdf: str, dpi: int, threshold: int, debug_mode_enabled: bool
) -> list:
    """Return the 1-based page numbers that contain colour."""

    colour_pages = []
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["pdftoppm", "-r", str(dpi), "-png", target_pdf, os.path.join(tmp, "p")],
            check=True,
        )
        files = sorted(
            glob.glob(os.path.join(tmp, "p-*.png")),
            key=lambda f: int(f.rsplit("-", 1)[1][:-4]),
        )
        # For each pixel, check how grey it is
        for n, f in enumerate(files, start=1):
            a = np.asarray(Image.open(f).convert("RGB")).astype(int)
            # spread is how far the pixel is from grey
            spread = a.max(axis=2) - a.min(axis=2)
            is_colour = (spread > threshold).any()
            if is_colour:
                colour_pages.append(n)
            if debug_mode_enabled:
                print(
                    f"page {n}: max channel spread {int(spread.max())} (is colour: {is_colour})"
                )
            else:
                result_str = "COLR" if is_colour else "GREY"
                print(f"{result_str}: p{n}")
    return colour_pages


def write_pages(src: str, pages: list, out: str) -> None:
    """Copy the given 1-based pages of src, unmodified and in order, to out."""

    w = PdfWriter(clone_from=src)
    keep = {p - 1 for p in pages}
    for i in reversed(range(len(w.pages))):
        if i not in keep:
            w.remove_page(i)
    w.write(out)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("target_pdf")
    ap.add_argument("--dpi", type=int, default=100)
    ap.add_argument(
        "--threshold",
        type=int,
        default=30,
        help="channel spread above which a pixel counts as colour",
    )
    ap.add_argument(
        "--debug",
        action="store_true",
        default=False,
        help="print debug output instead of normal output",
    )

    print("* processing...")
    args = ap.parse_args()
    col = colour_pages_from(args.target_pdf, args.dpi, args.threshold, args.debug)

    total = len(PdfReader(args.target_pdf).pages)
    grey = [p for p in range(1, total + 1) if p not in col]

    outdir = os.path.dirname(os.path.abspath(args.target_pdf))
    write_pages(args.target_pdf, grey, os.path.join(outdir, "grey_pages.pdf"))
    write_pages(args.target_pdf, col, os.path.join(outdir, "colour_pages.pdf"))

    print("* finished.")
    if args.debug:
        print(f"grey: {grey}")
        print(f"colour: {col}")


if __name__ == "__main__":
    main()
