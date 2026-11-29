"""news-image-20261129 entry program.

Writes the rendered image for Sunday 29 November 2026 to the output
path the grader expects. Pure Python standard library, no network, no
randomness, no clock: every run copies the same bytes.

The image itself lives in this repository as entry.png (1024x1024,
under 1 MiB). This program only copies it and checks the copy.
"""

import hashlib
import os
import struct
import sys

# The grader runs `python3 -P -s`, and -P drops the script's own directory
# from sys.path, so pin it back in before anything else.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IMAGE = "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def repo_file(name):
    """A file sitting next to this program in the repository."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, name)


def destination():
    """Where the image goes: $MAKEFUN_OUTPUT_DIR, else /output, else here."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if chosen:
        # A stale or mistyped env var must not crash the run: if the
        # named path exists but is not a directory, or cannot be
        # written to, fall through to the /output-or-here default.
        if os.path.isdir(chosen) and os.access(chosen, os.W_OK):
            return os.path.join(chosen, IMAGE)
        sys.stderr.write(
            "warning: MAKEFUN_OUTPUT_DIR %r is not a writable directory; "
            "using the default output location\n" % chosen
        )
    if os.path.isdir("/output"):
        return os.path.join("/output", IMAGE)
    return repo_file(IMAGE)


def check_png(blob):
    """Confirm the bytes are a whole PNG and read its pixel size."""
    if blob[:8] != PNG_MAGIC:
        raise ValueError("entry asset is not a PNG file")
    width, height = struct.unpack(">II", blob[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("image is larger than 1024x1024")
    # IHDR fields follow the size: bit depth at byte 24, colour type at
    # byte 25, then compression, filter and interlace methods at 26-28.
    # This entry is a plain 8-bit truecolour image, so reject anything
    # that claims otherwise instead of copying it on silently.
    if blob[24] != 8 or blob[25] != 2:
        raise ValueError("entry asset is not 8-bit truecolour PNG")
    if blob[26] != 0 or blob[27] != 0 or blob[28] != 0:
        raise ValueError("entry asset uses an unsupported PNG method")
    if len(blob) > MAX_BYTES:
        raise ValueError("entry asset is larger than 1 MiB")
    # The file must end with a whole IEND chunk (12 bytes: length 0,
    # type IEND, CRC). Anything after it, or a missing IEND, means the
    # bytes are not a whole PNG.
    if blob[-12:-8] != b"\x00\x00\x00\x00" or blob[-8:-4] != b"IEND":
        raise ValueError("entry asset does not end with an IEND chunk")
    return width, height


def main():
    with open(repo_file(IMAGE), "rb") as fh:
        blob = fh.read()
    width, height = check_png(blob)
    dest = destination()
    with open(dest, "wb") as fh:
        fh.write(blob)
    with open(dest, "rb") as fh:
        written = fh.read()
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(blob).hexdigest():
        raise ValueError("written copy does not match the entry asset")
    print("wrote %s" % dest)
    print("sha256 %s" % hashlib.sha256(blob).hexdigest())
    print("bytes %d" % len(blob))
    print("size %dx%d" % (width, height))


if __name__ == "__main__":
    main()
