"""The figures of the report on the three other rooms. Run: python figures/src/draw_rooms.py [names]   (saved draws)"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from rooms import REPO, run
from style import (HALF, INK, LIMIT, MEASURED, MODEL, ONE_RATE, PEOPLE, SOFT, WIDE, clock, dates, limit, people,
                   save, with_strip)

T = pd.Timestamp
office, count, by_day = run("co2_room"), run("co2_count"), run("co2_count", BY_DAY=True)
bed, lab = run("co2_bedroom"), run("co2_lab")


def four_rooms():
    """One day of each room, all with the same axis of 24 hours."""
    fig, axes = plt.subplots(2, 4, figsize=(WIDE, 1.9), sharex="col", gridspec_kw={"height_ratios": [1, 0.16], "hspace": 0.08, "wspace": 0.12})
    panels = [("office", office.fit_df, "2015-02-09 00:00"), ("office, head count", count.fit_df, "2017-12-22 00:00"),
              ("bedroom", bed.fit_df, "2023-01-30 12:00"), ("laboratory", lab.fit_df, "2025-10-16 00:00")]
    for k, (title, df, start) in enumerate(panels):
        ax, strip = axes[:, k]
        part = df[(df["time"] >= start) & (df["time"] <= T(start) + pd.Timedelta(hours=24))]
        ax.plot(part["time"], part["co2_clean"], color=MEASURED)
        ax.axhline(1000, color=LIMIT, lw=0.9, ls=(0, (1, 2)))
        ax.set(ylim=(300, 2350), xlim=(T(start), T(start) + pd.Timedelta(hours=24)), yticks=[500, 1000, 1500, 2000])
        ax.set_title(title)
        ax.tick_params(bottom=False)
        ax.spines["bottom"].set_visible(False)
        if k:
            ax.tick_params(labelleft=False)
        people(strip, part, most=4)
        strip.set_yticks([])
        strip.spines["left"].set_visible(False)
        clock(strip, [0, 6, 18] if title == "bedroom" else [6, 12, 18])
    axes[0, 0].set_ylabel("CO$_2$ (ppm)")
    axes[1, 0].set_ylabel("people", rotation=0, ha="right", va="center", labelpad=6, fontsize=7.5)
    for ax in axes[1]:
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%-H h"))
    save(fig, "rooms_one_day_each")


def count_data():
    """The head-count office: the record, with the two gaps cut out."""
    parts = [count.fit_df[count.fit_df["segment"] == s] for s in (0, 1)] + [count.test_df]
    hours = [(p["time"].iloc[-1] - p["time"].iloc[0]).total_seconds() for p in parts]
    fig, axes = plt.subplots(2, 3, figsize=(WIDE, 2.05), sharex="col", gridspec_kw={"width_ratios": hours, "height_ratios": [1, 0.18], "hspace": 0.06, "wspace": 0.06})
    for k, part in enumerate(parts):
        ax, strip = axes[:, k]
        ax.plot(part["time"], part["co2"], color=MODEL if k < 2 else INK, lw=1.2)
        ax.axhline(1000, color=LIMIT, lw=0.9, ls=(0, (1, 2)))
        ax.set(ylim=(300, 1350), xlim=(part["time"].iloc[0], part["time"].iloc[-1]), yticks=[400, 700, 1000, 1300])
        ax.tick_params(bottom=False, left=k == 0, labelleft=k == 0)
        ax.spines["bottom"].set_visible(False)
        ax.spines["left"].set_visible(k == 0)
        people(strip, part, most=3)
        strip.set_yticks([])
        strip.spines["left"].set_visible(False)
        dates(strip)
    axes[0, 0].set_title("fitted: 22 to 26 December 2017", color=MODEL)
    axes[0, 2].set_title("predicted: 10 January 2018", color=INK, loc="right")
    axes[0, 1].text(parts[1]["time"].iloc[len(parts[1]) // 2], 460, "nobody", ha="center", fontsize=7.5, color=SOFT)
    axes[0, 0].set_ylabel("CO$_2$ (ppm)")
    axes[1, 0].set_ylabel("people\n0 to 3", rotation=0, ha="right", va="center", labelpad=6, fontsize=7.5)
    save(fig, "count_data")


def count_empty_days():
    """Left and middle: an empty day does not depend on the rate. Right: the rates that the fit gives to each day."""
    c, g = np.median(count.post["c_out"]), np.median(count.post["g"])
    fig = plt.figure(figsize=(WIDE, 2.1))
    grid = fig.add_gridspec(1, 3, width_ratios=[1, 0.8, 1.6], wspace=0.42)
    a = fig.add_subplot(grid[0])
    b = fig.add_subplot(grid[1], sharey=a)
    d = fig.add_subplot(grid[2])
    dt = np.full(720, 1 / 60)
    hour = 9 + np.arange(721) / 60
    present = (hour[:-1] < 15).astype(float)
    for rate, colour, style in [(0.1, ONE_RATE, "-"), (0.66, MODEL, "-"), (2.0, INK, "-")]:
        for ax, n in [(a, 2 * present), (b, 0 * present)]:
            curve = count.simulate(c, dt, np.array([rate]), np.array([c]), g * n[None])[0]
            ax.plot(hour, curve, color=colour, ls=style, lw={0.1: 4, 0.66: 2.2, 2.0: 0.9}[rate] if ax is b else 1.4)
        a.text(*{0.1: (15.4, 1800), 0.66: (16.0, 690), 2.0: (10, 375)}[rate], f"{rate:g} per hour", color=colour, fontsize=7)
    a.set(xlim=(9, 21), ylim=(250, 2050), xticks=[9, 15, 21], xlabel="hour of the day", ylabel="CO$_2$ (ppm)", title="Two people until 15 h")
    b.set(xlim=(9, 21), xticks=[9, 15, 21], xlabel="hour of the day", title="Nobody")
    b.tick_params(labelleft=False)
    b.text(15, 480, "all three rates\non one line", ha="center", fontsize=7.5, color=SOFT, linespacing=1.15)
    low, mid, high = np.quantile(by_day.post["lam_day"], [0.05, 0.5, 0.95], axis=0)
    for j in range(5):
        colour = MODEL if j < 2 else MEASURED
        d.plot([j, j], [low[j], high[j]], color=colour, lw=2.6, alpha=0.5)
        d.plot(j, mid[j], "o", color=colour, ms=5.5, mec="white", mew=0.7)
    typical = np.median(by_day.post["lam"])
    d.axhline(typical, color=LIMIT, lw=1, ls="--")
    d.text(4.45, typical * 1.15, f"typical rate {typical:.2f}", color=LIMIT, ha="right", fontsize=7.5)
    d.set_yscale("log")
    d.set_yticks([0.001, 0.01, 0.1, 1], ["0.001", "0.01", "0.1", "1"])
    d.minorticks_off()
    d.set_xticks(range(5), ["22 Dec", "23", "24", "25", "26"])
    d.set(ylim=(1.2e-4, 9), xlim=(-0.5, 4.5), ylabel="rate (per hour)", title="A rate for each day")
    d.text(0.5, 1.4, "people", color=MODEL, ha="center", fontsize=7.5)
    d.text(3, 1.4, "empty", color=SOFT, ha="center", fontsize=7.5)
    save(fig, "count_empty_days")


def count_fit():
    """The two fitted days with people."""
    fig, axes = with_strip(WIDE, 2.1, strip=0.16)
    ax, strip = axes[:, 0]
    df = count.fit_df[count.fit_df["time"] < "2017-12-24 06:00"]
    i = df.index
    ax.fill_between(df["time"], count.fit_band[0][i], count.fit_band[2][i], color=MODEL, alpha=0.18, lw=0)
    ax.plot(df["time"], df["co2_clean"], color=MEASURED, lw=1.7, label="measured")
    ax.plot(df["time"], count.fit_band[1][i], color=MODEL, label="model, one rate for all days (90 % band)")
    ax.set(ylim=(300, 1450), xlim=(df["time"].iloc[0], df["time"].iloc[-1]), ylabel="CO$_2$ (ppm)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    people(strip, df, "people\n0 to 3")
    strip.xaxis.set_major_locator(plt.matplotlib.dates.HourLocator(byhour=[0, 12]))
    strip.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%-d %b, %-H h"))
    save(fig, "count_fit")


def count_evenings():
    """The logarithm of the excess on the two evenings."""
    fig, axes = plt.subplots(1, 2, figsize=(WIDE * 0.8, 1.9), sharey=True, gridspec_kw={"wspace": 0.08})
    for ax, day in zip(axes, ["2017-12-22", "2017-12-23"]):
        part = count.fit_df[count.fit_df["day"] == day]
        last = part["hours"].values[np.flatnonzero(part["occ"])[-1]]
        part = part[part["hours"] >= last + 10 / 60]
        excess = part["co2_clean"].values - part["co2_clean"].min()
        n = np.argmax(excess <= 80)
        t, log = part["hours"].values[:n] - last, np.log(excess[:n])
        slope, start = np.polyfit(t, log, 1)
        ax.plot(t[::3], log[::3], ".", color=MEASURED, ms=3)
        ax.plot(t, start + slope * t, color=LIMIT, lw=1.2)
        ax.plot(t, log[0] + 0.05 - np.median(count.post["lam"]) * (t - t[0]), color=MODEL, lw=1.2, ls="--")
        ax.text(0.04, 0.08, f"evening: {-slope:.2f} per hour", transform=ax.transAxes, color=LIMIT, fontsize=7.5)
        ax.text(0.97, 0.9, "fit: 0.66 per hour", transform=ax.transAxes, color=MODEL, fontsize=7.5, ha="right")
        ax.set(xlabel="hours after the people left", title=f"{int(day[-2:])} December", xlim=(0, 3.05), ylim=(4.2, 7.1))
    axes[0].set_ylabel(r"$\ln$ of the excess")
    save(fig, "count_evenings")


def count_prediction():
    """The predicted days with both versions of the model, and the end of the night enlarged."""
    fig = plt.figure(figsize=(WIDE, 2.1))
    grid = fig.add_gridspec(2, 3, height_ratios=[1, 0.13], hspace=0.06, wspace=0.34, width_ratios=[1.2, 1.2, 1])
    df = count.test_df
    for k, (room, colour, title) in enumerate([(count, MODEL, "One rate for all days"), (by_day, ONE_RATE, "A rate for each day")]):
        ax, strip = fig.add_subplot(grid[0, k]), fig.add_subplot(grid[1, k])
        ax.fill_between(df["time"], room.test_band[0], room.test_band[2], color=colour, alpha=0.18, lw=0)
        ax.plot(df["time"], df["co2"], color=MEASURED, lw=1.7)
        ax.plot(df["time"], room.test_band[1], color=colour)
        ax.axhline(room.flat, color=INK, ls="--", lw=0.8)
        ax.set(ylim=(250, 1450), xlim=(df["time"].iloc[0], df["time"].iloc[-1]), xticks=[], title=title)
        ax.spines["bottom"].set_visible(False)
        people(strip, df, "people" if not k else None)
        strip.set(yticks=[], xlim=ax.get_xlim())
        strip.spines["left"].set_visible(False)
        clock(strip, [18, 0, 6])
        if not k:
            ax.set_ylabel("CO$_2$ (ppm)")
            ax.text(T("2018-01-10 20:20"), 700, "measured", color=SOFT, fontsize=7.5)
    zoom = fig.add_subplot(grid[:, 2])
    late = (df["time"] > "2018-01-11 02:00").values
    zoom.fill_between(df["time"][late], count.test_band[0][late], count.test_band[2][late], color=MODEL, alpha=0.18, lw=0)
    zoom.plot(df["time"][late], count.test_band[1][late], color=MODEL)
    zoom.plot(df["time"][late], df["co2"][late], color=MEASURED, lw=1.7)
    zoom.text(T("2018-01-11 02:20"), 363.4, "model, 90 % band", color=MODEL, fontsize=7.5)
    zoom.text(T("2018-01-11 02:20"), 345.8, "measured", color=SOFT, fontsize=7.5)
    zoom.set(ylim=(340, 366), xlim=(T("2018-01-11 02:00"), T("2018-01-11 09:00")), title="End of the night")
    clock(zoom, [2, 5, 8])
    save(fig, "count_prediction")


def count_more_air():
    """Left: 22 December as measured and with more air. Right: the recovered source against the head count."""
    fig, axes = with_strip(WIDE, 2.3, 2, strip=0.14, wspace=0.26, width_ratios=[1.35, 1])
    (left, right), (strip, unused) = axes
    df, times = count.day_df, count.day_df["time"]
    left.plot(times, count.measured, color=MEASURED, lw=1.8)
    left.plot(times, np.median(count.run_again(count.answer), axis=0), color=MODEL, lw=1.8)
    limit(left, T("2017-12-23 01:50"), ha="right")
    left.text(T("2017-12-22 20:40"), 1130, "as measured", color=SOFT, fontsize=8)
    left.text(T("2017-12-22 18:30"), 350, "with 34 m$^3$/h more", color=MODEL, fontsize=8, ha="center")
    left.set(ylim=(300, 1380), xlim=(times.iloc[0], T("2017-12-23 02:00")), ylabel="CO$_2$ (ppm)", title="22 December")
    people(strip, df, "people\n0 to 3")
    clock(strip, [12, 15, 18, 21, 0])
    unused.set_visible(False)
    box, low = right.get_position(), strip.get_position()
    right.set_position([box.x0, low.y0, box.width, box.y1 - low.y0])
    source, n = np.median(count.source, axis=0) / count.G_PER_PERSON, df["occ"].values[:-1]
    mean = [np.average(source[n == k], weights=count.dt[n == k]) for k in range(4)]
    right.plot([0, 3], [0, 3 * np.median(count.post["g"]) / count.G_PER_PERSON], color=INK, lw=0.9, ls="--")
    right.plot(range(4), mean, "o", color=MODEL, ms=7, mec="white", mew=0.8)
    for k, value in enumerate(mean):
        right.text(k, value + 0.17, f"{abs(value):.1f}", ha="center", fontsize=8, weight="bold")
    right.text(3.2, 0.95, "fitted source\nper person", fontsize=7.5, ha="right", va="top", linespacing=1.15)
    right.spines["bottom"].set_visible(True)
    right.tick_params(bottom=True, labelbottom=True)
    right.set(xlim=(-0.4, 3.3), ylim=(-0.3, 3.3), xticks=range(4), xlabel="people in the room (counted)", ylabel="recovered source (adults)", title="Does the source count people?")
    save(fig, "count_more_air")


def count_assumptions():
    """The answer for 22 December, when one or two assumptions are changed."""
    rows = [("the fit, 0.66 per hour", 0.40, 34), ("slowest hour, 0.50 per hour", 0.33, 28), ("mean of the evenings, 0.81 per hour", 0.45, 38),
            ("sensor 50 ppm too low: limit at 950 ppm", 0.51, 43), ("sensor, and mean of the evenings", 0.57, 48),
            ("sensor, and fastest hour, 1.32 per hour", 0.84, 70)]
    fig, ax = plt.subplots(figsize=(WIDE * 0.8, 1.7))
    ax.axvline(0.40, color=LIMIT, lw=1)
    for i, (name, value, flow) in enumerate(rows):
        colour = MODEL if i else LIMIT
        ax.plot([0.40, value], [-i, -i], color=colour, lw=1.6, alpha=0.5)
        ax.plot(value, -i, "o", color=colour, ms=6, mec="white", mew=0.8)
        ax.text(value + (0.014 if value >= 0.4 else -0.014), -i, f"{value:.2f}", va="center", ha="left" if value >= 0.4 else "right", weight="bold", fontsize=8)
        ax.text(1.03, -i, f"{flow} m$^3$/h", va="center", ha="right", fontsize=8, color=SOFT)
    ax.set_yticks([-i for i in range(len(rows))], [name for name, *_ in rows], fontsize=8, color=INK)
    ax.tick_params(left=False)
    ax.spines["left"].set_visible(False)
    ax.set(xticks=[0.3, 0.4, 0.5, 0.6, 0.7, 0.8], xlim=(0.26, 1.04), ylim=(-5.6, 0.6), xlabel=r"increase $\Delta\lambda$ for 22 December (per hour)")
    save(fig, "count_assumptions")


def bedroom():
    """Left: a day that starts at 06:00 cuts each night. Right: the source of each night, in adults."""
    fig = plt.figure(figsize=(WIDE, 2.5))
    grid = fig.add_gridspec(2, 2, width_ratios=[1.5, 1], hspace=0.62, wspace=0.26)
    df = bed.fit_df
    colours = [MODEL, ONE_RATE, "#8c2341", MEASURED]
    for k, start in enumerate([6, 12]):
        ax = fig.add_subplot(grid[k, 0])
        part = df[(df["time"] >= "2023-01-30 12:00") & (df["time"] <= "2023-02-01 12:00")]
        day = (part["time"] - pd.Timedelta(hours=start)).dt.date
        for j, name in enumerate(day.unique()):
            rows = np.flatnonzero(day == name)
            rows = np.append(rows, min(rows[-1] + 1, len(part) - 1))
            ax.plot(part["time"].values[rows], part["co2_clean"].values[rows], color=colours[j], lw=1.7)
            if j:
                ax.axvline(part["time"].values[rows[0]], color=INK, lw=0.7, ls=":")
        ax.set(ylim=(300, 2400), yticks=[500, 1500], xlim=(T("2023-01-30 12:00"), T("2023-02-01 12:00")), ylabel="CO$_2$ (ppm)",
               title="A day starts at 06:00: each night is cut" if start == 6 else "A day starts at 12:00: each night is whole")
        ax.xaxis.set_major_locator(plt.matplotlib.dates.HourLocator(byhour=[0, 12]))
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%-d %b, %-H h"))
        ax.tick_params(labelsize=7, labelbottom=k == 1)
    ax = fig.add_subplot(grid[:, 1])
    low, mid, high = np.quantile(bed.post["g_day"] / bed.G_PER_PERSON, [0.05, 0.5, 0.95], axis=0)
    for j in range(len(bed.days)):
        colour = LIMIT if j == 1 else MODEL
        ax.plot([j, j], [low[j], high[j]], color=colour, lw=2.6, alpha=0.5)
        ax.plot(j, mid[j], "o", color=colour, ms=5.5, mec="white", mew=0.7)
    ax.text(1.25, 4.45, "30 January:\nfour adults?", color=LIMIT, fontsize=7.5, va="center", linespacing=1.15)
    ax.set_xticks(range(6), ["29 Jan", "30", "31", "1 Feb", "2", "3"])
    ax.set(ylim=(0, 5.2), xlim=(-0.5, 5.5), ylabel="fitted source (seated adults)", xlabel="evening on which the night starts", title="Is the source plausible?")
    save(fig, "bedroom_nights")


def bedroom_prediction():
    """The bedroom: the fit, and the two predicted days."""
    fig, axes = with_strip(WIDE, 2.1)
    ax, strip = axes[:, 0]
    for df, limits, text in [(bed.fit_df, bed.fit_band, "fitted"), (bed.test_df, bed.test_band, "predicted")]:
        colour = MODEL
        ax.fill_between(df["time"], limits[0], limits[2], color=colour, alpha=0.18, lw=0)
        ax.plot(df["time"], df["co2_clean"], color=MEASURED, lw=1.6, label="measured" if text == "fitted" else None)
        ax.plot(df["time"], limits[1], color=colour, lw=1.2, label="model (90 % band)" if text == "fitted" else None)
        people(strip, df, "occupied")
        ax.text(df["time"].iloc[len(df) // 2], 3250, text, ha="center", va="top", fontsize=8, weight="bold")
    border = bed.test_df["time"].iloc[0]
    ax.axvline(border, color=INK, lw=0.7, ls=":")
    limit(ax, T("2023-01-31 13:00"))
    ax.set(ylim=(300, 3300), xlim=(bed.fit_df["time"].iloc[0], bed.test_df["time"].iloc[-1]), ylabel="CO$_2$ (ppm)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    dates(strip)
    save(fig, "bedroom_fit")


def laboratory():
    """16 October in the laboratory: the level, and the measured rate against the one rate of the model."""
    raw = pd.read_csv(REPO / "data" / "lab.csv", parse_dates=["time"])
    raw = raw[raw["time"].dt.strftime("%Y-%m-%d") == "2025-10-16"]
    rate = 3.6 * raw["Supply airflow (l/s)"].clip(lower=0) / 21.9
    fig = plt.figure(figsize=(WIDE, 2.7))
    grid = fig.add_gridspec(3, 2, width_ratios=[2.6, 1], height_ratios=[1, 1, 0.16], hspace=0.3, wspace=0.3)
    top, low, strip = (fig.add_subplot(grid[k, 0]) for k in range(3))
    df = lab.fit_df[lab.fit_df["day"] == "2025-10-16"]
    top.plot(df["time"], df["co2_clean"], color=MEASURED, lw=1.6)
    top.plot(df["time"], lab.fit_band[1][df.index], color=MODEL)
    top.text(T("2025-10-16 06:05"), 1560, "measured", color=SOFT, fontsize=7.5)
    top.text(T("2025-10-16 07:50"), 1570, "model", color=MODEL, fontsize=7.5)
    top.set(ylim=(350, 1800), ylabel="CO$_2$ (ppm)")
    low.plot(raw["time"], rate, color=MEASURED, lw=1.2)
    model_rate = np.median(lab.post["lam_day"][:, lab.days.index("2025-10-16")])
    low.axhline(model_rate, color=MODEL)
    low.text(T("2025-10-16 08:25"), 8.6, "measured air flow", color=SOFT, fontsize=7.5, va="center")
    low.text(T("2025-10-16 06:05"), model_rate + 0.75, f"model: {model_rate:.1f}", color=MODEL, fontsize=7.5)
    low.set(ylim=(0, 10), ylabel="rate (per hour)")
    people(strip, df, "people\n0 to 3")
    strip.set_yticks([])
    strip.spines["left"].set_visible(False)
    for ax in (top, low, strip):
        ax.set_xlim(T("2025-10-16 05:55"), T("2025-10-16 14:07"))
        clock(ax, [6, 8, 10, 12, 14])
        ax.tick_params(labelbottom=ax is strip)
    bars = fig.add_subplot(grid[:, 1])
    for i, (value, colour) in enumerate([(103, "#c5cbd3"), (60, MODEL)]):
        bars.bar(i, value, 0.62, color=colour)
        bars.text(i, value + 2, value, ha="center", weight="bold")
    bars.set_xticks([0, 1], ["one constant\nrate", "measured\nair flow"], fontsize=7.5)
    bars.set(ylim=(0, 120), yticks=[0, 50, 100], ylabel="mean distance (ppm)")
    bars.set_title("Predicted days", loc="left")
    save(fig, "laboratory")


ALL = [four_rooms, count_data, count_empty_days, count_fit, count_evenings, count_prediction, count_more_air,
       count_assumptions, bedroom, bedroom_prediction, laboratory]
if __name__ == "__main__":
    for draw in ALL:
        if not sys.argv[1:] or draw.__name__ in sys.argv[1:]:
            draw()
