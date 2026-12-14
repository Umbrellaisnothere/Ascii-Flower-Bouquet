"""Red hibiscus: five broad twisting petals, deep throat and a long stamen column."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine import (  # noqa: E402
    PETAL_SHADE,
    build_flower_scene,
    run_standalone,
)

HIBISCUS_RED = [124, 160, 196, 196, 203, 209]
HIBISCUS_THROAT = [52, 88, 124]
HIBISCUS_POLLEN = [178, 220, 226, 227]
HIBISCUS_STIGMA = [124, 160, 196]
HIBISCUS_CALYX = [28, 34, 71, 77]


def draw_hibiscus(plot, fx, fy, zt, rx, ry, dim, rot, view=1.0, side=0.0):
    """Draw a hibiscus: pinwheel petals with ruffled edges and a stamen column."""
    squash = 0.70 + 0.30 * abs(view)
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
            if s > 1.05:
                continue

            ph = math.atan2(dy, dx)

            if back and s < 0.42:
                sep = abs(((ph - up) % span) - half)
                if s < 0.16 or sep < 0.34:
                    b = min(0.999, max(0.0, 0.46 - 0.2 * dx + dim))
                    plot(col, row, zt + 0.004, "*" if s < 0.16 else "+",
                         HIBISCUS_CALYX[int(b * len(HIBISCUS_CALYX))])
                    continue

            # Petals twist slightly with radius so each overlaps its neighbour.
            pht = ph + 0.55 * s
            rel = (pht - up + half) % span - half
            na = abs(rel)
            frill = 0.035 * math.sin(11.0 * ph + rot * 0.5)
            reach = 1.0 - 0.40 * (na / half) ** 2.0 + frill
            if s > reach:
                continue

            if not back and s < 0.27:
                star = 0.5 + 0.5 * math.cos(5.0 * pht - 5.0 * up)
                b = min(0.999, max(0.0, 0.25 + 0.40 * star * s / 0.27 - 0.10 * dx + dim * 0.6))
                plot(col, row, zt + 0.004, "#" if s > 0.16 else "o",
                     HIBISCUS_THROAT[int(b * len(HIBISCUS_THROAT))])
                continue

            fade = max(0.0, 1.0 - s / 0.62)
            streak = -0.22 * fade if na < 0.16 else 0.0
            underlap = 0.14 * (rel / half)
            edge = -0.14 if s > reach - 0.07 else 0.0
            ridge = -0.34 if na > half * 0.86 and s > 0.27 else 0.0
            b = 0.66 - 0.12 * dx - 0.16 * dy - 0.20 * fade + underlap + streak + edge + ridge + dim
            b = min(0.999, max(0.0, b))
            plot(
                col,
                row,
                zt + 0.003 * (1.0 - 0.3 * s),
                PETAL_SHADE[int(b * len(PETAL_SHADE))],
                HIBISCUS_RED[int(b * len(HIBISCUS_RED))],
            )

    if back:
        return

    # Long staminal column sweeping out of the throat toward the viewer.
    ex = 0.34 + 0.40 * max(-1.0, min(1.0, side))
    ey = -0.52
    steps = 26
    for i in range(steps + 1):
        t = i / steps
        col = int(fx + ex * t * rx_eff)
        row = int(fy + ey * t * ry)
        b = min(0.999, max(0.0, 0.55 + 0.30 * t + dim * 0.5))
        plot(col, row, zt + 0.010 + 0.001 * t, "#" if t < 0.6 else "*",
             HIBISCUS_POLLEN[int(b * len(HIBISCUS_POLLEN))])

    # Pollen-dusted anthers along the upper column, red stigma at the tip.
    for k in range(10):
        a = k / 10 * 2.0 * math.pi
        t = 0.62 + 0.28 * ((k * 0.37) % 1.0)
        col = int(fx + (ex * t + 0.15 * math.cos(a)) * rx_eff)
        row = int(fy + (ey * t + 0.15 * math.sin(a)) * ry)
        plot(col, row, zt + 0.012, "o", HIBISCUS_POLLEN[2])
    for k in range(5):
        a = k / 5 * 2.0 * math.pi
        col = int(fx + (ex + 0.07 * math.cos(a)) * rx_eff)
        row = int(fy + (ey + 0.07 * math.sin(a)) * ry)
        plot(col, row, zt + 0.014, "@", HIBISCUS_STIGMA[2])


def build_hibiscus_scene():
    """Standalone spinning hibiscus with a stem and glossy broad leaves."""
    return build_flower_scene(
        draw_hibiscus,
        seed=77,
        radius=0.3,
        flower_y=0.3,
        phase=0.1,
        stem_radius=0.022,
        sparkle_radius=0.46,
        leaves=[
            ((0.02, -0.1, 0.0), (0.72, 0.3, 0.25), 0.38, 0.1),
            ((-0.02, -0.2, 0.0), (-0.7, 0.26, -0.22), 0.38, 0.1),
            ((0.0, -0.28, 0.02), (0.12, 0.22, 0.84), 0.32, 0.09),
        ],
    )


if __name__ == "__main__":
    run_standalone(
        build_hibiscus_scene,
        "Spinning ASCII red hibiscus.",
        preview_stem="hibiscus",
        message="red hibiscus ♥",
    )
