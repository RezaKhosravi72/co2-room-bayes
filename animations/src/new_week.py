"""The second animation: one weekend of the new week, in the room and in the model. It uses the saved draws.

python new_week.py                 writes new_week.mp4 and new_week.gif (needs ffmpeg)
python new_week.py frame 40        writes one frame only, 40 hours after the start, to frame.png
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "report_sources" / "figures" / "src"))
from rooms import run  # noqa: E402
from style import INK, MEASURED, MODEL, PEOPLE, SOFT, plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

START, END = pd.Timestamp("2015-02-13 07:00"), pd.Timestamp("2015-02-16 08:30")     # Friday morning to Monday morning
SECONDS, HOLD_FIRST, HOLD_LAST, FPS = 17, 1.0, 5.0, 24
LEVEL_COLOUR = LinearSegmentedColormap.from_list("level", ["#fbf7f6", "#f0d9d6", "#d08c8d", "#8c2341"])

# --- the readings of these days, and the median of the prediction (it uses the times, the labels and the first reading of the week)
r = run("co2_room")
part = r.test_df["time"].between(START, END).values
clock, measured, inside = r.test_df["time"][part], r.test_df["co2"].values[part], r.test_df["occ"].values[part]
model = r.mid[part]
hour = (clock - START).dt.total_seconds().values / 3600
print(f"empty from {clock[inside > 0].iloc[-1]:%A %H:%M}: measured {measured[inside > 0][-1]:.0f} ppm there, lowest "
      f"{measured[hour > 12].min():.0f}, highest {measured[hour > 12].max():.0f} ppm; the model ends at {model[-1]:.0f} ppm")


def at(values, h):
    return float(np.interp(h, hour, values))


# --- the picture: 1280 x 720, with one free canvas for the rooms and one chart
fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor="white")
sky = fig.add_axes([0, 0, 1, 1])
sky.set(xlim=(0, 1280), ylim=(0, 720))
sky.axis("off")
chart = fig.add_axes([0.545, 0.30, 0.405, 0.50])
below = fig.add_axes([0.545, 0.155, 0.405, 0.085], sharex=chart)

sky.text(60, 662, "A weekend with nobody in the office", fontsize=25, weight="bold", va="center")
time_text = sky.text(1216, 662, "", fontsize=25, weight="bold", ha="right", va="center", color=SOFT)


def arrow(x0, x1, y, width, **look):
    """A flat arrow. Its width is proportional to the air flow."""
    head = 26 + 0.55 * width
    half, wide = width / 2, width / 2 + 11
    shape = [(x0, y - half), (x1 - head, y - half), (x1 - head, y - wide), (x1, y), (x1 - head, y + wide), (x1 - head, y + half), (x0, y + half)]
    return sky.add_patch(Polygon(shape, closed=True, joinstyle="round", **look))


class Room:
    """One room: its air, its walls with two openings, two people, and the air that comes in and goes out."""
    left, right, height, gap = 180, 500, 176, 74

    def __init__(self, floor, name, colour, words, incoming):
        self.level_text = sky.text(self.right, floor + self.height + 21, "", fontsize=16, weight="bold", ha="right", va="center")
        sky.text(self.left, floor + self.height + 21, name, fontsize=15, weight="bold", va="center", color=colour)
        self.air = sky.add_patch(Rectangle((self.left, floor), self.right - self.left, self.height, lw=0))
        top, low = floor + self.height, floor + 78
        for x in (self.left, self.right):
            sky.plot([x, x], [floor, low], color=INK, lw=5, solid_capstyle="butt")
            sky.plot([x, x], [low + self.gap, top], color=INK, lw=5, solid_capstyle="butt")
        for y in (floor, top):
            sky.plot([self.left - 3.4, self.right + 3.4], [y, y], color=INK, lw=5, solid_capstyle="butt")
        middle = low + self.gap / 2
        arrow(62, 232, middle, 14, facecolor="#a9c6e6", edgecolor=MODEL, lw=1.2, zorder=4)
        self.out = arrow(448, 618, middle, 14, edgecolor=INK, lw=1.2, zorder=4)
        sky.text(147, middle + 27, incoming, fontsize=12.5, ha="right", va="center", color=MODEL)
        sky.text(self.left - 3, floor - 24, words, fontsize=12.5, va="center", color=SOFT)
        self.people = []
        for x in (314, 366):
            body = FancyBboxPatch((x - 15, floor + 8), 30, 42, boxstyle="round,pad=0,rounding_size=12", facecolor=PEOPLE, edgecolor="white", lw=1.2, zorder=3)
            head = Circle((x, floor + 66), 12.5, facecolor=PEOPLE, edgecolor="white", lw=1.2, zorder=3)
            self.people += [sky.add_patch(body), sky.add_patch(head)]

    def show(self, level, somebody):
        colour = LEVEL_COLOUR((level - 430) / (1250 - 430))
        self.air.set_facecolor(colour)
        self.out.set_facecolor(colour)
        self.level_text.set_text(f"{round(level, -1):.0f} ppm")
        for piece in self.people:
            piece.set_alpha(1.0 if somebody else 0.0)


rooms = [Room(400, "as measured", SOFT, "the level of the incoming air was not measured", "level: ?"),
         Room(110, "in the model", MODEL, "the incoming air always has the same level", f"{np.median(r.post['c_out']):.0f} ppm")]

chart.set(xlim=(0, hour[-1] + 0.5), ylim=(330, 1290), yticks=[400, 600, 800, 1000, 1200])
chart.tick_params(labelsize=13, length=0, bottom=False, labelbottom=False)
chart.spines["bottom"].set_visible(False)
chart.set_title("CO$_2$ in the room (ppm)", fontsize=14, color=SOFT, weight="normal", pad=12)
lines = [chart.plot([], [], color=c, lw=3.4)[0] for c in (MEASURED, MODEL)]
ends = [chart.plot([], [], "o", color=c, ms=8, zorder=5)[0] for c in (MEASURED, MODEL)]
midnights = [17, 41, 65]                                        # hours after the start
for h in midnights:
    chart.axvline(h, color="#d9dde3", lw=1.1, zorder=0)
below.set(ylim=(0, 1.15), yticks=[], xticks=[8.5, 29, 53, 69.5])
below.set_xticklabels(["Friday", "Saturday", "Sunday", "Mon."], fontsize=13)
below.tick_params(length=0, pad=7)
below.spines["left"].set_visible(False)
below.text(-1.6, 0.42, "people", fontsize=13, color=SOFT, ha="right", va="center")
message = sky.text(698, 42, "", fontsize=15.5, weight="bold", color=MODEL, va="center")
area = None


def draw(h, last=False):
    """The picture at one hour after the start."""
    global area
    now = START + pd.Timedelta(hours=h)
    time_text.set_text(f"{now:%A}, {now:%H}:{now.minute // 10 * 10:02d}")
    seen, somebody = hour <= h, inside[np.searchsorted(hour, h, side="right") - 1] > 0
    for line, end, room, values in zip(lines, ends, rooms, (measured, model)):
        line.set_data(np.append(hour[seen], h), np.append(values[seen], at(values, h)))
        end.set_data([h], [at(values, h)])
        room.show(at(values, h), somebody)
    if area is not None:
        area.remove()
    area = below.fill_between(hour[seen], inside[seen], step="post", color=PEOPLE, lw=0)
    message.set_text("The empty room fills. The model can only fall." if last else "")


if __name__ == "__main__":
    if sys.argv[1:2] == ["frame"]:
        draw(float(sys.argv[2]), last=float(sys.argv[2]) >= hour[-1])
        fig.savefig("frame.png")
        sys.exit()
    hours = np.linspace(0, hour[-1], SECONDS * FPS)
    with tempfile.TemporaryDirectory() as folder:
        for k, h in enumerate(hours):
            draw(h, last=k == len(hours) - 1)
            fig.savefig(f"{folder}/{k:04d}.png")
        hold = f"tpad=start_mode=clone:start_duration={HOLD_FIRST}:stop_mode=clone:stop_duration={HOLD_LAST}"
        source = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{folder}/%04d.png"]
        out = HERE.parent / "new_week"
        subprocess.run([*source, "-vf", hold, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        "-map_metadata", "-1", f"{out}.mp4"], check=True)
        small = f"{hold},fps=12,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=none"
        subprocess.run([*source, "-vf", small, "-loop", "0", f"{out}.gif"], check=True)
    print("new_week.mp4 and new_week.gif")
