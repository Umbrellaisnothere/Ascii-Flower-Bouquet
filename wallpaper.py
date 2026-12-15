#!/usr/bin/env python3
"""Make a text-free spinning bouquet wallpaper at the exact size of your screen.

Examples
--------
    python3 wallpaper.py --bouquet 4 --size auto          # detect this screen
    python3 wallpaper.py --bouquet 9 --size 2560x1440     # any size you like
    python3 wallpaper.py --bouquet 1 --size phone         # preset (see --help)
    python3 wallpaper.py --all --size 1080p --formats png # a still of every bouquet

The bouquet is re-drawn for the shape you ask for, so nothing is stretched or
cropped. By default you get a PNG still plus MP4 and WebM loops of one full
rotation. Needs Pillow (``pip install pillow``) and, for the video formats,
ffmpeg on your PATH.
"""

import importlib.util
import math
import platform
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

from bouquets import BOUQUET_SPECS, build_bouquet_scene
from engine import (
    HEART_COLORS,
    NUM_HEARTS,
    SPIN_SPEED,
    compute_scene_bounds,
    grid_to_wallpaper,
    render_grid,
    wallpaper_cell,
)

PRESETS = {
    "720p": (1280, 720),
    "1080p": (1920, 1080),
    "1440p": (2560, 1440),
    "4k": (3840, 2160),
    "ultrawide": (3440, 1440),
    "phone": (1170, 2532),
}

FORMATS = ("png", "mp4", "webm", "gif")
MAX_SIDE = 7680


def parse_size(value):
    """Turn ``1920x1080`` (or ``1920×1080``) into ``(1920, 1080)``."""
    match = re.fullmatch(r"\s*(\d{3,5})\s*[x×X]\s*(\d{3,5})\s*", value)
    if not match:
        raise ValueError(f"Not a size: {value!r}. Use WIDTHxHEIGHT, e.g. 1920x1080.")
    width, height = int(match.group(1)), int(match.group(2))
    if max(width, height) > MAX_SIDE or min(width, height) < 320:
        raise ValueError(f"Size {width}x{height} is out of range (320 to {MAX_SIDE} pixels).")
    return width, height


def detect_screen_size():
    """Best-effort pixel size of the main screen, or ``None`` if unknown."""
    system = platform.system()
    try:
        if system == "Windows":
            import ctypes

            user32 = ctypes.windll.user32
            user32.SetProcessDPIAware()
            return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
        if system == "Darwin":
            out = subprocess.run(
                ["system_profiler", "SPDisplaysDataType"],
                capture_output=True, text=True, timeout=15,
            ).stdout
            match = re.search(r"Resolution:\s*(\d+)\s*x\s*(\d+)", out)
            if match:
                return int(match.group(1)), int(match.group(2))
        if shutil.which("xrandr"):
            out = subprocess.run(
                ["xrandr", "--current"], capture_output=True, text=True, timeout=10,
            ).stdout
            match = re.search(r"current\s+(\d+)\s*x\s*(\d+)", out)
            if match:
                return int(match.group(1)), int(match.group(2))
    except (OSError, subprocess.SubprocessError, AttributeError):
        pass
    try:
        import tkinter

        root = tkinter.Tk()
        root.withdraw()
        size = root.winfo_screenwidth(), root.winfo_screenheight()
        root.destroy()
        return size
    except Exception:  # no display, no tkinter, ...
        return None


def layout_for(width, height, fill=0.85):
    """Pick a font size and character grid that suit a ``width`` x ``height`` screen."""
    font_size = max(10, min(72, round(min(width / 95, height / 50))))
    cell_w, cell_h = wallpaper_cell(font_size)
    cols = max(40, int(width * fill / cell_w))
    rows = max(20, int(height * fill / cell_h))
    return font_size, cols, rows


class WallpaperRenderer:
    """Renders text-free frames of one bouquet at a fixed pixel size."""

    def __init__(self, bouquet_id, width, height, speed=SPIN_SPEED, fill=0.85, message=""):
        self.spec, self.scene = build_bouquet_scene(bouquet_id)
        self.bounds = compute_scene_bounds(self.scene)
        self.bouquet_id = bouquet_id
        self.width, self.height, self.speed, self.message = width, height, speed, message
        self.font_size, self.cols, self.rows = layout_for(width, height, fill)

    @property
    def loop_seconds(self):
        """One full turn of the bouquet: the length of a seamless loop."""
        return 2 * math.pi / max(self.speed, 1e-6)

    def hearts_at(self, t):
        """Floating hearts that return to their start after exactly one loop."""
        rnd = random.Random(10 + self.bouquet_id)
        turn = (t / self.loop_seconds) % 1.0
        hearts = []
        for _ in range(NUM_HEARTS):
            x, y0 = rnd.random(), rnd.random()
            laps = rnd.choice((1, 1, 2))          # whole laps, so the loop closes
            phase, color = rnd.uniform(0, 6.28), rnd.choice(HEART_COLORS)
            hearts.append([x, (y0 - laps * turn) % 1.0, 0.0, phase, color])
        return hearts

    def frame(self, t):
        chars, colors = render_grid(
            self.scene, t, self.cols, self.rows, self.hearts_at(t),
            message=self.message, hint="", bounds=self.bounds,
            spin_speed=self.speed, text=bool(self.message),
            loop=self.loop_seconds,
        )
        return grid_to_wallpaper(chars, colors, self.width, self.height, self.font_size)


