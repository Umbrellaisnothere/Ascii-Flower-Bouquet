"""Cherry blossom: five notched pale-pink petals with red-tipped stamens."""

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

CHERRY_PINK = [175, 218, 224, 225, 231, 231]
CHERRY_STAMEN = [168, 204, 211, 225]
CHERRY_ANTHER = [124, 160, 197]
CHERRY_CALYX = [52, 88, 124, 131]
BARK = [94, 95, 137, 138]


def _ang_dist(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def draw_cherry(plot, fx, fy, zt, rx, ry, dim, rot, view=1.0, side=0.0):
    """Draw a five-petal cherry blossom with notched petal tips."""
    squash = 0.68 + 0.32 * abs(view)
    rx_eff = max(2.5, rx * squash)
    up = -math.pi / 2.0 + rot * 0.25
    span = 2.0 * math.pi / 5.0
    half = span / 2.0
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
            rel = (ph - up + half) % span - half
            na = abs(rel)

            if back and s < 0.32:
                sep = half - na
                if s < 0.12 or sep < 0.30:
                    b = min(0.999, max(0.0, 0.45 - 0.2 * dx + dim))
                    plot(col, row, zt + 0.004, "*" if s < 0.12 else "+",
                         CHERRY_CALYX[int(b * len(CHERRY_CALYX))])
                    continue

            if not back and 0.10 <= s <= 0.56:
                sx = dx - 0.03 * max(-1.0, min(1.0, side))
                ss = math.hypot(sx, dy)
                sph = math.atan2(dy, sx)
                near = min(_ang_dist(sph, up + k * (2 * math.pi / 10) + 0.2) for k in range(10))
                if 0.10 <= ss <= 0.50 and ss * near < 0.016:
                    b = min(0.999, max(0.0, 0.70 - 0.2 * dx + dim * 0.5))
                    if ss > 0.42:
                        plot(col, row, zt + 0.005, "@", CHERRY_ANTHER[int(b * len(CHERRY_ANTHER))])
                    else:
                        plot(col, row, zt + 0.004, "*", CHERRY_STAMEN[int(b * len(CHERRY_STAMEN))])
                    continue

            if s < 0.09 and not back:
                b = min(0.999, max(0.0, 0.50 - 0.2 * dx + dim))
                plot(col, row, zt + 0.004, "o", CHERRY_CALYX[int(b * len(CHERRY_CALYX))])
                continue

            # Rounded petals meeting in V-gaps, each with a small notch at its tip.
            reach = 1.0 - 0.78 * (na / half) ** 2
            reach -= 0.17 * max(0.0, 1.0 - na / 0.10)
            if s > reach:
                continue

            deep = 0.34 * max(0.0, 1.0 - s / 0.55)
            vein = -0.10 if (na < 0.05 and 0.14 < s < 0.72) else 0.0
            edge = -0.12 if s > reach - 0.07 else 0.0
            petal_tone = 0.05 * math.sin(2.0 + 5.0 * math.floor((ph - up + half) / span))
            b = 0.74 - 0.14 * dx - 0.16 * dy - deep + vein + edge + petal_tone + dim
            b = min(0.999, max(0.0, b))
            plot(
                col,
                row,
                zt + 0.003 * (1.0 - 0.3 * s),
                PETAL_SHADE[int(b * len(PETAL_SHADE))],
                CHERRY_PINK[int(b * len(CHERRY_PINK))],
            )


def build_cherry_scene():
    """Standalone spinning cherry blossom on a brown twig with small leaves."""
    rnd = random.Random(66)
    pts = []
    pos = (0.0, 0.30, 0.0)

    for j in range(60):
        t = j / 59
        y = 0.20 - 0.66 * t
        for k in range(6):
            a = k / 6 * 2 * math.pi
            pts.append((
                0.020 * math.cos(a), y, 0.020 * math.sin(a),
                math.cos(a), 0.0, math.sin(a), BARK, -0.05, True, None,
            ))

    pts.extend(make_leaf_points((0.02, -0.08, 0.0), (0.72, 0.38, 0.22), L=0.30, W=0.065))
    pts.extend(make_leaf_points((-0.02, -0.20, 0.0), (-0.70, 0.32, -0.22), L=0.30, W=0.065))

    flowers = [{
        "pos": pos,
        "axis": (0.0, 0.35, 0.94),
        "radius": 0.28,
        "y_stretch": 1.0,
        "seed": 0.5,
        "draw": draw_cherry,
    }]

    sparkles = [
        (0.46 * math.cos(a), rnd.uniform(-0.2, 0.65), 0.46 * math.sin(a),
         rnd.uniform(0, 6.28), rnd.uniform(1.8, 3.8))
        for a in (i / 14 * 2 * math.pi for i in range(14))
    ]
    return pts, flowers, [], sparkles


if __name__ == "__main__":
    parser = make_argparser("Spinning ASCII cherry blossom.")
    args = parser.parse_args()
    run_entity(
        build_cherry_scene(),
        args,
        preview_stem="cherry_blossom",
        message="cherry blossom ♥",
    )