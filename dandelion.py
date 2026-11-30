"""Yellow dandelion: dense layered ray florets around a golden heart disc floret. The dandelion is a common flowering plant. It is known for its bright yellow flowers and its ability to thrive in a variety of environments."""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine import (
    GREENS,
    PETAL_SHADE,
    make_argparser,
    make_leaf_points,
    run_entity,
)

DANDELION_YELLOW = [178, 214, 220, 226, 227, 228]
DANDELION_HEART = [136, 172, 178, 214]
DANDELION_BRACT = [28, 34, 71, 77]


def draw_dandelion(plot, fx, fy, zt, rx, ry, dim, rot, view=1.0, side=0.0):
    """Draw a dandelion head: many thin ray petals in staggered layers."""
    squash = 0.72 + 0.28 * abs(view)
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
            if s > 1.04:
                continue

            ph = math.atan2(dy, dx)

            # Green spiky bracts hugging the back of the head.
            if back and s < 0.60:
                spikes = 0.5 + 0.5 * math.cos(13.0 * ph + rot * 0.4)
                if s < 0.26 + 0.32 * (spikes ** 0.8):
                    b = min(0.999, max(0.0, 0.48 - 0.22 * dx + dim))
                    plot(col, row, zt + 0.004, "*" if s < 0.20 else "+",
                         DANDELION_BRACT[int(b * len(DANDELION_BRACT))])
                    continue

            # Outer rays: jagged, finely toothed rim.
            ray = 0.5 + 0.5 * math.cos(30.0 * ph + rot * 0.3)
            reach = 0.80 + 0.20 * (ray ** 0.55)
            if s > reach:
                continue

            if s < 0.19 and not back:
                swirl = 0.5 + 0.5 * math.sin(3.0 * ph + 14.0 * s)
                b = min(0.999, max(0.0, 0.40 + 0.40 * swirl - 0.12 * dx + dim * 0.7))
                plot(col, row, zt + 0.004, "@" if s < 0.09 else "o",
                     DANDELION_HEART[int(b * len(DANDELION_HEART))])
                continue

            # Inner layer of shorter rays sits in a different phase so layers read.
            inner = 0.5 + 0.5 * math.cos(20.0 * ph + 2.4 + 5.0 * s)
            groove = -0.34 if ray < 0.20 else 0.0
            if s < 0.58 and inner < 0.28:
                groove = -0.30
            edge = -0.12 if s > reach - 0.07 else 0.0
            layer = 0.10 * math.sin(s * 14.0)
            b = 0.66 - 0.14 * dx - 0.18 * dy + groove + edge + layer + dim
            b = min(0.999, max(0.0, b))
            plot(
                col,
                row,
                zt + 0.003 * (1.0 - 0.3 * s),
                PETAL_SHADE[int(b * len(PETAL_SHADE))],
                DANDELION_YELLOW[int(b * len(DANDELION_YELLOW))],
            )


def build_dandelion_scene():
    """Standalone spinning dandelion with a long stem and toothed basal leaves."""
    rnd = random.Random(44)
    pts = []
    pos = (0.0, 0.32, 0.0)

    for j in range(60):
        t = j / 59
        y = 0.20 - 0.66 * t
        for k in range(6):
            a = k / 6 * 2 * math.pi
            pts.append((
                0.020 * math.cos(a), y, 0.020 * math.sin(a),
                math.cos(a), 0.0, math.sin(a), GREENS, -0.05, True, None,
            ))

    pts.extend(make_leaf_points((0.02, -0.22, 0.0), (0.80, 0.30, 0.20), L=0.46, W=0.060))
    pts.extend(make_leaf_points((-0.02, -0.25, 0.0), (-0.78, 0.26, -0.22), L=0.46, W=0.060))
    pts.extend(make_leaf_points((0.0, -0.28, 0.02), (0.10, 0.22, 0.85), L=0.40, W=0.055))

    flowers = [{
        "pos": pos,
        "axis": (0.0, 0.35, 0.94),
        "radius": 0.25,
        "y_stretch": 1.0,
        "seed": 0.2,
        "draw": draw_dandelion,
    }]

    sparkles = [
        (0.45 * math.cos(a), rnd.uniform(-0.2, 0.65), 0.45 * math.sin(a),
         rnd.uniform(0, 6.28), rnd.uniform(1.8, 3.8))
        for a in (i / 14 * 2 * math.pi for i in range(14))
    ]
    return pts, flowers, [], sparkles


if __name__ == "__main__":
    parser = make_argparser("Spinning ASCII dandelion.")
    args = parser.parse_args()
    run_entity(
        build_dandelion_scene(),
        args,
        preview_stem="dandelion",
        message="dandelion ♥",
    )