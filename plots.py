"""The figures of co2_room.py. Each function draws one figure and saves it.

The last two functions belong to the notebooks of the other rooms. They show a new file as it is.
"""
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

GREY, BLUE, ORANGE, RED = "#7a7a7a", "#1f5fa8", "#d9822b", "#b03030"
plt.rcParams.update({"font.size": 9, "legend.frameon": False,
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, file):
    fig.savefig(file, dpi=200, bbox_inches="tight")


def with_gaps(df, values):
    """Blank the first value of each segment, so that no line runs across a gap."""
    return np.where(df["segment"].diff() > 0, np.nan, values)


def time_axis(ax, df):
    """The dates on the x-axis, and dark bars at the bottom while people are in the room."""
    bottom, top = ax.get_ylim()
    height = 0.04 * (top - bottom)
    goes_on = df["segment"] == df["segment"].shift(-1)          # False at the end of a segment
    ax.fill_between(df["time"], bottom - height, bottom, where=(df["occ"] > 0) & goes_on,
                    step="post", color="0.2", lw=0, label="occupied")
    ax.set_ylim(bottom - height, top)
    ax.set_xlim(df["time"].iloc[0], df["time"].iloc[-1])
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.set_ylabel("CO$_2$ (ppm)")
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0))


def data(df, file):
    """The readings, the spikes and the occupancy."""
    fig, ax = plt.subplots(figsize=(9, 2.6))
    ax.plot(df["time"], with_gaps(df, df["co2"]), color=GREY, lw=0.9, label="measured")
    spikes = df[df["spike"]]
    ax.plot(spikes["time"], spikes["co2"], "x", color=RED, ms=5, label=f"{len(spikes)} spikes")
    time_axis(ax, df)
    save(fig, file)


def week(df, band, file, flat=None):
    """The readings, and the model with its band."""
    low, mid, high = (with_gaps(df, line) for line in band)
    fig, ax = plt.subplots(figsize=(9, 2.6))
    ax.fill_between(df["time"], low, high, color=BLUE, alpha=0.2, lw=0)
    ax.plot(df["time"], with_gaps(df, df["co2"]), color=GREY, lw=0.9, label="measured")
    ax.plot(df["time"], mid, color=BLUE, lw=1.1, label="model, with its band")
    if flat:
        ax.axhline(flat, color=ORANGE, ls="--", lw=1, label="flat line: nobody comes")
    time_axis(ax, df)
    save(fig, file)


def days(post, names, file):
    """The rate and the source of each day, with their 90 % intervals."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 2.6))
    x = np.arange(len(names))
    for ax, key, label in [(axes[0], "lam", "rate (per hour)"),
                           (axes[1], "g", "source (ppm per hour)")]:
        low, mid, high = np.quantile(post[f"{key}_day"], [0.05, 0.5, 0.95], axis=0)    # each (J,)
        ax.errorbar(x, mid, yerr=[mid - low, high - mid], fmt="o", ms=4, capsize=3, color=BLUE)
        ax.axhline(np.median(post[key]), color=ORANGE, ls="--", lw=1, label="typical day")
        ax.set_xticks(x, pd.to_datetime(names).strftime("%d %b"), rotation=45)
        ax.set_ylabel(label)
        ax.set_ylim(0)
    axes[0].legend()
    save(fig, file)


def more_air(df, people, replay, answer, limit, file):
    """Left: the source of the day, in adults. Right: the day as measured, and with more air."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 2.8))
    half_hour = df["time"].iloc[:-1].dt.floor("30min")          # means of 30 minutes, less noise
    mean = df.iloc[:-1].assign(people=people).groupby(half_hour)["people"].mean()
    left.step(mean.index, mean, where="post", color=BLUE)
    left.set_ylabel("source (adults)")
    right.plot(df["time"], df["co2_clean"], color=GREY, label="measured")
    right.plot(df["time"], replay, color=BLUE, label=f"with {answer:.2f} more per hour")
    right.axhline(limit, color=RED, ls=":", lw=1)
    right.set_ylabel("CO$_2$ (ppm)")
    right.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    for ax in (left, right):
        ax.xaxis.set_major_locator(mdates.HourLocator(interval=4))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    save(fig, file)


def each_day(look, starts=0):
    """One panel for each day of a new file. look: a table with the columns time, co2 and people."""
    day = (look["time"] - pd.Timedelta(hours=starts)).dt.normalize()        # midnight of its day
    hour = (look["time"] - day).dt.total_seconds() / 3600
    names = day.unique()
    rows = int(np.ceil(len(names) / 4))
    fig, axes = plt.subplots(rows, 4, figsize=(9, 1.7 * rows), sharex=True, sharey=True,
                             squeeze=False, layout="constrained")
    for ax, name in zip(axes.flat, names):
        here = day == name
        people = ax.twinx()                                     # a second axis, for the people
        people.fill_between(hour[here], look["people"][here], step="post", color=ORANGE,
                            alpha=0.45, lw=0)
        people.set_ylim(0, 3 * look["people"].max())            # they fill the lower third
        people.set_yticks([])
        people.spines["right"].set_visible(False)
        ax.plot(hour[here], look["co2"][here], color=GREY, lw=1.1)
        ax.set_title(pd.Timestamp(name).strftime("%a %d %b"), fontsize=9)
    for ax in axes.flat[len(names):]:
        ax.set_visible(False)
    first, last = 3 * np.floor(hour.min() / 3), 3 * np.ceil(hour.max() / 3)
    ticks = np.arange(first, last + 1, 6)
    axes[0, 0].set_xlim(first, last)
    axes[0, 0].set_xticks(ticks, [f"{int(tick) % 24}:00" for tick in ticks])
    for ax in axes.flat[max(0, len(names) - 4):len(names)]:     # the lowest panel of each column
        ax.tick_params(labelbottom=True)
    fig.supylabel("CO$_2$ (ppm)", fontsize=9)


def columns(time, panels):
    """One panel for each column of a new file, over one day. panels: {label: values}."""
    fig, axes = plt.subplots(len(panels), 1, figsize=(9, 1.25 * len(panels)), sharex=True,
                             layout="constrained")
    for ax, (label, values) in zip(axes, panels.items()):
        if "people" in label:
            ax.fill_between(time, values, step="post", color=ORANGE, alpha=0.45, lw=0)
        else:
            ax.plot(time, values, color=GREY if "CO$_2$" in label else BLUE, lw=1)
        ax.set_title(label, loc="left", fontsize=9)
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    axes[-1].set_xlim(time.iloc[0], time.iloc[-1])
