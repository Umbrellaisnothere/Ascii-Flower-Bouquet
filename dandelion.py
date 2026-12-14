"""Yellow dandelion: dense layered ray florets around a golden heart."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine import (  # noqa: E402
    PETAL_SHADE,
    build_flower_scene,
    run_standalone,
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
    return build_flower_scene(
        draw_dandelion,
        seed=44,
        radius=0.25,
        flower_y=0.32,
        phase=0.2,
        leaves=[
            ((0.02, -0.22, 0.0), (0.8, 0.3, 0.2), 0.46, 0.06),
            ((-0.02, -0.25, 0.0), (-0.78, 0.26, -0.22), 0.46, 0.06),
            ((0.0, -0.28, 0.02), (0.1, 0.22, 0.85), 0.4, 0.055),
        ],
    )


if __name__ == "__main__":
    run_standalone(
        build_dandelion_scene,
        "Spinning ASCII dandelion.",
        preview_stem="dandelion",
        message="dandelion ♥",
    )
