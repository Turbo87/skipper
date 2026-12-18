"""Render sample frames of each sticker side by side to check poses and canvas bounds."""

import argparse
import gzip
from pathlib import Path

from PIL import Image
from rlottie_python import LottieAnimation

from export import sticker_sources

FRAMES = [0, 20, 45, 60, 75, 100, 125, 155]
SIZE = 240
BACKGROUND = "#8fb3a0"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory of .tgs files")
    parser.add_argument("output", type=Path, help="path of the PNG to write")
    parser.add_argument("--only", metavar="SLUG", action="append", help="show a named sticker, e.g. waving")
    args = parser.parse_args()
    sources = {stem.partition("-")[2]: raw for stem, raw in sticker_sources(args.source)}
    if not sources:
        parser.error("No .tgs files found in the input")
    selected = args.only or list(sources)
    if unknown := set(selected) - sources.keys():
        parser.error("Unknown sticker: " + ", ".join(sorted(unknown)))
    sheet = Image.new("RGBA", (SIZE * len(FRAMES), SIZE * len(selected)), BACKGROUND)
    for row, slug in enumerate(selected):
        data = gzip.decompress(sources[slug]).decode("utf-8")
        with LottieAnimation.from_data(data=data) as animation:
            for column, frame in enumerate(FRAMES):
                pose = animation.render_pillow_frame(frame).convert("RGBA").resize((SIZE, SIZE))
                sheet.alpha_composite(pose, (column * SIZE, row * SIZE))
            boxes = [animation.render_pillow_frame(frame).getchannel("A").getbbox() for frame in range(0, 180, 3)]
        left, top, right, bottom = zip(*boxes)
        print(f"{slug}: {len(sources[slug]) / 1024:.1f} KB, extent {min(left)} {min(top)} {max(right)} {max(bottom)}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(args.output)


if __name__ == "__main__":
    main()
