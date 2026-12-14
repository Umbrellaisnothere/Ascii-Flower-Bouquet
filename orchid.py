"""Purple orchid: broad round petals, slim sepals and a deep magenta lip."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine import (  # noqa: E402
    PETAL_SHADE,
    build_flower_scene,
    run_standalone,
)

ORCHID_PETAL = [133, 170, 176, 177, 213, 219]
ORCHID_SEPAL = [96, 133, 170, 176, 177, 213]
ORCHID_LIP = [53, 90, 127, 162]
ORCHID_COLUMN = [223, 229, 230, 231]
ORCHID_CALYX = [28, 34, 71, 77]


def _ellipse(x, y, cx, cy, a, b, ang):
    """Normalised distance to a rotated ellipse (<1 means inside)."""
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = x - cx, y - cy
    u = px * ca + py * sa
    v = -px * sa + py * ca
    return math.hypot(u / a, v / b)


def draw_orchid(plot, fx, fy, zt, rx, ry, dim, rot, view=1.0, side=0.0):
    """Draw a moth-orchid: 2 round petals, 3 sepals, lip and column."""
    squash = 0.66 + 0.34 * abs(view)
    rx_eff = max(2.5, rx * squash)
    theta = math.sin(rot * 0.25) * 0.35
    ct, st = math.cos(theta), math.sin(theta)
    back = view < -0.18

    r0 = int(fy - ry) - 1
    r1 = int(fy + ry) + 2
    c0 = int(fx - rx_eff) - 1
    c1 = int(fx + rx_eff) + 2

    for row in range(r0, r1):
        ody = (row + 0.5 - fy) / ry
        for col in range(c0, c1):
            odx = (col + 0.5 - fx) / rx_eff
            if math.hypot(odx, ody) > 1.12:
                continue
            # Rotate the flower face by a small wobble.
            dx = odx * ct + ody * st
            dy = -odx * st + ody * ct
            s = math.hypot(dx, dy)

            if back and s < 0.12:
                b = min(0.999, max(0.0, 0.45 - 0.2 * dx + dim))
                plot(col, row, zt + 0.004, "*", ORCHID_CALYX[int(b * len(ORCHID_CALYX))])
                continue

            if not back:
                # Column: pale cap at the heart of the flower.
                if s < 0.085:
                    b = min(0.999, max(0.0, 0.70 - 0.2 * dx + dim * 0.5))
                    plot(col, row, zt + 0.006, "@" if s < 0.045 else "o",
                         ORCHID_COLUMN[int(b * len(ORCHID_COLUMN))])
                    continue

                # Lip: small three-part labellum with a dark throat.
                lip = _ellipse(dx, dy, 0.0, 0.31, 0.15, 0.27, 0.0)
                side_lobes = min(
                    _ellipse(dx, dy, -0.16, 0.16, 0.10, 0.15, 0.5),
                    _ellipse(dx, dy, 0.16, 0.16, 0.10, 0.15, -0.5),
                )
                if lip < 1.0 or side_lobes < 1.0:
                    e = min(lip, side_lobes)
                    b = min(0.999, max(0.0, 0.62 - 0.30 * e - 0.15 * dx + dim))
                    plot(col, row, zt + 0.005,
                         "#" if e > 0.78 else ("o" if e > 0.35 else "+"),
                         ORCHID_LIP[int(b * len(ORCHID_LIP))])
                    continue

                # Broad round side petals (drawn above the sepals).
                pl = _ellipse(dx, dy, -0.50, -0.04, 0.47, 0.40, -0.18)
                pr = _ellipse(dx, dy, 0.50, -0.04, 0.47, 0.40, 0.18)
                e = min(pl, pr)
                if e < 1.0:
                    vein = 0.5 + 0.5 * math.cos(11.0 * math.atan2(dy + 0.04, abs(dx) - 0.05))
                    edge = -0.14 if e > 0.90 else 0.0
                    b = 0.50 + 0.26 * e - 0.15 * dx - 0.16 * dy - 0.10 * (1.0 - vein) * (1.0 - e) + edge + dim
                    b = min(0.999, max(0.0, b))
                    plot(col, row, zt + 0.003, PETAL_SHADE[int(b * len(PETAL_SHADE))],
                         ORCHID_PETAL[int(b * len(ORCHID_PETAL))])
                    continue

            # Slim sepals: dorsal on top, lateral pair pointing down.
            e_top = _ellipse(dx, dy, 0.0, -0.58, 0.19, 0.40, 0.0)
            e_ll = _ellipse(dx, dy, -0.31, 0.46, 0.17, 0.40, 0.55)
            e_lr = _ellipse(dx, dy, 0.31, 0.46, 0.17, 0.40, -0.55)
            e = min(e_top, e_ll, e_lr)
            if e < 1.0:
                rib = -0.18 if abs(dx) < 0.025 and e < 0.8 else 0.0
                edge = -0.12 if e > 0.88 else 0.0
                b = 0.52 + 0.22 * e - 0.15 * dx - 0.12 * dy + rib + edge + dim
                b = min(0.999, max(0.0, b))
                plot(col, row, zt + 0.002, PETAL_SHADE[int(b * len(PETAL_SHADE))],
                     ORCHID_SEPAL[int(b * len(ORCHID_SEPAL))])
                continue

            # Back view: broad petals still show behind the sepals.
            if back:
                pl = _ellipse(dx, dy, -0.50, -0.04, 0.47, 0.40, -0.18)
                pr = _ellipse(dx, dy, 0.50, -0.04, 0.47, 0.40, 0.18)
                e = min(pl, pr)
                if e < 1.0:
                    b = min(0.999, max(0.0, 0.46 + 0.20 * e - 0.15 * dx + dim))
                    plot(col, row, zt + 0.001, PETAL_SHADE[int(b * len(PETAL_SHADE))],
                         ORCHID_SEPAL[int(b * len(ORCHID_SEPAL))])


def build_orchid_scene():
    """Standalone spinning orchid with an arching stem and broad leaves."""
    return build_flower_scene(
        draw_orchid,
        seed=55,
        radius=0.28,
        flower_y=0.3,
        phase=0.3,
        stem_radius=0.018,
        sparkle_radius=0.46,
        leaves=[
            ((0.02, -0.28, 0.0), (0.8, 0.22, 0.18), 0.46, 0.115),
            ((-0.02, -0.3, 0.0), (-0.78, 0.2, -0.2), 0.46, 0.115),
        ],
    )


if __name__ == "__main__":
    run_standalone(
        build_orchid_scene,
        "Spinning ASCII purple orchid.",
        preview_stem="orchid",
        message="purple orchid ♥",
    )
