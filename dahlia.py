"""Orange dahlia: tightly packed rings of pointed petals around a golden heart."""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine import (  # noqa: E402
    GREENS,
    PETAL_SHADE,
    make_argparser,
    make_leaf_points,
    run_entity,
)

DAHLIA_ORANGE = [130, 166, 172, 208, 214, 215]
DAHLIA_HEART = [136, 172, 178, 220]
DAHLIA_BRACT = [28, 34, 71, 77]

RINGS = 6
REACH = 0.96


def draw_dahlia(plot, fx, fy, zt, rx, ry, dim, rot, view=1.0, side=0.0):
    """Draw a dahlia from concentric rings of pointed, interleaved petals."""
    squash = 0.70 + 0.30 * abs(view)
    rx_eff = max(2.5, rx * squash)
    back = view < -0.18

    r0 = int(fy - ry) - 1
    r1 = int(fy + ry) + 2
    c0 = int(fx - rx_eff) - 1
    c1 = int(fx + rx_eff) + 2

    for row in range(r0, r1):
        dy = (row + 0.5 - fy) / ry
        for col in range(c0, c1):
            dx = (col + 0.5 - fx) / rx_eff
            s = math.hypot(dx, dy)
            if s > 1.03:
                continue

            ph = math.atan2(dy, dx)

            if back and s < 0.40:
                spikes = 0.5 + 0.5 * math.cos(8.0 * ph + rot * 0.4)
                if s < 0.16 + 0.24 * (spikes ** 0.9):
                    b = min(0.999, max(0.0, 0.46 - 0.2 * dx + dim))
                    plot(col, row, zt + 0.004, "*" if s < 0.16 else "+",
                         DAHLIA_BRACT[int(b * len(DAHLIA_BRACT))])
                    continue

            if s > REACH + 0.04:
                continue

            if s < 0.10 and not back:
                swirl = 0.5 + 0.5 * math.sin(3.0 * ph + 16.0 * s)
                b = min(0.999, max(0.0, 0.40 + 0.45 * swirl - 0.12 * dx + dim * 0.7))
                plot(col, row, zt + 0.004, "@" if s < 0.05 else "o",
                     DAHLIA_HEART[int(b * len(DAHLIA_HEART))])
                continue

            pos = min(RINGS - 1e-6, s / REACH * RINGS)
            ri = int(pos)
            u = pos - ri  # 0 at the ring's inner edge, 1 at its tip
            n = 6 + 2 * ri
            a = ((ph / (2.0 * math.pi)) * n + 0.5 * ri + rot * 0.08) % 1.0 - 0.5
            w = 0.50 * (1.0 - 0.82 * u) ** 0.8 + 0.03

            if abs(a) >= w:
                if ri == RINGS - 1:
                    continue
                # Gap between petals: the ring underneath shows as a dark groove.
                b = min(0.999, max(0.0, 0.16 + 0.04 * ri + dim))
                plot(col, row, zt + 0.001, "+", DAHLIA_ORANGE[int(b * len(DAHLIA_ORANGE))])
                continue

            rib = -0.16 if abs(a) < 0.035 and u > 0.12 else 0.0
            shadow = -0.26 if u < 0.20 and ri > 0 else 0.0
            edge = -0.14 if abs(a) > w * 0.82 else 0.0
            b = 0.40 + 0.34 * u + 0.05 * ri - 0.12 * dx - 0.16 * dy + rib + shadow + edge + dim
            b = min(0.999, max(0.0, b))
            plot(
                col,
                row,
                zt + 0.003 * (1.0 - 0.3 * s),
                PETAL_SHADE[int(b * len(PETAL_SHADE))],
                DAHLIA_ORANGE[int(b * len(DAHLIA_ORANGE))],
            )


def build_dahlia_scene():
    """Standalone spinning dahlia with a sturdy stem and serrated leaves."""
    rnd = random.Random(88)
    pts = []
    pos = (0.0, 0.31, 0.0)

    for j in range(60):
        t = j / 59
        y = 0.20 - 0.66 * t
        for k in range(6):
            a = k / 6 * 2 * math.pi
            pts.append((
                0.024 * math.cos(a), y, 0.024 * math.sin(a),
                math.cos(a), 0.0, math.sin(a), GREENS, -0.05, True, None,
            ))

    pts.extend(make_leaf_points((0.02, -0.12, 0.0), (0.72, 0.30, 0.25), L=0.38, W=0.090))
    pts.extend(make_leaf_points((-0.02, -0.22, 0.0), (-0.70, 0.26, -0.22), L=0.38, W=0.090))

    flowers = [{
        "pos": pos,
        "axis": (0.0, 0.35, 0.94),
        "radius": 0.29,
        "y_stretch": 1.0,
        "seed": 0.6,
        "draw": draw_dahlia,
    }]

    sparkles = [
        (0.46 * math.cos(a), rnd.uniform(-0.2, 0.65), 0.46 * math.sin(a),
         rnd.uniform(0, 6.28), rnd.uniform(1.8, 3.8))
        for a in (i / 14 * 2 * math.pi for i in range(14))
    ]
    return pts, flowers, [], sparkles


if __name__ == "__main__":
    parser = make_argparser("Spinning ASCII orange dahlia.")
    args = parser.parse_args()
    run_entity(
        build_dahlia_scene(),
        args,
        preview_stem="dahlia",
        message="orange dahlia ♥",
    )