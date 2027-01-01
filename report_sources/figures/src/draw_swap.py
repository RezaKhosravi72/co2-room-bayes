"""The figures of the report on the swapped weeks. Run: python figures/src/draw_swap.py   (saved draws)"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from rooms import run
from style import (HALF, INK, LIMIT, MEASURED, MODEL, ONE_RATE, SOFT, WIDE, band, clock, dates, limit, line, people, save,
                   with_strip)

T = pd.Timestamp
office, swap = run("co2_room"), run("co2_swap")                 # fitted: the first week, and the later week
first, later = office.fit_df, swap.fit_df
IN_FIRST, IN_LATER = np.median(office.post["c_out"]), np.median(swap.post["c_out"])
DAY, ADULT, VOLUME = "2015-02-17", swap.G_PER_PERSON, swap.ROOM_VOLUME_M3
MORE = np.arange(1001) / 100                                    # the increases to try: 0.00 to 10.00 per hour


def source_in_adults(rate, c_in):
    """The recovered source of 17 February for one rate, and its mean over the occupied hours in seated adults."""
    source = swap.recover_source(swap.measured, swap.dt, np.array([rate]), np.array([c_in]))
    inside = swap.day_df["occ"].values[:-1] > 0
    return source, source[0, inside].mean() / ADULT


def need(rate, c_in):
    """The smallest increase that keeps 17 February below 1000 ppm, for one rate and one level of the incoming air."""
    n = len(MORE)
    source = np.repeat(source_in_adults(rate, c_in)[0], n, axis=0)
    highest = swap.simulate(swap.measured[0], swap.dt, rate + MORE, np.full(n, c_in), source).max(axis=1)
    return MORE[highest < 1000][0]


def rate_for(adults, c_in):
    """The rate at which the source is this number of adults. The source is a straight line in the rate."""
    at_0, at_1 = source_in_adults(1e-6, c_in)[1], source_in_adults(1.0, c_in)[1]
    return (adults - at_0) / (at_1 - at_0)


def weeks():
    """Both weeks, and the level of the incoming air that the model learns from each."""
    fig, axes = with_strip(WIDE, 2.2, 2, wspace=0.08, width_ratios=[7.8, 6.8])
    panels = [(first, IN_FIRST, MODEL, "First week, 2 to 10 February"), (later, IN_LATER, ONE_RATE, "Later week, 11 to 18 February")]
    for k, (df, level, colour, title) in enumerate(panels):
        ax, strip = axes[:, k]
        line(ax, df, df["co2_clean"], color=MEASURED, lw=1.2)
        ax.axhline(level, color=colour, lw=1.5, ls="--")
        ax.set(ylim=(350, 2100), xlim=(df["time"].iloc[0], df["time"].iloc[-1]), title=title)
        ax.text(T(["2015-02-07 22:00", "2015-02-14 19:00"][k]), level + 55, f"{level:.0f} ppm", color=colour, fontsize=8, weight="bold", ha="center")
        people(strip, df, None if k else "occupied")
        dates(strip, every=2)
    axes[0, 0].set_ylabel("CO$_2$ (ppm)")
    axes[0, 1].tick_params(labelleft=False)
    save(fig, "swap_weeks")


def nights():
    """The empty room at night."""
    fig, ax = plt.subplots(figsize=(HALF, 1.95))
    for df, colour, name, x, y in [(first, MODEL, "first week", 6, 320), (later, ONE_RATE, "later week", 13.2, 700)]:
        night = df["time"].dt.hour.between(2, 4)
        level = df["co2"][night].groupby(df["time"][night].dt.day).median()
        ax.plot(level.index, level, "o", color=colour, ms=5.5, mec="white", mew=0.7)
        ax.text(x, y, name, color=colour, fontsize=8, ha="center", weight="bold")
    ax.axhline(IN_FIRST, color=MODEL, lw=1, ls="--")
    ax.set(ylim=(250, 1450), xlim=(2, 19), xticks=[3, 6, 9, 12, 15, 18], xlabel="night, February", ylabel="CO$_2$ (ppm)")
    save(fig, "swap_nights")


def rates():
    """The rate of each day in the two fits."""
    fig, ax = plt.subplots(figsize=(HALF, 2.1))
    for room, colour, start in [(office, MODEL, 0), (swap, ONE_RATE, 10)]:
        low, mid, high = np.quantile(room.post["lam_day"], [0.05, 0.5, 0.95], axis=0)
        for j in range(len(mid)):
            ax.plot([start + j] * 2, [low[j], high[j]], color=colour, lw=2.4, alpha=0.45)
            ax.plot(start + j, mid[j], "o", color=colour, ms=5, mec="white", mew=0.7)
    ax.set_yscale("log")
    ax.set_yticks([0.01, 0.1, 1, 10], ["0.01", "0.1", "1", "10"])
    ax.minorticks_off()
    ax.set_xticks([0, 4, 8, 10, 14, 17], ["2", "6", "10", "11", "15", "18"])
    ax.set(ylim=(0.0012, 60), xlim=(-0.8, 17.8), xlabel="day, February", ylabel="rate (per hour)")
    ax.text(4, 6, "first week", color=MODEL, fontsize=8, ha="center", weight="bold")
    ax.text(12.2, 0.0045, "later week", color=ONE_RATE, fontsize=8, ha="center", weight="bold")
    save(fig, "swap_rates")


def prediction():
    """The first week, predicted from the later one."""
    fig, axes = with_strip(WIDE, 2.45)
    ax, strip = axes[:, 0]
    test = swap.test_df
    band(ax, test, swap.test_band[0], swap.test_band[2], ONE_RATE)
    line(ax, test, test["co2_clean"], color=MEASURED, lw=1.3, label="measured")
    line(ax, test, swap.test_band[1], color=ONE_RATE, lw=1.2, label="prediction (90 % band)")
    ax.axhline(IN_LATER, color=INK, ls="--", lw=0.9, label="flat line: nobody comes")
    ax.set(ylim=(0, 3400), xlim=(test["time"].iloc[0], test["time"].iloc[-1]), ylabel="CO$_2$ (ppm)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, columnspacing=1.3)
    people(strip, test, "occupied")
    dates(strip)
    save(fig, "swap_prediction")


def scores():
    """The share of good predictions."""
    fig, ax = plt.subplots(figsize=(HALF, 1.6))
    for i, name in enumerate(["all", "occupied", "empty"]):
        model, flat = (round(100 * share) for share in swap.good[name][:2])
        for shift, value, colour in [(-0.19, model, ONE_RATE), (0.19, flat, "#c5cbd3")]:
            ax.bar(i + shift, value, 0.35, color=colour)
            ax.text(i + shift, value + 2, value, ha="center", fontsize=8)
    ax.set_xticks(range(3), ["all minutes", "occupied", "empty"], fontsize=8, color=INK)
    ax.set(ylim=(0, 90), yticks=[0, 25, 50, 75], ylabel="within 25 % (%)")
    ax.text(-0.36, 78, "model", color=ONE_RATE, fontsize=8, weight="bold")
    ax.text(-0.36, 66, "flat line", color=SOFT, fontsize=8, weight="bold")
    save(fig, "swap_scores")


def replay():
    """17 February, measured and with the answer of the code."""
    fig, axes = with_strip(HALF, 2.2)
    ax, strip = axes[:, 0]
    whole = later[later["day"] == DAY]
    ax.plot(whole["time"], whole["co2_clean"], color=MEASURED, lw=1.6)
    ax.plot(swap.day_df["time"], np.median(swap.run_again(swap.answer), axis=0), color=ONE_RATE, lw=1.6)
    limit(ax, T("2015-02-17 06:10"), va="bottom", ha="left")
    gone = whole["time"][whole["occ"] > 0].iloc[-1]
    ax.axvline(gone, color=SOFT, lw=0.8, ls=":")
    ax.text(gone + pd.Timedelta(minutes=20), 2030, "the last person leaves", color=SOFT, fontsize=7.5, va="top")
    ax.text(T("2015-02-17 13:20"), 1480, "measured", color=SOFT, fontsize=7.5, ha="right")
    ax.text(T("2015-02-17 12:40"), 450, "with 58 m$^3$/h more", color=ONE_RATE, fontsize=7.5, ha="center")
    ax.set(ylim=(200, 2050), xlim=(whole["time"].iloc[0], whole["time"].iloc[-1]), ylabel="CO$_2$ (ppm)")
    people(strip, whole, "occupied")
    clock(strip, [6, 12, 18, 0])
    save(fig, "swap_replay")


def answers():
    """The answer against the number of adults, for two levels of the incoming air."""
    fig, ax = plt.subplots(figsize=(HALF, 2.3))
    ax.axvspan(0, 1, color="#eef0f3", lw=0)
    ax.text(0.5, 291, "fewer than\none person", color=SOFT, fontsize=7, ha="center", va="top", linespacing=1.15)
    for c_in, colour in [(IN_LATER, ONE_RATE), (IN_FIRST, MODEL)]:
        people_in = np.linspace(source_in_adults(1e-3, c_in)[1], 2.2, 28)
        ax.plot(people_in, [need(rate_for(n, c_in), c_in) * VOLUME for n in people_in], color=colour, lw=1.7)
        for n in (1, 2):
            rate = rate_for(n, c_in)
            print(f"   incoming air {c_in:.0f} ppm, {n} adults: rate {rate:.2f} per hour, answer {need(rate, c_in):.2f} per hour, {need(rate, c_in) * VOLUME:.0f} m3/h")
            ax.plot(n, need(rate, c_in) * VOLUME, "o", color=colour, ms=5, mec="white", mew=0.7)
    ax.plot(source_in_adults(np.median(swap.lam_now), IN_LATER)[1], swap.answer * VOLUME, "D", color=LIMIT, ms=5, mec="white", mew=0.7)
    ax.text(0.07, 88, "the code:\n58 m$^3$/h", color=LIMIT, fontsize=7.5, linespacing=1.15)
    ax.text(1.68, 240, "incoming air\n606 ppm", color=ONE_RATE, fontsize=7.5, ha="right", linespacing=1.15)
    ax.text(1.62, 28, "incoming air\n443 ppm", color=MODEL, fontsize=7.5, ha="left", linespacing=1.15)
    ax.set(xlim=(0, 2.25), ylim=(0, 300), xticks=[0, 1, 2], xlabel="people in the room, in seated adults", ylabel="more air (m$^3$/h)")
    save(fig, "swap_answers")


if __name__ == "__main__":
    for draw in (weeks, nights, rates, prediction, scores, replay, answers):
        draw()
