#!/usr/bin/env python3
"""Prepare one picture for the BLOOMIN8 frame.

Crops and resizes the picture to fill the frame, optionally adjusts its color
for the e-ink panel, and saves a baseline JPEG. The frame cannot decode
progressive JPEGs.

    python3 prepare_frame_picture.py IN OUT [--saturation 1.15] [--contrast 1.1] [--gamma 0.9]
    python3 prepare_frame_picture.py --self-test
"""
import argparse
import os
import tempfile

from PIL import Image, ImageEnhance, ImageOps


def prepare(src, dst, size=(1200, 1600), saturation=1.0, contrast=1.0, gamma=1.0):
    with Image.open(src) as picture:
        picture = ImageOps.exif_transpose(picture).convert("RGB")
    picture = ImageOps.fit(picture, size, Image.Resampling.LANCZOS)
    if gamma != 1.0:
        # Below 1 brightens the midtones, above 1 darkens them.
        picture = picture.point([round(255 * (i / 255) ** gamma) for i in range(256)] * 3)
    if saturation != 1.0:
        picture = ImageEnhance.Color(picture).enhance(saturation)
    if contrast != 1.0:
        picture = ImageEnhance.Contrast(picture).enhance(contrast)
    # BLOOMIN8 Pull serves any .jpg in the folder, so write under another name
    # and rename: the frame never gets a half-written file.
    part = dst + ".part"
    picture.save(part, "JPEG", quality=90, progressive=False)
    os.replace(part, dst)


def self_test():
    with tempfile.TemporaryDirectory() as folder:
        src, dst = os.path.join(folder, "in.png"), os.path.join(folder, "out.jpg")
        Image.new("RGB", (3000, 2000), "teal").save(src)
        prepare(src, dst, saturation=1.2, contrast=1.1, gamma=0.9)
        with Image.open(dst) as out:
            assert out.size == (1200, 1600), out.size
            assert out.format == "JPEG" and not out.info.get("progressive"), out.info
        assert sorted(os.listdir(folder)) == ["in.png", "out.jpg"], "the .part file was left behind"
    print("ok")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("src", nargs="?")
    parser.add_argument("dst", nargs="?")
    # The frame's picture size is still to be confirmed on the hardware.
    parser.add_argument("--width", type=int, default=1200)
    parser.add_argument("--height", type=int, default=1600)
    parser.add_argument("--saturation", type=float, default=1.0)
    parser.add_argument("--contrast", type=float, default=1.0)
    parser.add_argument("--gamma", type=float, default=1.0)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.src and args.dst:
        prepare(args.src, args.dst, (args.width, args.height), args.saturation, args.contrast, args.gamma)
    else:
        parser.error("give IN and OUT, or --self-test")
