"""Compare two complete KS Board probe captures without dumping private data."""
import argparse
from pathlib import Path


def compare(left, right):
    matched = True
    for suffix in (".pcm", ".state", ".flash", ".midi"):
        a, b = (Path(str(prefix) + suffix) for prefix in (left, right))
        if not a.is_file() or not b.is_file():
            raise ValueError(f"{suffix}: missing capture")
        if a.samefile(b):
            raise ValueError(f"{suffix}: identical input file")
        size = a.stat().st_size
        if suffix != ".midi" and (not size or not b.stat().st_size):
            raise ValueError(f"{suffix}: empty capture")
        with a.open("rb") as first, b.open("rb") as second:
            while True:
                block = first.read(65536)
                if block != second.read(65536):
                    print(f"{suffix}: different")
                    matched = False
                    break
                if not block:
                    print(f"{suffix}: match ({size} bytes)" if size else
                          ".midi: both empty, MIDI output untested")
                    break
    return matched


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        raise SystemExit(0 if compare(args.reference, args.candidate) else 1)
    except (OSError, ValueError) as error:
        parser.error(str(error))
