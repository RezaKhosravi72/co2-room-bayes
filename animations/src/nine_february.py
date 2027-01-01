"""The animation: 9 February as it was, and the same day with more air. It uses the saved draws.

python nine_february.py                 writes nine_february.mp4 and nine_february.gif (needs ffmpeg)
python nine_february.py frame 14.5      writes one frame only, at 14:30, to frame.png
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "report_sources" / "figures" / "src"))
from room_3d import Room3D  # noqa: E402
from rooms import run  # noqa: E402
from style import INK, LIMIT, MEASURED, MODEL, PEOPLE, SOFT, plt  # noqa: E402

START, END = 8.8, 23.95                                         # hours of the day: people come at 08:45
SECONDS, HOLD_FIRST, HOLD_LAST, FPS = 17, 1.0, 5.0, 24
MORE = 1.32                                                     # the answer, in air changes per hour

# --- the two days, from the saved draws
r = run("co2_room")
clock = r.day_df["time"]
hour = (clock - clock.iloc[0].normalize()).dt.total_seconds().values / 3600
now, more = r.measured, np.median(r.run_again(MORE), axis=0)
adults = pd.Series(np.append(r.people, r.people[-1])).rolling(30, center=True, min_periods=1).mean().clip(lower=0).values
adults = np.where(adults < 0.25, 0, adults)                     # the empty evening scatters around zero


def at(values, h):
    return float(np.interp(h, hour, values))


# --- the picture: 1280 x 720, with one free canvas for the rooms and one chart
fig = plt.figure(figsize=(12.8, 7.2), dpi=100, facecolor="white")
sky = fig.add_axes([0, 0, 1, 1])
sky.set(xlim=(0, 1280), ylim=(0, 720))
sky.axis("off")
chart = fig.add_axes([0.545, 0.30, 0.405, 0.50])
below = fig.add_axes([0.545, 0.155, 0.405, 0.085], sharex=chart)

sky.text(60, 662, "The same people, with more fresh air", fontsize=25, weight="bold", va="center")
time_text = sky.text(1216, 662, "", fontsize=25, weight="bold", ha="right", va="center", color=SOFT)


class Room:
    """One room, with its name and its level."""

    def __init__(self, y, name, flow, colour):
        self.room = Room3D(sky, 40, y, flow)
        sky.text(118, y + 278, name, fontsize=15, weight="bold", va="center", color=colour)
        self.level_text = sky.text(512, y + 278, "", fontsize=16, weight="bold", ha="right", va="center")

    def show(self, level, number, time):
        self.room.show(level, number, time)
        self.level_text.set_text(f"{round(level, -1):.0f} ppm")
        self.level_text.set_color(LIMIT if level > 1000 else INK)


rooms = [Room(334, "as measured", "small", SOFT), Room(20, "with 96 m$^3$/h more", "large", MODEL)]
sky.set(xlim=(0, 1280), ylim=(0, 720), aspect="auto")

chart.axhline(1000, color=LIMIT, ls=(0, (1.5, 2)), lw=1.8)
chart.text(24, 1035, "1000 ppm", color=LIMIT, fontsize=13, ha="right")
chart.set(xlim=(8, 24), ylim=(330, 2150), yticks=[500, 1000, 1500, 2000])
chart.tick_params(labelsize=13, length=0, bottom=False, labelbottom=False)
chart.spines["bottom"].set_visible(False)
chart.set_title("CO$_2$ in the room (ppm)", fontsize=14, color=SOFT, weight="normal", pad=12)
lines = [chart.plot([], [], color=c, lw=3.4)[0] for c in (MEASURED, MODEL)]
ends = [chart.plot([], [], "o", color=c, ms=8, zorder=5)[0] for c in (MEASURED, MODEL)]
below.set(ylim=(0, 4.4), yticks=[], xticks=range(8, 25, 4))
below.set_xticklabels([f"{h % 24:02d}:00" for h in range(8, 25, 4)], fontsize=13)
below.tick_params(length=0, pad=7)
below.spines["left"].set_visible(False)
below.text(7.65, 1.6, "people", fontsize=13, color=SOFT, ha="right", va="center")
message = sky.text(698, 42, "", fontsize=15.5, weight="bold", color=MODEL, va="center")
area = None


def draw(h, last=False):
    """The picture at one hour of the day."""
    global area
    time_text.set_text(f"9 February, {int(h) % 24:02d}:{int(h % 1 * 60) // 5 * 5:02d}")
    seen = hour <= h
    for line, end, room, values in zip(lines, ends, rooms, (now, more)):
        line.set_data(np.append(hour[seen], h), np.append(values[seen], at(values, h)))
        end.set_data([h], [at(values, h)])
        room.show(at(values, h), at(adults, h), SECONDS * (h - START) / (END - START))
    if area is not None:
        area.remove()
    area = below.fill_between(np.append(hour[seen], h), np.append(adults[seen], at(adults, h)), color=PEOPLE, lw=0)
    message.set_text("With 96 m$^3$/h more, the day stays below 1000 ppm." if last else "")


if __name__ == "__main__":
    if sys.argv[1:2] == ["frame"]:
        draw(float(sys.argv[2]), last=float(sys.argv[2]) >= END)
        fig.savefig("frame.png")
        sys.exit()
    hours = np.linspace(START, END, SECONDS * FPS)
    with tempfile.TemporaryDirectory() as folder:
        for k, h in enumerate(hours):
            draw(h, last=k == len(hours) - 1)
            fig.savefig(f"{folder}/{k:04d}.png")
        hold = f"tpad=start_mode=clone:start_duration={HOLD_FIRST}:stop_mode=clone:stop_duration={HOLD_LAST}"
        source = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{folder}/%04d.png"]
        out = HERE.parent / "nine_february"
        subprocess.run([*source, "-vf", hold, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        "-map_metadata", "-1", f"{out}.mp4"], check=True)
        small = f"{hold},fps=12,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=none"
        subprocess.run([*source, "-vf", small, "-loop", "0", f"{out}.gif"], check=True)
    print("nine_february.mp4 and nine_february.gif")
