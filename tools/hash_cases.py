"""Print a SHA-256 fingerprint of a test-case directory (names + bytes).

Record the evaluation-pack hash BEFORE the experiments and re-check it afterwards
to show the evaluation tests were not changed after seeing the results.
"""

import hashlib
import sys
from pathlib import Path


def fingerprint(directory: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            digest.update(path.relative_to(directory).as_posix().encode())
            digest.update(b"\0")
            digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
            digest.update(b"\0")
    return digest.hexdigest()


if __name__ == "__main__":
    print(fingerprint(Path(sys.argv[1])))
