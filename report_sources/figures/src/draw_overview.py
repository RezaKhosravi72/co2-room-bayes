"""The fit and the prediction of each data set, for the README files: all rooms in one figure, and one figure for each room.

Run: python draw_overview.py   (saved draws)
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from rooms import run
from style import INK, LIMIT, MEASURED, MODEL, PEOPLE, SOFT, WIDE, save

ROOMS = [("co2_room", "room_1_office", "1  Office", 2300),      # notebook, figure, title, highest level on the axis
         ("co2_swap", "room_2_office_swapped", "2  The same office, the two weeks swapped", 2300),
         ("co2_bedroom", "room_3_bedroom", "3  Bedroom", 2600),
         ("co2_count", "room_4_head_count", "4  Office with a head count", 1500),
         ("co2_lab", "room_5_laboratory", "5  Laboratory", 2300)]
BREAK = 6                                                       # a gap of more than 6 hours in a record is drawn as 6 hours


def draw(ax, room, top):
    """The measured level, the model with its band, and the people, in the order of the calendar."""
    parts = sorted([(room.fit_df, room.fit_band, "fitted"), (room.test_df, room.test_band, "predicted")],
                   key=lambda part: part[0]["time"].iloc[0])
    times = pd.concat([df["time"] for df, _, _ in parts], ignore_index=True)
    step = times.diff().dt.total_seconds().fillna(0).values / 3600
    hours = np.cumsum(np.minimum(step, BREAK))                  # the time axis without the long gaps
    most = max(1, *(df["occ"].max() for df, _, _ in parts))
    floor, start = -0.2 * top, 0

    for df, (low, middle, high), label in parts:
        x = hours[start:start + len(df)]
        gaps = np.flatnonzero(step[start:start + len(df)] > BREAK)
        for i in np.split(np.arange(len(df)), gaps[gaps > 0]):
            ax.fill_between(x[i], low[i], np.minimum(high[i], top), color=MODEL, alpha=0.18, lw=0)
            ax.plot(x[i], df["co2_clean"].values[i], color=MEASURED, lw=1.3)
            ax.plot(x[i], middle[i], color=MODEL, lw=1.1)
            ax.fill_between(x[i], floor, floor + 0.13 * top * df["occ"].values[i] / most, step="post", color=PEOPLE, lw=0)
        ax.text((x[0] + x[-1]) / 2, top, label, ha="center", va="bottom", fontsize=7.5, color=INK, weight="bold")
        if start:                                               # the border between the two parts
            ax.axvline((hours[start - 1] + hours[start]) / 2, color=INK, lw=0.8, ls=(0, (1, 1.5)), ymin=0.16)
        start += len(df)

    marks, last = [], -np.inf                                   # one mark for each day, where there is room for it
    for day, rows in pd.Series(hours).groupby(times.dt.date):
        if rows.iloc[0] - last >= hours[-1] / 16:
            last = rows.iloc[0]
            marks.append((last, pd.Timestamp(day).strftime("%-d %b")))
    ax.axhline(1000, color=LIMIT, lw=0.9, ls=(0, (1, 2)))
    ax.set(xlim=(0, hours[-1]), ylim=(floor, top), yticks=np.arange(500, top, 500))
    ax.set_xticks([x for x, _ in marks], [text for _, text in marks], fontsize=7)
    ax.set_ylabel("CO$_2$ (ppm)", fontsize=7.5)


def legend(fig, height):
    """One line at the top right."""
    for x, colour, width, text in [(0.52, MEASURED, 2, "measured"), (0.645, MODEL, 2, "model (90 % band)"), (0.83, PEOPLE, 5, "people")]:
        fig.add_artist(plt.Line2D([x, x + 0.018], [height, height], color=colour, lw=width, solid_capstyle="butt"))
        fig.text(x + 0.024, height, text, color=SOFT, fontsize=7.5, va="center")


rooms = [run(notebook) for notebook, _, _, _ in ROOMS]

fig, axes = plt.subplots(5, 1, figsize=(WIDE, 7.7), gridspec_kw={"hspace": 0.68})
for ax, room, (_, _, title, top) in zip(axes, rooms, ROOMS):
    draw(ax, room, top)
    ax.set_title(title, pad=13)
legend(fig, 0.912)
save(fig, "all_rooms")

for room, (_, name, _, top) in zip(rooms, ROOMS):
    fig, ax = plt.subplots(figsize=(WIDE, 1.9))
    draw(ax, room, top)
    legend(fig, 1.07)
    save(fig, name)
