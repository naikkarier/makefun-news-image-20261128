"""Ship the 28 November 2026 world-news front page to the output dir.

The front page is drawn by render.py and kept beside this file as
entry.png. This program only checks it (a PNG of at most 1 MiB and
exactly 1024 by 1024 pixels, with a complete chunk stream) and copies
it to /output/entry.png, so two runs write the same bytes. It makes no
network request and reads no clock.
"""
import hashlib
import os
import shutil
import struct

BYTE_LIMIT = 1048576
WANTED = (1024, 1024)


def read_png_size(path):
    with open(path, "rb") as stream:
        head = stream.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def check_png_finished(path):
    """Step through the PNG chunks and confirm IEND is the last one."""
    with open(path, "rb") as stream:
        blob = stream.read()
    if blob[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    offset = 8
    while offset + 12 <= len(blob):
        size = struct.unpack(">I", blob[offset:offset + 4])[0]
        kind = blob[offset + 4:offset + 8]
        offset += 12 + size
        if kind == b"IEND":
            if offset != len(blob):
                raise ValueError("entry.png has bytes after IEND")
            return
    raise ValueError("entry.png has no IEND chunk")


def file_digest(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if os.path.getsize(source) > BYTE_LIMIT:
        raise ValueError("entry.png is over the 1 MiB cap: %d bytes"
                         % os.path.getsize(source))
    got = read_png_size(source)
    if got != WANTED:
        raise ValueError("entry.png is %dx%d, not 1024x1024" % got)
    check_png_finished(source)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, dest)
    if file_digest(source) != file_digest(dest):
        raise ValueError("copied entry.png differs from the source")
    print("copied", source, "->", dest, os.path.getsize(dest), "bytes",
          "sha256", file_digest(dest))


if __name__ == "__main__":
    main()
