"""Tests for text-free rendering and the wallpaper maker."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import wallpaper
from bouquets import BOUQUET_SPECS, build_bouquet_scene
from engine import compute_scene_bounds, render_grid, seeded_hearts

ROOT = Path(__file__).resolve().parent.parent


def _grid(text):
    _, scene = build_bouquet_scene(2)
    hearts = seeded_hearts(seed=12)
    return render_grid(
        scene, 0.25, 90, 40, hearts, message="HELLO MESSAGE", hint="HINT LINE",
        bounds=compute_scene_bounds(scene), text=text,
    )


def test_text_is_on_by_default_and_can_be_removed():
    with_text, _ = _grid(True)
    without, _ = _grid(False)
    joined = lambda g: "\n".join("".join(r) for r in g)
    assert "HELLO MESSAGE" in joined(with_text) and "HINT LINE" in joined(with_text)
    assert "HELLO" not in joined(without) and "HINT" not in joined(without)
    # the bouquet itself still draws, and uses the rows the text would have taken
    assert sum(c != " " for r in without for c in r) > 200
    assert any(c != " " for c in without[-1]) or any(c != " " for c in without[-2])


@pytest.mark.parametrize("value, expected", [
    ("1920x1080", (1920, 1080)), ("2560X1440", (2560, 1440)),
    (" 1170 × 2532 ", (1170, 2532)),
])
def test_parse_size_accepts(value, expected):
    assert wallpaper.parse_size(value) == expected


@pytest.mark.parametrize("value", ["", "auto", "1920", "12x5", "99999x1080", "axb", "1920x1080x3"])
def test_parse_size_rejects(value):
    with pytest.raises(ValueError):
        wallpaper.parse_size(value)


@pytest.mark.parametrize("size", [(1920, 1080), (1080, 2340), (3440, 1440), (800, 600)])
def test_layout_fits_inside_the_screen(size):
    width, height = size
    from engine import wallpaper_cell
    font, cols, rows = wallpaper.layout_for(width, height)
    cw, ch = wallpaper_cell(font)
    assert cols * cw <= width and rows * ch <= height


def test_wallpaper_frame_has_exact_size_and_no_text():
    r = wallpaper.WallpaperRenderer(3, 1280, 720)
    img = r.frame(0.25)
    assert img.size == (1280, 720)
    assert img.getbbox() is not None
    # same call twice is identical (deterministic, safe to loop)
    assert r.frame(0.25).tobytes() == img.tobytes()


def test_png_only_run_writes_one_file(tmp_path):
    out = wallpaper.make_wallpapers(1, 960, 540, tmp_path, ["png"])
    assert [p.name for p in out] == ["bouquet_1_960x540.png"]
    assert out[0].stat().st_size > 1000


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_video_has_requested_size_and_even_dimensions(tmp_path):
    out = wallpaper.make_wallpapers(1, 641, 361, tmp_path, ["webm"], fps=6, speed=3.0)
    assert [p.suffix for p in out] == [".webm"]
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(out[0])],
        capture_output=True, text=True,
    ).stdout.strip()
    w, h = map(int, probe.split(","))
    assert (w, h) == (642, 362)  # padded up to even numbers, never cropped


def test_cli_rejects_bad_input(tmp_path):
    def run(*args):
        return subprocess.run(
            [sys.executable, "wallpaper.py", *args, "--out", str(tmp_path)],
            cwd=ROOT, capture_output=True, text=True,
        )
    assert run("--size", "nonsense").returncode == 2
    assert run("--size", "1080p", "--formats", "bmp").returncode == 2
    assert run("--size", "1080p", "--bouquet", str(len(BOUQUET_SPECS) + 1)).returncode == 2
    ok = run("--size", "720p", "--formats", "png")
    assert ok.returncode == 0 and (tmp_path / "bouquet_1_1280x720.png").exists()


def test_no_text_flag_on_bouquet_cli():
    base = [sys.executable, "bouquet3d.py", "--bouquet", "2", "--frames", "1", "--cols", "80", "--rows", "30",
            "--message", "MYMESSAGE"]
    shown = subprocess.run(base, cwd=ROOT, capture_output=True, text=True).stdout
    hidden = subprocess.run(base + ["--no-text"], cwd=ROOT, capture_output=True, text=True).stdout
    assert "MYMESSAGE" in shown and "MYMESSAGE" not in hidden
    assert "/11]" in shown and "/11]" not in hidden


def test_site_wallpaper_files_exist_for_every_bouquet():
    folder = ROOT / "some_previews" / "wallpapers"
    for spec in BOUQUET_SPECS:
        for size in ("1920x1080", "1080x2340"):
            for ext in ("png", "webm"):
                assert (folder / f"bouquet_{spec['id']}_{size}.{ext}").exists(), (spec["id"], size, ext)


@pytest.mark.parametrize("bouquet", [1, 4, 6, 9, 11])
@pytest.mark.parametrize("speed", [0.6, 0.9, 0.35])
def test_wallpaper_loop_closes_exactly(bouquet, speed):
    """The frame one full turn later must equal the first frame, pixel for pixel,
    otherwise a looping video visibly jumps at the seam."""
    r = wallpaper.WallpaperRenderer(bouquet, 480, 270, speed=speed)
    loop = r.loop_seconds
    for t in (0.0, 0.7, 2.3, 5.1):
        assert r.frame(t).tobytes() == r.frame(t + loop).tobytes(), (bouquet, speed, t)


def test_wallpaper_still_moves_between_frames():
    r = wallpaper.WallpaperRenderer(2, 480, 270)
    assert r.frame(0.0).tobytes() != r.frame(r.loop_seconds / 8).tobytes()
