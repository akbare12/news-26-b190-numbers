#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261126 submission (b190, numbers).

This script is deliberately stdlib-only: the grader runs it in a
standard-library-only environment, so it must not import Pillow, numpy or
any other third-party package.  Its only job is to copy the pre-rendered
``entry.png`` (produced at build time by ``gen.py``) into the output
directory the grader provides through ``MAKEFUN_OUTPUT_DIR``.

The copy is a plain ``shutil.copyfile`` straight to the final destination
followed by an explicit ``os.chmod`` to mode 0644, so the file is readable
by every user (including the scorer running as a different user).  No
temporary file and no atomic rename are used here on purpose: a temporary
file created with ``mkstemp`` would carry mode 0600 and the scorer would
not be able to read the output at all.  The source tree may be mounted
read-only by the grader, so this script never writes next to itself.
"""

import os
import shutil
import sys


def _repo_dir():
    """Directory that holds this script and the pre-rendered entry.png."""
    return os.path.dirname(os.path.abspath(__file__))


def _output_path():
    """Final destination: ``$MAKEFUN_OUTPUT_DIR/entry.png`` (or ``out/``)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, "entry.png")


def main(argv=None):
    """Copy entry.png to the grader output directory and verify the copy."""
    src = os.path.join(_repo_dir(), "entry.png")
    dst = _output_path()
    if not os.path.isfile(src):
        print("main.py: entry.png missing next to main.py: %s" % src, file=sys.stderr)
        return 1
    parent = os.path.dirname(dst)
    if parent:
        os.makedirs(parent, exist_ok=True)
    # Direct copy, then an explicit readable mode.  Never mkstemp/replace:
    # a mkstemp file is mode 0600 and the scorer (another user) could not
    # read the entry at all.
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    if not os.path.isfile(dst):
        print("main.py: copy failed, no output at %s" % dst, file=sys.stderr)
        return 1
    if os.path.getsize(dst) != os.path.getsize(src):
        print("main.py: size mismatch after copy: %s vs %s" % (dst, src), file=sys.stderr)
        return 1
    mode = os.stat(dst).st_mode & 0o777
    if mode != 0o644:
        print("main.py: unexpected output mode %o (want 0644)" % mode, file=sys.stderr)
        return 1
    print("main.py: wrote %s (%d bytes, mode 0644)" % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
