"""Cutest Dog Picture Showdown — make.fun one-image entry.

Judge brief (from the bounty rules, in priority order):

1. A genuinely cute dog at the centre of the picture.
2. The dog's own charm — an expression, pose, or eyes that make
   people smile.
3. Composition — one clear subject, deliberate framing, no
   distractions.
4. Image craft — light, colour, texture, and finish.
5. Originality — a fresh idea or setting, not a stock cute-dog photo.

The picture itself is an original AI-generated image: a tiny fluffy
golden retriever puppy with huge dark eyes and a slight head tilt,
wrapped in a chunky knitted mustard-yellow scarf far too big for it,
sitting in golden autumn leaves in warm golden-hour light. The scarf's
oversized loops echo the fallen leaves around it, which is the fresh
idea: the scarf is the joke, the leaves are the setting, and the puppy
is the only subject.

This program does not edit the picture in any way. It copies
``dog.jpg`` byte-for-byte to ``/output/entry.png`` so the judge sees
exactly the file that was made — no resize, no re-encode, no pixel
touched. The gate accepts a whole PNG or JPEG at that path, and the
source here is a JPEG, so the copy keeps the ``.png`` destination name
with JPEG bytes inside, exactly as the bounty expects.

Gate (bounty rules): the entry must be a whole PNG or JPEG file, at
most 1 MiB (1,048,576 bytes), and at most 1024 x 1024 pixels. After
copying, the entry is validated: JPEG signature, file size, and
dimensions read from the JPEG start-of-frame segment. Any gate failure
aborts with a clear error instead of printing a success summary.
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "dog.jpg")
DESTINATION = "/output/entry.png"

# Bounty gate limits.
MAX_BYTES = 1_048_576  # 1 MiB.
MAX_SIDE = 1024  # Longest allowed side, in pixels.

# JPEG markers used while scanning for the start-of-frame segment.
JPEG_SOI = b"\xff\xd8\xff"
SOF_MARKERS = (0xC0, 0xC1, 0xC2)  # Baseline, extended, progressive.
STANDALONE_MARKERS = (0xD8, 0x01)  # SOI and TEM: no length field.
RST_MARKERS = range(0xD0, 0xD8)  # Restart markers: no length field.


def read_jpeg_dimensions(path):
    """Return ``(width, height)`` from the JPEG start-of-frame segment.

    Raises ``ValueError`` with a plain message when the file is not a
    JPEG or carries no start-of-frame segment at all.
    """
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:3] != JPEG_SOI:
        raise ValueError(f"{path} is not a JPEG file (bad SOI marker)")
    pos = 2
    while pos < len(data) - 1:
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker in STANDALONE_MARKERS or marker in RST_MARKERS:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError(f"{path} has no JPEG start-of-frame segment")


def validate_entry(path):
    """Check the copied entry against the bounty gate.

    Returns ``(size_in_bytes, width, height)`` for the validated file.
    Raises ``ValueError`` naming the failed limit otherwise.
    """
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(
            f"{path} is {size} bytes, but the gate allows at most "
            f"{MAX_BYTES} bytes (1 MiB)"
        )
    width, height = read_jpeg_dimensions(path)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(
            f"entry is {width}x{height}, but the gate allows at most "
            f"{MAX_SIDE}x{MAX_SIDE}"
        )
    return size, width, height


def main():
    """Copy dog.jpg byte-for-byte to /output/entry.png and validate it."""
    if not os.path.isfile(SOURCE):
        raise FileNotFoundError(f"source picture missing: {SOURCE}")
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    # Byte-for-byte copy: no resize, no re-encode, no pixel touched.
    shutil.copyfile(SOURCE, DESTINATION)
    size, width, height = validate_entry(DESTINATION)
    print(f"entry.png: {width}x{height} JPEG, {size} bytes — within gate")


if __name__ == "__main__":
    main()
