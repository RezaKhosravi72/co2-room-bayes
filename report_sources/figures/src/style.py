"""The common look of all figures: colours, fonts, and a few helpers."""
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np

FIGURES = Path(__file__).resolve().parents[1]
WIDE, HALF = 6.95, 3.33                                         # inches: the width of the page, and of one column

# one colour for one thing, in every figure
INK, SOFT = "#1f2a37", "#5d6875"                                # text, and secondary text
MEASURED = "#7b8490"
MODEL = "#1f5fa8"                                               # the model, and the replay with more air
ONE_RATE = "#d9822b"                                            # the model with one rate for all days
LIMIT = "#8c2341"                                               # the 1000 ppm limit, and what misses
PEOPLE = "#edc65a"
PANEL = "#eaf0f7"

plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 8, "mathtext.fontset": "stix",
    "text.color": INK, "axes.labelcolor": SOFT, "axes.edgecolor": "#aab2bc", "axes.linewidth": 0.7,
    "xtick.color": SOFT, "ytick.color": SOFT, "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.major.width": 0.7, "ytick.major.width": 0.7,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 7,
    "legend.frameon": False, "legend.fontsize": 7.5, "legend.handlelength": 1.6,
    "lines.linewidth": 1.4, "lines.solid_capstyle": "round", "pdf.fonttype": 42})


def save(fig, name):
    """Save a figure as PNG, and as PDF for the reports."""
    (FIGURES / "pdf").mkdir(exist_ok=True)
    fig.savefig(FIGURES / f"{name}.png", dpi=220, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    fig.savefig(FIGURES / "pdf" / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02,
                metadata={"CreationDate": None, "Creator": None, "Producer": None})
    plt.close(fig)
    print("  ", name)


def with_strip(width, height, columns=1, strip=0.09, **grid):
    """Panels with a thin strip below each of them, for the people. Returns the figure and the axes (2, columns)."""
    fig, axes = plt.subplots(2, columns, figsize=(width, height), sharex="col", squeeze=False,
                             gridspec_kw={"height_ratios": [1, strip], "hspace": 0.06, **grid})
    for ax in axes[0]:
        ax.tick_params(bottom=False, labelbottom=False)
        ax.spines["bottom"].set_visible(False)
    for ax in axes[1]:
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
    return fig, axes


def people(ax, df, label=None, most=None):
    """The strip: filled while people are present. With a head count, the height is the number of people."""
    most = most or max(1, df["occ"].max())
    for _, part in df.groupby("segment"):
        ax.fill_between(part["time"], part["occ"], step="post", color=PEOPLE, lw=0)
    ax.set_ylim(0, 1.08 * most)
    if label:
        ax.set_ylabel(label, rotation=0, ha="right", va="center", labelpad=6, fontsize=7.5)


def line(ax, df, values, **look):
    """A line that stops at each gap in the record."""
    ax.plot(df["time"], np.where(df["segment"].diff() > 0, np.nan, values), **look)


def band(ax, df, low, high, colour, **look):
    for _, part in df.groupby("segment"):
        i = part.index
        ax.fill_between(part["time"], low[i], high[i], color=colour, lw=0, **{"alpha": 0.18, **look})


def dates(ax, every=1, form="%-d %b"):
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=every))
    ax.xaxis.set_major_formatter(mdates.DateFormatter(form))


def clock(ax, hours):
    ax.xaxis.set_major_locator(mdates.HourLocator(byhour=hours))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))


def limit(ax, x, text="1000 ppm", **where):
    ax.axhline(1000, color=LIMIT, lw=1, ls=(0, (1, 2)))
    ax.text(x, 1000, text, color=LIMIT, fontsize=7, **{"ha": "left", "va": "bottom", **where})


def changes(rows, answer, span, name, xlabel, extra=None):
    """One row for each changed assumption: its name, and below it how far the answer moves."""
    fig, ax = plt.subplots(figsize=(HALF, 0.33 * len(rows) + 0.4))
    fig.subplots_adjust(left=0.45, right=0.99)
    ax.axvline(answer, color=LIMIT, lw=1)
    for i, (text, value) in enumerate(rows):
        colour, left = LIMIT if i == 0 else MODEL, value < answer
        gap = 0.04 * (span[1] - span[0])
        ax.plot([answer, value], [-i, -i], color=colour, lw=1.8, alpha=0.5)
        ax.plot(value, -i, "o", color=colour, ms=6, mec="white", mew=0.8)
        ax.text(value + (-gap if left else gap), -i, f"{value:.2f}", ha="right" if left else "left", va="center", weight="bold", fontsize=8)
        ax.text(span[0] - 0.02 * (span[1] - span[0]), -i, textwrap.fill(text, 27), ha="right", va="center", fontsize=7.5, color=INK, linespacing=1.05)
        if extra:
            ax.text(span[1], -i, extra[i], ha="right", va="center", fontsize=7.5, color=SOFT)
    ax.set(xlim=span, ylim=(-len(rows) + 0.4, 0.6), yticks=[], xlabel=xlabel)
    ax.spines["left"].set_visible(False)
    save(fig, name)
