"""Shrink the bouquet previews for the web gallery.

For every ``bouquet_*.gif`` in the previews folder this script

1. writes a ``.webm`` and an ``.mp4`` loop next to it (about 85-90% smaller
   than the GIF, used by index.html), and
2. re-encodes the GIF itself to a 64-color palette (about 35% smaller, kept as
   the downloadable version).

Requires ffmpeg on your PATH. Run it after generating previews:

    python3 bouquet3d.py --all-previews --preview-dir some_previews
    python3 optimize_previews.py
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

GIF_COLORS = 64
WEBM_CRF = 34
MP4_CRF = 26


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def make_videos(gif, webm, mp4):
    run([
        "ffmpeg", "-v", "error", "-y", "-i", str(gif),
        "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", str(WEBM_CRF),
        "-pix_fmt", "yuv420p", "-an", str(webm),
    ])
    run([
        "ffmpeg", "-v", "error", "-y", "-i", str(gif),
        "-c:v", "libx264", "-crf", str(MP4_CRF), "-pix_fmt", "yuv420p",
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        "-movflags", "+faststart", "-an", str(mp4),
    ])


def recolor_gif(gif, colors):
    tmp = gif.with_suffix(".tmp.gif")
    run([
        "ffmpeg", "-v", "error", "-y", "-i", str(gif),
        "-vf",
        f"split[a][b];[a]palettegen=max_colors={colors}:stats_mode=diff[p];"
        "[b][p]paletteuse=dither=none:diff_mode=rectangle",
        "-loop", "0", str(tmp),
    ])
    tmp.replace(gif)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dir", type=Path, default=Path("some_previews"))
    parser.add_argument("--colors", type=int, default=GIF_COLORS)
    parser.add_argument("--videos-only", action="store_true",
                        help="Write .webm/.mp4 but leave the GIFs untouched.")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg was not found on your PATH; install it and try again.")

    gifs = sorted(args.dir.glob("bouquet_*.gif"))
    if not gifs:
        sys.exit(f"No bouquet_*.gif files found in {args.dir}/")

    for gif in gifs:
        before = gif.stat().st_size
        make_videos(gif, gif.with_suffix(".webm"), gif.with_suffix(".mp4"))
        if not args.videos_only:
            recolor_gif(gif, args.colors)
        after = gif.stat().st_size
        webm = gif.with_suffix(".webm").stat().st_size
        print(
            f"{gif.name}: GIF {before / 1e6:.1f} -> {after / 1e6:.1f} MB, "
            f"webm {webm / 1e6:.2f} MB"
        )


if __name__ == "__main__":
    main()
