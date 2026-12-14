"""Checks that every flower draws sensibly and every scene builds."""

import math

import pytest
from snapshot_utils import check_snapshot, frame_hash

from cherry_blossom import build_cherry_scene, draw_cherry
from dahlia import build_dahlia_scene, draw_dahlia
from dandelion import build_dandelion_scene, draw_dandelion
from hibiscus import build_hibiscus_scene, draw_hibiscus
from lily import build_lily_scene, draw_lily
from orchid import build_orchid_scene, draw_orchid
from rose import build_rose_scene, draw_rose
from tulip import build_tulip_scene, draw_tulip

FLOWERS = {
    "tulip": (draw_tulip, build_tulip_scene),
    "lily": (draw_lily, build_lily_scene),
    "rose": (draw_rose, build_rose_scene),
    "dandelion": (draw_dandelion, build_dandelion_scene),
    "orchid": (draw_orchid, build_orchid_scene),
    "cherry": (draw_cherry, build_cherry_scene),
    "hibiscus": (draw_hibiscus, build_hibiscus_scene),
    "dahlia": (draw_dahlia, build_dahlia_scene),
}

VIEWS = (-1.0, -0.5, 0.0, 0.5, 1.0)
SIDES = (-1.0, 0.0, 1.0)
ROTS = (0.0, 1.3, 4.0)


def draw_once(draw_fn, view, side, rot, rx=14.0, ry=7.0, fx=40.0, fy=20.0, dim=0.0):
    pixels = []

    def plot(col, row, z, ch, color):
        pixels.append((col, row, z, ch, color))

    draw_fn(plot, fx, fy, 0.0, rx, ry, dim, rot, view=view, side=side)
    return pixels


@pytest.mark.parametrize("name", FLOWERS)
@pytest.mark.parametrize("view", VIEWS)
@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("rot", ROTS)
def test_draw_function_plots_valid_pixels(name, view, side, rot):
    draw_fn, _ = FLOWERS[name]
    rx, ry, fx, fy = 14.0, 7.0, 40.0, 20.0
    pixels = draw_once(draw_fn, view, side, rot, rx, ry, fx, fy)

    assert len(pixels) > 25, f"{name} drew almost nothing"
    for col, row, z, ch, color in pixels:
        assert isinstance(col, int) and isinstance(row, int)
        assert math.isfinite(z)
        assert isinstance(ch, str) and len(ch) == 1 and ch != " "
        assert isinstance(color, int) and 0 <= color <= 255
        # A flower should stay roughly inside the box it was given.
        assert abs(col - fx) <= rx * 1.5 + 3
        assert abs(row - fy) <= ry * 1.5 + 3


@pytest.mark.parametrize("name", FLOWERS)
@pytest.mark.parametrize("dim", (-0.4, 0.0))
def test_dim_never_breaks_color_range(name, dim):
    draw_fn, _ = FLOWERS[name]
    for col, row, z, ch, color in draw_once(draw_fn, 1.0, 0.0, 0.5, dim=dim):
        assert 0 <= color <= 255


@pytest.mark.parametrize("name", FLOWERS)
def test_tiny_flowers_do_not_crash(name):
    # Flowers at the back of a bouquet are drawn only a few cells wide.
    draw_fn, _ = FLOWERS[name]
    for view in VIEWS:
        draw_once(draw_fn, view, 0.0, 0.0, rx=2.0, ry=1.0)


@pytest.mark.parametrize("name", FLOWERS)
def test_scene_has_the_expected_shape(name):
    draw_fn, build = FLOWERS[name]
    pts, flowers, babies, sparkles = build()
    assert pts and sparkles
    assert len(flowers) == 1
    flower = flowers[0]
    assert flower["draw"] is draw_fn
    assert flower["radius"] > 0


@pytest.mark.parametrize("name", FLOWERS)
def test_standalone_scene_matches_snapshot(name):
    """Catches accidental changes to a flower's stem, leaves or sparkles."""
    _, build = FLOWERS[name]
    check_snapshot(f"flower_{name}", frame_hash(build(), t=0.4))
