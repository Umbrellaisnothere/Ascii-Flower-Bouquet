"""Shared helpers for the render-snapshot tests."""

import hashlib
import json
import os
from pathlib import Path

from engine import compute_scene_bounds, render_grid, seeded_hearts

SNAPSHOTS = Path(__file__).with_name("snapshots.json")


def frame_hash(scene, seed=7, t=0.25):
    """Fingerprint of one rendered frame (characters and colors)."""
    bounds = compute_scene_bounds(scene)
    chars, colors = render_grid(
        scene, t, 100, 44, seeded_hearts(seed=seed),
        message="snapshot", hint="snapshot", bounds=bounds,
    )
    text = "\n".join("".join(row) for row in chars)
    text += "|" + ",".join(str(c) for row in colors for c in row)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_snapshot(key, current):
    """Compare with the saved fingerprint, or save it when UPDATE_SNAPSHOTS=1."""
    saved = json.loads(SNAPSHOTS.read_text()) if SNAPSHOTS.exists() else {}
    if os.environ.get("UPDATE_SNAPSHOTS"):
        saved[key] = current
        SNAPSHOTS.write_text(json.dumps(saved, indent=2, sort_keys=True) + "\n")
        return
    assert key in saved, f"no snapshot for {key}; run with UPDATE_SNAPSHOTS=1"
    assert current == saved[key], f"{key} no longer renders the same"
