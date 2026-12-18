"""Print a SHA-256 fingerprint of a test-case directory (names + bytes).

The result is the same on Windows, Linux and macOS: files are ordered by their
relative POSIX path as a plain string (case-sensitive) and CRLF is normalised to LF.
"""

import hashlib
import sys
from pathlib import Path


def fingerprint(directory: Path) -> str:
    digest = hashlib.sha256()
    files = sorted((p for p in directory.rglob("*") if p.is_file()),
                   key=lambda p: p.relative_to(directory).as_posix())
    for path in files:
        digest.update(path.relative_to(directory).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
        digest.update(b"\0")
    return digest.hexdigest()


if __name__ == "__main__":
    print(fingerprint(Path(sys.argv[1])))