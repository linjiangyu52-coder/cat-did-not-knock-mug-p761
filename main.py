#!/usr/bin/env python3
"""Write the entry picture to /output/entry.png.

The picture: a chubby cream-and-ginger cat sitting bolt upright beside a
freshly tipped red coffee mug, chin lifted and eyes pointedly averted,
while a trail of coffee paw prints leads straight to its stained paw.
The gag is meant to land at a glance: calm cat, tipped mug, spilled
coffee, and a face that insists the cat was never anywhere near it.

The source ships beside this file as cat.jpg (1024x1024 JPEG). The
competition gate accepts a whole PNG or JPEG of at most 1 MiB at
/output/entry.png, so the program validates the source bytes and then
copies them there unchanged -- no re-encoding, no quality loss, and no
third-party imaging library needed in the sandbox.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.jpg")
DESTINATION = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
JPEG_MAGIC = b"\xff\xd8\xff"
JPEG_END = b"\xff\xd9"


def load_source(path: str) -> bytes:
    """Read the source image and check it is a complete, in-cap JPEG."""
    with open(path, "rb") as handle:
        data = handle.read()
    if not data.startswith(JPEG_MAGIC):
        raise ValueError("source image is not a JPEG")
    if not data.rstrip().endswith(JPEG_END):
        raise ValueError("source image looks truncated (no JPEG end marker)")
    if len(data) > MAX_BYTES:
        raise ValueError(f"source image is {len(data)} bytes, over the 1 MiB cap")
    return data


def write_atomically(destination: str, data: bytes) -> None:
    """Write via a temp file in the same directory, then rename into place."""
    directory = os.path.dirname(destination) or "."
    os.makedirs(directory, exist_ok=True)
    tmp_path = destination + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, destination)


def main() -> int:
    try:
        data = load_source(SOURCE)
    except (OSError, ValueError) as error:
        print(f"cannot use source image: {error}", file=sys.stderr)
        return 1
    write_atomically(DESTINATION, data)
    print(f"wrote {DESTINATION} ({len(data)} bytes, 1024x1024 JPEG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
