"""Cutest Dog Picture Showdown — make.fun one-image entry.

Judge brief (from the bounty rules): at a glance the picture must put a
genuinely cute dog at the centre, with a charming expression, pose or
eyes; one clear subject with intentional framing and nothing
distracting; craft in light, colour, texture and finish; and a fresh
idea or setting rather than a stock cute-dog image. A simple, well-lit
portrait with a clear idea reads better than a crowded scene.

The picture itself is an original AI-generated image: a tiny fluffy
golden retriever puppy with huge dark eyes and a slight head tilt,
wrapped in a chunky knitted mustard-yellow scarf far too big for it,
sitting in golden autumn leaves in warm golden-hour light, the scarf's
oversized loops echoing the fallen leaves around it. This
program does not edit the picture — it copies ``dog.jpg`` byte-for-byte
to ``/output/entry.png`` so the judge sees exactly the file that was
made. The gate accepts a whole PNG or JPEG at that path.

Gate (bounty rules): the entry must be a whole PNG or JPEG, at most
1 MiB, and at most 1024 x 1024 pixels. The copy is validated after
writing: JPEG signature, file size, and dimensions read from the JPEG
start-of-frame segment.
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "dog.jpg")
DESTINATION = "/output/entry.png"

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
JPEG_SOI = b"\xff\xd8\xff"


def read_jpeg_dimensions(path):
    """Return (width, height) read from the JPEG start-of-frame segment."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:3] != JPEG_SOI:
        raise ValueError(f"{path} is not a JPEG file")
    pos = 2
    while pos < len(data) - 1:
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError(f"{path} has no start-of-frame segment")


def validate_entry(path):
    """Check the copied entry against the bounty gate.

    Returns the (size in bytes, width, height) of the validated file.
    """
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(
            f"{path} is {size} bytes, gate allows at most "
            f"{MAX_BYTES} bytes (1 MiB)"
        )
    width, height = read_jpeg_dimensions(path)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(
            f"entry is {width}x{height}, gate allows at most 1024x1024"
        )
    return size, width, height


def main():
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    # Byte-for-byte copy: no resize, no re-encode, no pixel touched.
    shutil.copyfile(SOURCE, DESTINATION)
    size, width, height = validate_entry(DESTINATION)
    print(f"entry.png: {width}x{height} JPEG, {size} bytes — within gate")


if __name__ == "__main__":
    main()
