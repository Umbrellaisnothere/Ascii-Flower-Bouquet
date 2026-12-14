"""The icon files the page links to must exist and be the right size."""

import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def test_every_linked_icon_exists_with_its_declared_size():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    links = re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', html)
    assert links, "index.html should link an icon"
    for tag in links:
        href = re.search(r'href="([^"]+)"', tag).group(1)
        path = ROOT / href
        assert path.exists(), href
        match = re.search(r'sizes="(\d+)x(\d+)"', tag)
        if match and path.suffix == ".png":
            assert Image.open(path).size == (int(match.group(1)), int(match.group(2))), href


def test_round_icons_have_transparent_corners():
    for name in ("icon-32.png", "icon-192.png", "icon-512.png"):
        img = Image.open(ROOT / "icons" / name).convert("RGBA")
        assert img.getpixel((0, 0))[3] == 0, name
        assert img.getpixel((img.width // 2, img.height // 2))[3] == 255, name
