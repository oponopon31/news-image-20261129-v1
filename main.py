"""news-image-20261129 entry.

Pure Python standard library program: it validates the bundled
``entry.png`` (a 1024x1024 truecolour PNG of the world's news of
Sunday 29 November 2026) and copies it to the make.fun output
directory. No network, no randomness, no clock — the output bytes
are identical to the bundled image on every run.
"""

import hashlib
import os
import sys

# ``python3 -P -s`` drops this script's directory from sys.path, so put
# it back at the front first, before anything else runs.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_SIDE = 1024
MAX_BYTES = 1048576
ZERO_LENGTH = b"\x00\x00\x00\x00"
IEND_TYPE = b"IEND"


def _fail(message):
    raise ValueError(message)


def _validate(data):
    """Check the PNG bytes; return (width, height) or raise ValueError."""
    if len(data) < 33:
        _fail("entry.png is too short to be a valid PNG")
    if data[:8] != PNG_MAGIC:
        _fail("entry.png does not start with the PNG magic bytes")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width == 0 or height == 0:
        _fail("entry.png has a zero width or height")
    if width > MAX_SIDE or height > MAX_SIDE:
        _fail("entry.png is %dx%d, over the %dpx side limit"
              % (width, height, MAX_SIDE))
    if data[24] != 8:
        _fail("entry.png bit depth is %d, expected 8" % data[24])
    if data[25] != 2:
        _fail("entry.png colour type is %d, expected 2 (truecolour)"
              % data[25])
    if data[26] != 0 or data[27] != 0 or data[28] != 0:
        _fail("entry.png compression/filter/interlace bytes must all be 0")
    if len(data) > MAX_BYTES:
        _fail("entry.png is %d bytes, over the %d byte limit"
              % (len(data), MAX_BYTES))
    if data[-12:-8] != ZERO_LENGTH or data[-8:-4] != IEND_TYPE:
        _fail("entry.png does not end with a whole IEND chunk")
    return width, height


def _output_dir():
    """Pick the output directory: $MAKEFUN_OUTPUT_DIR, else /output,
    else this script's own directory."""
    requested = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if requested:
        if os.path.isdir(requested) and os.access(requested, os.W_OK):
            return requested
        print("warning: MAKEFUN_OUTPUT_DIR %r is not a writable "
              "directory, ignoring it" % requested, file=sys.stderr)
    if os.path.isdir("/output"):
        return "/output"
    return os.path.dirname(os.path.abspath(__file__))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as handle:
        data = handle.read()
    width, height = _validate(data)
    digest = hashlib.sha256(data).hexdigest()
    destination = os.path.join(_output_dir(), "entry.png")
    with open(destination, "wb") as handle:
        handle.write(data)
    with open(destination, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).hexdigest() != digest:
        raise ValueError("output entry.png sha256 mismatch after writing")
    print("wrote: %s" % destination)
    print("sha256: %s" % digest)
    print("bytes: %d" % len(data))
    print("size: %dx%d" % (width, height))


if __name__ == "__main__":
    main()
