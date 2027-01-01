"""The office in 3D for the animations: pictures of the room from render_rooms.py, with the CO2 drawn on top as dots."""
from pathlib import Path

import numpy as np
from PIL import Image

PICTURES = Path(__file__).resolve().parent / "rooms_3d"
SIZE = np.array([5.85, 3.53, 3.50])                              # metres: wide, high, deep
PER_PPM, DOT = 0.134, np.array([181, 72, 90]) / 255              # dots for one ppm, and their colour
VIEW = dict(np.load(PICTURES / "view.npz"))                      # the camera, and how far away each pixel is
HIGH, WIDE = VIEW["inside"].shape                                # pixels of one room in the film


def spread(n, seed=1):
    """n points, each far from the ones before it, so the first k of them fill the room evenly for every k."""
    g, found = np.random.default_rng(seed), [SIZE / 2]
    while len(found) < n:
        tries = g.uniform(0.15, SIZE - 0.15, (24, 3))
        found.append(tries[np.linalg.norm(tries[:, None] - np.array(found)[None], axis=2).min(1).argmax()])
    return np.array(found)


HOME, PHASE = spread(320), np.random.default_rng(2).uniform(0, 2 * np.pi, (2, 320, 3))


class Room3D:
    """One room at the place (x, y) of the canvas. flow: small or large."""

    def __init__(self, sky, x, y, flow):
        def read(name):
            return np.asarray(Image.open(PICTURES / f"{name}.jpg").resize((WIDE, HIGH), Image.LANCZOS), float).clip(0, 255) / 255
        self.pictures = {(k, level): read(f"{flow}_{k}_{level}") for k in range(5) for level in ("low", "high")}
        self.corner = np.array([x, y])
        self.image = sky.imshow(self.pictures[0, "low"], extent=(x, x + WIDE, y, y + HIGH), interpolation="nearest", zorder=1)
        self.dots = sky.scatter([], [], s=11, color=DOT, lw=0, zorder=3)

    def show(self, level, number, time):
        """level in ppm, number of people from 0 to 4, time in seconds of film."""
        k = int(min(number, 3.999))
        share = np.clip((level - 443) / (1000 - 443), 0, 1)       # the air that leaves has the level of the room
        two = [(1 - share) * self.pictures[j, "low"] + share * self.pictures[j, "high"] for j in (k, k + 1)]
        picture = two[0] + (two[1] - two[0]) * (number - k)
        tint = 1 - np.exp(-0.022 * level / 1190 * VIEW["inside"].astype(float))[..., None]
        self.image.set_data(np.clip(picture * (1 - tint) + DOT * tint, 0, 1))
        # the dots drift slowly, and the furniture hides those behind it
        p = HOME + 0.22 * np.sin(0.9 * time * (0.7 + PHASE[1] / 10) + PHASE[0])
        p = np.clip(p[:round(level * PER_PPM)], 0.06, SIZE - 0.06) - VIEW["O"]
        u = VIEW["F"] * np.stack([p @ VIEW["X"], p @ VIEW["Y"]], 1) / (p @ VIEW["Z"])[:, None] - VIEW["shift"]
        px = u * WIDE + np.array([WIDE, HIGH]) / 2
        column, row = np.clip(px[:, 0].astype(int), 0, WIDE - 1), np.clip(HIGH - 1 - px[:, 1].astype(int), 0, HIGH - 1)
        seen = np.linalg.norm(p, axis=1) < VIEW["distance"][round(number), row, column] + 0.02
        self.dots.set_offsets(px[seen] + self.corner)
