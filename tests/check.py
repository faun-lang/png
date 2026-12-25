"""Checks the examples, built, against pypng and PngSuite.

    tests/check.py FOLDER

FOLDER holds `topam`, `topng` and `text`. Every PngSuite image must decode to
the pixels that pypng gives, and be read back by both after it is encoded. The
images PngSuite marks corrupt, and any that is cut short or damaged, must be
rejected.
"""

import io
import pathlib
import random
import subprocess
import sys

import png

BUILD = pathlib.Path(sys.argv[1]).resolve()
SUITE = pathlib.Path(__file__).parent / "pngsuite"
LEVELS = ["stored", "fastest", "default", "smallest"]


def run(name, *args, data):
    """What the example prints, or None if it rejects the input."""
    done = subprocess.run([BUILD / name, *args], input=data, capture_output=True)
    if done.returncode not in (0, 1):
        sys.exit(f"{name} {args} crashed: {done.returncode} {done.stderr}")
    return None if done.returncode else done.stdout


def pam(width, height, largest, samples):
    size = 1 if largest == 255 else 2
    header = f"P7\nWIDTH {width}\nHEIGHT {height}\nDEPTH 4\nMAXVAL {largest}\n"
    header += "TUPLTYPE RGB_ALPHA\nENDHDR\n"
    return header.encode() + b"".join(s.to_bytes(size, "big") for s in samples)


def reference(data):
    """The PAM files of 8 and 16 bits that the image should become."""
    reader = png.Reader(bytes=data)
    width, height, rows, info = reader.read()
    depth, planes = info["bitdepth"], info["planes"]
    key = info.get("transparent")
    palette = reader.palette(alpha="force") if reader.color_type == 3 else None
    wide = []
    for row in rows:
        row = list(row)
        for at in range(0, len(row), planes):
            stored = tuple(row[at : at + planes])
            if palette:
                # Programs agree that a position past the end is black.
                past = stored[0] >= len(palette)
                color = (0, 0, 0, 255) if past else palette[stored[0]]
                wide += [sample * 257 for sample in color]
                continue
            scaled = [sample * 65535 // (2**depth - 1) for sample in stored]
            alpha = scaled.pop() if planes in (2, 4) else 65535
            wide += scaled if len(scaled) == 3 else scaled * 3
            wide.append(0 if key is not None and stored == tuple(key) else alpha)
    return (
        pam(width, height, 255, [sample >> 8 for sample in wide]),
        pam(width, height, 65535, wide),
    )


def check_image(name, data):
    narrow, wide = reference(data)
    if run("topam", data=data) != narrow:
        sys.exit(f"{name} decodes to other pixels")
    if run("topam", "--16-bit", data=data) != wide:
        sys.exit(f"{name} decodes to other 16-bit pixels")
    for level in LEVELS:
        for expected in (narrow, wide):
            written = run("topng", level, data=expected)
            index = 0 if expected is narrow else 1
            if reference(written)[index] != expected:
                sys.exit(f"{name} is encoded as other pixels at {level}")
            flags = ["--16-bit"] * index
            if run("topam", *flags, data=written) != expected:
                sys.exit(f"{name} does not decode again at {level}")


def check_damage(name, data, chance):
    size = len(data)
    cuts = {0, 7, 8, 20, size - 1, size - 12, chance.randrange(size)}
    for cut in cuts:
        if run("topam", data=data[:cut]) is not None:
            sys.exit(f"{name} is accepted when cut to {cut} bytes")
    for _ in range(4):
        damaged = bytearray(data)
        at = chance.randrange(size)
        damaged[at] ^= 1 << chance.randrange(8)
        if run("topam", data=bytes(damaged)) is not None:
            sys.exit(f"{name} is accepted with byte {at} damaged")


def generated(chance):
    """Images of every storage, at sizes that end within a byte."""
    for greyscale, alpha, depths in [
        (True, False, [1, 2, 4, 8, 16]),
        (True, True, [8, 16]),
        (False, False, [8, 16]),
        (False, True, [8, 16]),
    ]:
        for depth in depths:
            for interlace in (False, True):
                width, height = chance.randrange(1, 20), chance.randrange(1, 20)
                planes = (1 if greyscale else 3) + alpha
                rows = [
                    [chance.randrange(2**depth) for _ in range(width * planes)]
                    for _ in range(height)
                ]
                output = io.BytesIO()
                png.Writer(
                    width,
                    height,
                    greyscale=greyscale,
                    alpha=alpha,
                    bitdepth=depth,
                    interlace=interlace,
                ).write(output, rows)
                yield f"{planes} samples of {depth} bits", output.getvalue()


chance = random.Random(1)
images = {path.name: path.read_bytes() for path in sorted(SUITE.glob("*.png"))}
corrupt = {name: data for name, data in images.items() if name.startswith("x")}
valid = [item for item in images.items() if item[0] not in corrupt]
for _ in range(5):
    valid += generated(chance)
for name, data in valid:
    check_image(name, data)
    check_damage(name, data, chance)
for name, data in corrupt.items():
    if run("topam", data=data) is not None:
        sys.exit(f"{name} is accepted")

titled = run("text", "Title", "Sunset", data=valid[0][1])
if b"Title: Sunset\n" not in run("text", data=titled):
    sys.exit("text does not find what it added")
if run("topam", data=titled) != run("topam", data=valid[0][1]):
    sys.exit("text changes the pixels")
print(f"{len(valid)} images agree, and {len(corrupt)} corrupt ones are rejected")
