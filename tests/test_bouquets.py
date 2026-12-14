"""Checks the bouquet definitions, rendering and the command line."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

from bouquets import BOUQUET_SPECS, _DRAW_MAP, build_bouquet_scene
from engine import render_grid, seeded_hearts
from snapshot_utils import check_snapshot, frame_hash

ROOT = Path(__file__).resolve().parent.parent
IDS = [spec["id"] for spec in BOUQUET_SPECS]


def run_cli(*args, script="bouquet3d.py"):
    return subprocess.run(
        [sys.executable, str(ROOT / script), *args],
        capture_output=True, text=True, encoding="utf-8", timeout=120,
    )


def test_ids_are_consecutive_from_one():
    assert IDS == list(range(1, len(IDS) + 1))


def test_names_and_seeds_are_unique():
    assert len({s["name"] for s in BOUQUET_SPECS}) == len(BOUQUET_SPECS)
    assert len({s["seed"] for s in BOUQUET_SPECS}) == len(BOUQUET_SPECS)


@pytest.mark.parametrize("spec", BOUQUET_SPECS, ids=lambda s: f"{s['id']}-{s['name']}")
def test_every_bouquet_has_twelve_known_flowers(spec):
    assert len(spec["types"]) == 12
    assert set(spec["types"]) <= set(_DRAW_MAP), "unknown flower type"
    assert spec["subtitle"].strip()


@pytest.mark.parametrize("bid", IDS)
def test_bouquet_builds_and_renders(bid):
    spec, scene = build_bouquet_scene(bid)
    pts, flowers, babies, sparkles = scene
    assert len(flowers) == 12
    chars, colors = render_grid(
        scene, 0.0, 100, 44, seeded_hearts(), message=spec["name"], hint=spec["subtitle"],
    )
    assert len(chars) == 44 and all(len(row) == 100 for row in chars)
    filled = sum(ch != " " for row in chars for ch in row)
    assert filled > 600, "bouquet looks empty"


@pytest.mark.parametrize("bid", IDS)
def test_bouquet_render_matches_snapshot(bid):
    """Catches accidental visual changes.

    If you changed how something looks on purpose, refresh the saved hashes:
        UPDATE_SNAPSHOTS=1 python3 -m pytest
    """
    _, scene = build_bouquet_scene(bid)
    check_snapshot(f"bouquet_{bid}", frame_hash(scene, seed=10 + bid))


def test_index_html_matches_bouquets_py():
    """The gallery hardcodes its bouquet list; make sure it has not drifted."""
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    block = html[html.index("const bouquets = ["): html.index("const SPIN_CYCLE_MS")]
    names = [n.replace("&amp;", "&") for n in re.findall(r'\n\s+name: "([^"]+)"', block)]
    kinds = [set(re.findall(r'"(\w+)"', f)) for f in re.findall(r"flowers: \[([^\]]*)\]", block)]
    stills = re.findall(r'still: "([^"]+)"', block)
    animated = re.findall(r'animated: "([^"]+)"', block)

    assert names == [s["name"] for s in BOUQUET_SPECS]
    assert kinds == [set(s["types"]) for s in BOUQUET_SPECS]
    for path in stills + animated:
        assert (ROOT / path).exists(), f"{path} is referenced by index.html but missing"
    for path in animated:
        for ext in (".webm", ".mp4"):
            assert (ROOT / path).with_suffix(ext).exists(), f"missing {ext} for {path}"


@pytest.mark.parametrize("bid", [1, len(IDS)])
def test_cli_prints_a_frame(bid):
    result = run_cli("--bouquet", str(bid), "--frames", "1", "--cols", "70", "--rows", "30")
    assert result.returncode == 0, result.stderr
    assert f"[{bid}/{len(IDS)}]" in result.stdout


def test_cli_rejects_unknown_bouquet():
    result = run_cli("--bouquet", str(len(IDS) + 1), "--frames", "1")
    assert result.returncode != 0


@pytest.mark.parametrize(
    "script",
    ["tulip.py", "lily.py", "rose.py", "dandelion.py", "orchid.py",
     "cherry_blossom.py", "hibiscus.py", "dahlia.py"],
)
def test_each_flower_runs_standalone(script):
    result = run_cli("--frames", "1", "--cols", "60", "--rows", "30", script=script)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip()