def _ffmpeg_command(fmt, width, height, fps, path, crf=32):
    base = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
        "-r", f"{fps:.6f}", "-i", "-",
    ]
    even = "pad=ceil(iw/2)*2:ceil(ih/2)*2"
    if fmt == "mp4":
        return base + ["-vf", even, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(max(0, crf - 12)),
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    if fmt == "webm":
        return base + ["-vf", even, "-c:v", "libvpx-vp9", "-crf", str(crf), "-b:v", "0",
                       "-row-mt", "1", "-deadline", "good", "-cpu-used", "4",
                       "-pix_fmt", "yuv420p", str(path)]
    if fmt == "gif":
        return base + ["-filter_complex",
                       "split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse",
                       "-loop", "0", str(path)]
    raise ValueError(fmt)


def make_wallpapers(bouquet_id, width, height, out_dir, formats, fps=24,
                    speed=SPIN_SPEED, fill=0.85, message="", crf=32):
    """Write the requested files; returns the list of paths written."""
    renderer = WallpaperRenderer(bouquet_id, width, height, speed, fill, message)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"bouquet_{bouquet_id}_{width}x{height}"
    written = []

    if "png" in formats:
        path = out_dir / f"{stem}.png"
        renderer.frame(0.25).save(path, "PNG")  # same front-facing still as the gallery
        written.append(path)

    video_formats = [f for f in formats if f != "png"]
    if video_formats:
        if not shutil.which("ffmpeg"):
            print("ffmpeg was not found, so only the PNG was made. "
                  "Install ffmpeg to get MP4, WebM or GIF.", file=sys.stderr)
            return written
        seconds = 2 * math.pi / max(speed, 1e-6)
        n_frames = max(2, round(seconds * fps))
        jobs = []
        for fmt in video_formats:
            path = out_dir / f"{stem}.{fmt}"
            # Exactly n_frames per loop, so the video lasts exactly one turn.
            proc = subprocess.Popen(_ffmpeg_command(fmt, width, height, n_frames / seconds, path, crf),
                                    stdin=subprocess.PIPE)
            jobs.append((proc, path))
        try:
            for i in range(n_frames):
                data = renderer.frame(i * seconds / n_frames).tobytes()
                for proc, _ in jobs:
                    proc.stdin.write(data)
        finally:
            for proc, path in jobs:
                proc.stdin.close()
                if proc.wait() == 0:
                    written.append(path)
                else:
                    print(f"ffmpeg could not write {path}", file=sys.stderr)
    return written


def main(argv=None):
    import argparse

    parser = argparse.ArgumentParser(
        description="Text-free spinning bouquet wallpapers, drawn for your exact screen size.",
    )
    parser.add_argument("--bouquet", type=int, default=1,
                        choices=range(1, len(BOUQUET_SPECS) + 1),
                        metavar=f"1..{len(BOUQUET_SPECS)}", help="Which bouquet (default: 1).")
    parser.add_argument("--all", action="store_true", help="Make every bouquet.")
    parser.add_argument("--size", default="auto",
                        help="WIDTHxHEIGHT, 'auto' to detect this screen, or one of: "
                             + ", ".join(PRESETS) + " (default: auto).")
    parser.add_argument("--formats", default="png,mp4,webm",
                        help="Comma list from: " + ", ".join(FORMATS) + " (default: png,mp4,webm).")
    parser.add_argument("--out", type=Path, default=Path("wallpapers"), help="Output folder.")
    parser.add_argument("--fps", type=int, default=24, help="Video frames per second.")
    parser.add_argument("--crf", type=int, default=32,
                        help="Video quality, 20 (best, big) to 45 (small). Default 32.")
    parser.add_argument("--speed", type=float, default=SPIN_SPEED, help="Spin speed in rad/s.")
    parser.add_argument("--fill", type=float, default=0.85,
                        help="How much of the screen the drawing may use, 0.3 to 1 (default: 0.85).")
    parser.add_argument("--message", default="",
                        help="Optional words under the bouquet. Wallpapers have no text by default.")
    args = parser.parse_args(argv)

    formats = [f.strip().lower() for f in args.formats.split(",") if f.strip()]
    bad = [f for f in formats if f not in FORMATS]
    if bad or not formats:
        parser.error(f"unknown format(s): {', '.join(bad) or '(none)'}. Choose from {', '.join(FORMATS)}.")
    if not 0.3 <= args.fill <= 1.0:
        parser.error("--fill must be between 0.3 and 1.")

    key = args.size.strip().lower()
    try:
        if key == "auto":
            size = detect_screen_size()
            if not size:
                parser.error("could not detect the screen size here. Give it yourself, "
                             "e.g. --size 1920x1080")
            size = parse_size(f"{size[0]}x{size[1]}")
            print(f"Detected screen: {size[0]}x{size[1]}")
        elif key in PRESETS:
            size = PRESETS[key]
        else:
            size = parse_size(args.size)
    except ValueError as err:
        parser.error(str(err))

    if importlib.util.find_spec("PIL") is None:
        parser.error("Pillow is needed for wallpapers: pip install pillow")

    ids = [s["id"] for s in BOUQUET_SPECS] if args.all else [args.bouquet]
    for bid in ids:
        for path in make_wallpapers(bid, size[0], size[1], args.out, formats,
                                    fps=args.fps, speed=args.speed, fill=args.fill,
                                    message=args.message, crf=args.crf):
            print(f"Saved {path}")


if __name__ == "__main__":
    main()
