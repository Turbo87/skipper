"""Build the Telegram stickers from the Python animation sources in source/."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "source"))

from moods import V as STICKERS
from rig import doc


def build(index):
    slug, title, draw = STICKERS[index]
    animation = doc("Skipper " + title, draw())
    payload = json.dumps(animation, allow_nan=False, separators=(",", ":"))
    compressed = gzip.compress(payload.encode("utf-8"), compresslevel=9, mtime=0)
    if len(compressed) > 65536:
        raise ValueError(f"{slug} exceeds Telegram's 64 KB limit")
    return f"{index + 1:02}-{slug}", compressed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "tgs", help="output directory (default: dist/tgs/ next to this script)")
    args = parser.parse_args()
    try:
        with ProcessPoolExecutor() as executor:
            stickers = dict(executor.map(build, range(len(STICKERS))))
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    args.output.mkdir(parents=True, exist_ok=True)
    for stem, data in stickers.items():
        (args.output / (stem + ".tgs")).write_bytes(data)
    print(f"Wrote {len(stickers)} stickers to {args.output}")


if __name__ == "__main__":
    main()
