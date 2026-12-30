"""The figures of the office report. Run: python figures/src/draw_office.py [names]   (saved draws, nothing is fitted)"""
import sys

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import halfnorm, lognorm, norm

from rooms import REPO, answer, need_of_each_draw, run
from style import (HALF, INK, LIMIT, MEASURED, MODEL, ONE_RATE, PANEL, PEOPLE, SOFT, WIDE, band, clock, dates,
                   limit, line, people, save, with_strip)

T = pd.Timestamp
r, simple = run("co2_room"), run("co2_room", BY_DAY=False)
post, fit, test = r.post, r.fit_df, r.test_df
c_out = np.median(post["c_out"])
day9 = r.days.index("2015-02-09")


def data():
    """All readings of the three files."""
    fig, axes = with_strip(WIDE, 2.15)
    ax, strip = axes[:, 0]
    for df, colour, text, x in [(fit, MODEL, "fitted: 2 to 10 February", "2015-02-06 12:00"),
                                (test, INK, "predicted: 11 to 18 February", "2015-02-14 18:00")]:
        line(ax, df, df["co2"], color=colour, lw=1)
        ax.text(T(x), 2330, text, color=colour, weight="bold", ha="center", va="top")
        people(strip, df)
    limit(ax, T("2015-02-07 00:00"))
    ax.annotate("7 hours are missing", (T("2015-02-04 14:20"), 700), (T("2015-02-04 14:20"), 1720), ha="center", fontsize=7,
                color=SOFT, arrowprops={"arrowstyle": "-", "color": SOFT, "lw": 0.6})
    ax.annotate("the empty room rises", (T("2015-02-15 14:00"), 660), (T("2015-02-14 12:00"), 1230), ha="center", fontsize=7,
                color=SOFT, arrowprops={"arrowstyle": "-", "color": SOFT, "lw": 0.6})
    ax.set(ylim=(350, 2350), xlim=(fit["time"].iloc[0], test["time"].iloc[-1]), ylabel="CO$_2$ (ppm)")
    strip.set_ylabel("occupied", rotation=0, ha="right", va="center", labelpad=6, fontsize=7.5)
    dates(strip, 2)
    save(fig, "office_data")


def typical_day():
    """The model curve of a typical day: nine hours with people, then an empty room."""
    lam, g, c = 0.63, 468.0, 443.0                              # the medians of the report
    t, rest = np.linspace(0, 14, 1500), c + g / lam
    curve = rest - (rest - c) * np.exp(-lam * t)
    curve = np.where(t < 9, curve, c + (rest - (rest - c) * np.exp(-lam * 9) - c) * np.exp(-lam * (t - 9)))
    fig, ax = plt.subplots(figsize=(HALF, 2.25))
    ax.axvspan(0, 9, color=PEOPLE, alpha=0.22, lw=0)
    ax.plot(t, curve, color=MODEL, lw=1.9)
    ax.plot([0, 9], [rest, rest], color=INK, ls="--", lw=0.9)
    ax.plot([0, 14], [c, c], color=INK, ls="--", lw=0.9)
    ax.text(8.85, rest - 25, r"$C_\mathrm{out}+g/\lambda$", ha="right", va="top", fontsize=8.5)
    ax.text(11.2, c - 15, r"$C_\mathrm{out}$", ha="center", va="top", fontsize=8.5)
    crossing = np.log((rest - c) / (rest - 1000)) / lam
    for x, y, text, where in [(1 / lam, rest - (rest - c) / np.e, "63 % of the way\n" r"after $1/\lambda=1.6$ h", (3.4, 745)),
                              (crossing, 1000, "1000 ppm after 2.2 h", (3.4, 915))]:
        colour = LIMIT if y == 1000 else INK
        ax.plot(x, y, "o", color=colour, ms=4.5, mec="white", mew=0.8, zorder=3)
        ax.annotate(text, (x, y), where, color=colour, fontsize=7.5, va="center", linespacing=1.15,
                    arrowprops={"arrowstyle": "-", "color": colour, "lw": 0.6, "shrinkB": 3})
    ax.text(4.5, 1330, "people present", ha="center", va="top", fontsize=7.5, color=SOFT)
    ax.text(11.5, 1330, "empty", ha="center", va="top", fontsize=7.5, color=SOFT)
    ax.set(xlim=(0, 14), ylim=(330, 1340), xlabel="hours", ylabel="CO$_2$ (ppm)", xticks=range(0, 15, 2))
    save(fig, "office_typical_day")


def fitted():
    """The fitting days, with one rate for all days and with a rate for each day."""
    fig, axes = with_strip(WIDE, 2.7)
    ax, strip = axes[:, 0]
    band(ax, fit, r.fit_band[0], r.fit_band[2], MODEL)
    line(ax, fit, fit["co2_clean"], color=MEASURED, lw=1.3, label="measured")
    line(ax, fit, simple.fit_band[1], color=ONE_RATE, lw=1.1, ls=(0, (4, 1.6)), label="model, one rate and source for all days")
    line(ax, fit, r.fit_band[1], color=MODEL, lw=1.2, label="model, a rate and source for each day (90 % band)")
    ax.text(T("2015-02-06 17:00"), 1290, "too high", color="#a65a12", ha="center", fontsize=7.5)
    ax.text(T("2015-02-10 02:30"), 1150, "far too low", color="#a65a12", ha="left", fontsize=7.5)
    ax.annotate("", (T("2015-02-09 18:30"), 1165), (T("2015-02-10 02:00"), 1180), arrowprops={"arrowstyle": "-", "color": "#a65a12", "lw": 0.6})
    ax.set(ylim=(350, 2450), xlim=(fit["time"].iloc[0], fit["time"].iloc[-1]), ylabel="CO$_2$ (ppm)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, columnspacing=1.4)
    people(strip, fit, "occupied")
    dates(strip)
    save(fig, "office_fit")


def days():
    """The rate and the source of each day."""
    fig, axes = plt.subplots(2, 1, figsize=(HALF, 2.75), sharex=True, gridspec_kw={"hspace": 0.38})
    empty = np.array([fit["occ"][fit["day"] == d].sum() == 0 for d in r.days])
    for ax, key, unit, title in [(axes[0], "lam", 1, "Air-change rate (per hour)"), (axes[1], "g", r.G_PER_PERSON, "Source (seated adults)")]:
        low, mid, high = np.quantile(post[f"{key}_day"] / unit, [0.05, 0.5, 0.95], axis=0)
        ax.axhline(np.median(post[key]) / unit, color=INK, lw=0.8, ls="--")
        for j in range(r.J):
            colour = "#b9c0c9" if empty[j] else MODEL
            ax.plot([j, j], [low[j], high[j]], color=colour, lw=2.4, alpha=0.55)
            ax.plot(j, mid[j], "o", color=colour, ms=5, mec="white", mew=0.7)
        ax.set_title(title)
        ax.set_ylim(0, high.max() * 1.16)
    axes[0].text(3, np.median(post["lam"]) + 0.03, "typical day", fontsize=7, ha="center")
    axes[0].text(5.5, 1.72, "empty weekend", fontsize=7, color=SOFT, ha="center", va="bottom")
    axes[1].set_xticks(range(r.J), [str(int(d[-2:])) for d in r.days])
    axes[1].set_xlabel("day of February 2015")
    save(fig, "office_days")


def priors():
    """Prior and posterior of each parameter."""
    fig, axes = plt.subplots(1, 7, figsize=(WIDE, 1.25), gridspec_kw={"wspace": 0.18})
    panels = [("lam", lognorm(0.7, scale=0.5), (0, 2.2), [0, 1, 2], r"$\lambda$ (h$^{-1}$)"), ("c_out", norm(430, 30), (350, 510), [380, 480], r"$C_\mathrm{out}$ (ppm)"),
              ("g", lognorm(0.5, scale=388.4), (0, 1200), [0, 500, 1000], r"$g$ (ppm/h)"), ("spread_lam", halfnorm(scale=0.5), (0, 1.6), [0, 1], r"$s_\lambda$"),
              ("spread_g", halfnorm(scale=0.5), (0, 1.6), [0, 1], "$s_g$"), ("sigma", halfnorm(scale=20), (0, 60), [0, 25, 50], r"$\sigma$ (ppm)"),
              ("rel_error", halfnorm(scale=0.2), (0, 0.6), [0, 0.25, 0.5], r"$\rho$")]
    for ax, (key, prior, span, ticks, name) in zip(axes, panels):
        x = np.linspace(*span, 400)
        density = prior.pdf(x) / prior.pdf(x).max()
        ax.fill_between(x, density, color=PEOPLE, alpha=0.35, lw=0, label="prior")
        ax.plot(x, density, color="#b98f1e", lw=0.9)
        height, edges = np.histogram(post[key], 40)
        ax.stairs(height / height.max(), edges, color=MODEL, fill=True, alpha=0.85, label="posterior")
        ax.set(xlim=span, ylim=(0, 1.05), yticks=[], xticks=ticks)
        ax.set_xlabel(name, fontsize=8.5, color=INK, labelpad=1)
        ax.tick_params(labelsize=7)
        ax.spines["left"].set_visible(False)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.5, 0.9), ncol=2)
    save(fig, "office_priors")


def errors():
    """Left: the error grows with the excess. Right: neighbouring errors are alike."""
    sigma, rho = np.median(post["sigma"]), np.median(post["rel_error"])
    x = (r.fit_band[1] - c_out)[r.use]
    e = (fit["co2"].values - r.fit_band[1])[r.use]
    grid = np.linspace(0, 1320, 300)
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 1.95), gridspec_kw={"width_ratios": [1.35, 1], "wspace": 0.28})
    a.fill_between(grid, -1.645 * np.hypot(sigma, rho * grid), 1.645 * np.hypot(sigma, rho * grid), color=MODEL, alpha=0.15, lw=0)
    a.plot(x, e, ".", color=MEASURED, ms=2.4, alpha=0.8)
    a.axhline(0, color=INK, lw=0.6)
    a.text(20, -390, "area: 90 % of the errors,\nby the error model", color=MODEL, fontsize=7.5, va="center", linespacing=1.15)
    a.set(xlim=(-15, 1320), ylim=(-480, 480), xlabel=r"excess $x_t$ of the model curve (ppm)", ylabel="reading − curve (ppm)", title="The error grows with the excess")
    z = e / np.hypot(sigma, rho * x)
    segment = fit["segment"].values[r.use]
    lags = np.arange(1, 37)
    alike = [np.corrcoef(z[:-m][segment[m:] == segment[:-m]], z[m:][segment[m:] == segment[:-m]])[0, 1] for m in lags]
    b.bar(lags / 6, alike, 0.12, color=MODEL)
    b.set(xlabel="hours between two readings", ylabel="correlation of the errors", ylim=(0, 1), xlim=(0, 6.1), title="Neighbouring errors are alike")
    save(fig, "office_errors")


def chains():
    """The four chains of the typical rate."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 1.3), sharey=True, gridspec_kw={"width_ratios": [5, 1], "wspace": 0.04})
    for k, colour in enumerate([MODEL, ONE_RATE, "#8c2341", "#7b8490"]):
        draws = post["lam"].reshape(4, -1)[k]
        a.plot(draws, color=colour, lw=0.45, alpha=0.8)
        height, edges = np.histogram(draws, 22, (0.3, 1.2), density=True)
        b.plot(height, (edges[1:] + edges[:-1]) / 2, color=colour, lw=1.1)
    a.set(xlim=(0, 1000), ylim=(0.2, 1.3), xlabel="draw", ylabel=r"typical $\lambda$ (h$^{-1}$)")
    b.set(xticks=[], xlabel="density")
    save(fig, "office_chains")


def checks():
    """Left: the recovery of known rates. Middle: one evening. Right: the five evenings."""
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(WIDE, 2.15), gridspec_kw={"wspace": 0.42})
    table = pd.read_csv(REPO / "results" / "recovery_by_day.csv")
    table = table[table["parameter"].str.startswith("lam")].reset_index(drop=True)
    a.plot([0, 1.5], [0, 1.5], color=INK, lw=0.7)
    for i, row in table.iterrows():
        colour = "#b9c0c9" if i in (5, 6) else MODEL            # an empty day says nothing about its rate
        a.plot([row["true"]] * 2, [row["low"], row["high"]], color=colour, lw=2, alpha=0.55)
        a.plot(row["true"], row["median"], "o", color=colour, ms=4.5, mec="white", mew=0.7, zorder=3)
    a.set(xlim=(0.2, 1.4), ylim=(0.2, 1.6), xlabel="true rate (per hour)", ylabel="fitted rate", title="Simulated days")

    part = fit[(fit["segment"] == 1) & (fit["day"] == "2015-02-09")]
    last = part["hours"].values[np.flatnonzero(part["occ"])[-1]]
    part = part[part["hours"] >= last + 10 / 60]
    excess = part["co2_clean"].values - part["co2_clean"].min()
    n = np.argmax(excess <= 80)
    t, log = part["hours"].values[:n] - last, np.log(excess[:n])
    slope, start = np.polyfit(t, log, 1)
    b.plot(t[::3], log[::3], ".", color=MEASURED, ms=3)
    b.plot(t, start + slope * t, color=LIMIT, lw=1.1)
    b.text(0.97, 0.95, f"slope −{-slope:.2f} per hour", transform=b.transAxes, ha="right", va="top", color=LIMIT, fontsize=7.5)
    b.set(xlabel="hours after the people left", ylabel=r"$\ln$ of the excess", title="Evening of 9 February")

    v = np.array([0, 1.6])
    c.fill_between(v, 0.85 * v, 1.15 * v, color=MODEL, alpha=0.13, lw=0)
    c.plot(v, v, color=INK, lw=0.7)
    for d, (evening, fitted_rate) in r.evenings.items():
        far = abs(fitted_rate / evening - 1) > 0.15
        c.plot(evening, fitted_rate, "o", color=LIMIT if far else MODEL, ms=5, mec="white", mew=0.7)
        low_left = evening < 0.4                                # no space on its left
        c.annotate(f"{int(d[-2:])} Feb", (evening, fitted_rate), (6, -8) if low_left else (-5, 4), textcoords="offset points",
                   ha="left" if low_left else "right", fontsize=7, color=LIMIT if far else SOFT)
    c.set(xlim=(0, 1.4), ylim=(0, 1.6), xlabel="rate from the evening alone", ylabel="fitted rate", title="Five evenings")
    save(fig, "office_checks")


def week():
    """The unseen week, and the share of good predictions."""
    fig = plt.figure(figsize=(WIDE, 2.55))
    grid = fig.add_gridspec(2, 2, width_ratios=[2.7, 1], height_ratios=[1, 0.09], hspace=0.06, wspace=0.2)
    ax, strip, bars = fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[1, 0]), fig.add_subplot(grid[0, 1])
    band(ax, test, r.test_band[0], r.test_band[2], MODEL)
    line(ax, test, test["co2_clean"], color=MEASURED, lw=1.3, label="measured")
    line(ax, test, r.test_band[1], color=MODEL, lw=1.2, label="prediction (90 % band)")
    ax.axhline(c_out, color=INK, ls="--", lw=0.9, label="flat line: nobody comes")
    ax.set(ylim=(350, 2450), xlim=(test["time"].iloc[0], test["time"].iloc[-1]), ylabel="CO$_2$ (ppm)", xticks=[])
    ax.spines["bottom"].set_visible(False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, columnspacing=1.3)
    people(strip, test, "occupied")
    strip.set(yticks=[], xlim=ax.get_xlim())
    strip.spines["left"].set_visible(False)
    dates(strip)
    shares = {"all": (52, 42), "occupied": (46, 13), "empty": (53, 50)}                 # the submitted run
    for i, (name, (model, flat)) in enumerate(shares.items()):
        for shift, value, colour in [(-0.2, model, MODEL), (0.2, flat, "#c5cbd3")]:
            bars.bar(i + shift, value, 0.36, color=colour)
            bars.text(i + shift, value + 1.5, value, ha="center", fontsize=7)
    bars.set_xticks(range(3), shares, fontsize=7)
    bars.set(ylim=(0, 100), yticks=[0, 50, 100])
    bars.set_title("minutes within 25 % (%)", fontsize=7.5, weight="normal")
    bars.text(-0.36, 73, "model", color=MODEL, fontsize=7.5, weight="bold")
    bars.text(-0.36, 63, "flat line", color=SOFT, fontsize=7.5, weight="bold")
    save(fig, "office_week")


def why():
    """Left: the empty room rises on a Sunday. Right: where a flat line passes the criterion."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 2.1), gridspec_kw={"wspace": 0.3})
    part = test[(test["time"] >= "2015-02-14") & (test["time"] <= "2015-02-16 06:00")]
    i = part.index
    a.axvspan(T("2015-02-15"), T("2015-02-16"), color="#f1f3f6", lw=0)
    a.fill_between(part["time"], r.test_band[0][i], r.test_band[2][i], color=MODEL, alpha=0.18, lw=0)
    a.plot(part["time"], part["co2_clean"], color=MEASURED)
    a.plot(part["time"], r.test_band[1][i], color=MODEL)
    a.text(T("2015-02-15 11:00"), 720, "measured", color=SOFT, fontsize=7.5, ha="right")
    a.text(T("2015-02-15 23:00"), 478, "prediction, 90 % band", color=MODEL, fontsize=7.5, ha="right")
    a.text(T("2015-02-15 12:00"), 895, "Sunday", color=SOFT, fontsize=7.5, ha="center", va="top")
    a.set(ylim=(400, 900), xlim=(part["time"].iloc[0], part["time"].iloc[-1]), ylabel="CO$_2$ (ppm)", title="An empty room that rises")
    dates(a)
    y, low, high = np.linspace(300, 1300, 200), c_out / 1.25, c_out / 0.75
    b.fill_between(y, 0.75 * y, 1.25 * y, color=MODEL, alpha=0.15, lw=0)
    b.axhline(c_out, color=INK, ls="--", lw=0.9)
    b.plot([low, high], [c_out, c_out], color=INK, lw=3.5, solid_capstyle="butt")
    for value in (low, high):
        b.plot([value, value], [200, c_out], color=INK, lw=0.6, ls=":")
        b.text(value, 188, f"{value:.0f}", ha="center", va="top", fontsize=7)
    b.text(1290, c_out - 25, "flat line", ha="right", va="top", fontsize=7.5)
    b.text(1010, 1010, "accepted\npredictions", color=MODEL, ha="center", va="center", fontsize=7.5, linespacing=1.15)
    b.set(xlim=(300, 1300), ylim=(200, 1500), xticks=[800, 1000, 1200], xlabel="measured (ppm)", ylabel="predicted (ppm)", title="The 25 % criterion")
    save(fig, "office_week_reasons")


def more_air():
    """9 February: the source that the curve implies, and the day with more air."""
    fig, axes = with_strip(WIDE, 2.5, 2, wspace=0.24)
    (left, right), strips = axes
    times = r.day_df["time"]
    half_hours = pd.Series(r.people, index=times.values[:-1]).resample("30min").mean()
    left.fill_between(half_hours.index, half_hours, step="post", color=MODEL, alpha=0.18, lw=0)
    left.step(half_hours.index, half_hours, where="post", color=MODEL)
    left.axhline(0, color=INK, lw=0.6)
    left.set(ylabel="seated adults", ylim=(-0.4, 4.6), yticks=range(5), title="Source implied by the measured curve")
    replay = np.median(r.run_again(1.32), axis=0)
    right.plot(times, r.measured, color=MEASURED, lw=1.8)
    right.plot(times, replay, color=MODEL, lw=1.8)
    limit(right, T("2015-02-10 01:50"), ha="right")
    right.text(T("2015-02-09 19:20"), 1720, "as measured", color=SOFT, fontsize=8)
    right.text(T("2015-02-09 14:10"), 375, "with 96 m$^3$/h more", color=MODEL, fontsize=8, ha="center")
    right.set(ylabel="CO$_2$ (ppm)", ylim=(310, 2150), title="The same people, with more air")
    for strip in strips:
        people(strip, r.day_df)
        clock(strip, [9, 12, 15, 18, 21, 0, 3])
        strip.set_xlim(times.iloc[0], T("2015-02-10 02:00"))
    strips[0].set_ylabel("label", rotation=0, ha="right", va="center", labelpad=6, fontsize=7.5)
    save(fig, "office_more_air")


def needs():
    """Left: the increase that each draw needs. Right: the rates on one line."""
    each = need_of_each_draw(r, r.measured, r.dt, r.lam_now, post["c_out"])
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 1.85), gridspec_kw={"wspace": 0.12})
    edges = np.linspace(1.24, 1.35, 45)
    centre = (edges[1:] + edges[:-1]) / 2
    height = np.histogram(each, edges)[0]
    a.bar(centre, height, np.diff(edges) * 0.86, color=np.where(centre < np.quantile(each, 0.9), MODEL, "#b9c0c9"))
    a.axvline(1.32, color=LIMIT, lw=1.1)
    a.text(1.3215, height.max() * 1.02, "answer: 1.32", color=LIMIT, fontsize=8, va="top")
    a.text(1.272, height.max() * 0.8, "90 % of\nthe draws", color=MODEL, fontsize=7.5, ha="right", linespacing=1.15)
    a.set(yticks=[], xlabel=r"increase $\Delta\lambda$ that one draw needs (per hour)", xlim=(1.238, 1.352))
    a.spines["left"].set_visible(False)
    b.axvspan(1.41, 2.11, 0.1, 0.9, color=PEOPLE, alpha=0.35, lw=0)
    b.text(1.76, 0.83, "EN 16798-1,\n2 to 4 people", ha="center", va="top", fontsize=7.5, linespacing=1.15)
    b.annotate("", (1.80, 0.47), (0.54, 0.47), arrowprops={"arrowstyle": "-|>", "color": MODEL, "lw": 1.6})
    b.plot([0.51, 1.83], [0.47, 0.47], "o", color=MODEL, ms=6)
    b.text(0.51, 0.55, "0.51\n9 February", ha="center", fontsize=7.5, linespacing=1.15)
    b.text(1.83, 0.33, "1.83", ha="center", va="top", weight="bold")
    b.text(1.12, 0.5, "+ 1.32", ha="center", color=MODEL, weight="bold")
    b.plot([0.35, 1.26], [0.14, 0.14], color=MEASURED, lw=5, alpha=0.6)
    b.text(0.02, 0.2, "the measured working days", ha="left", fontsize=7.5, color=SOFT)
    b.set(xlim=(0, 2.3), ylim=(0, 1), yticks=[], xlabel="air changes per hour")
    b.spines["left"].set_visible(False)
    save(fig, "office_needs")


def assumptions():
    """The answer for 9 February, when one assumption is changed."""
    level, dt, lam, c = r.measured, r.dt, r.lam_now, post["c_out"]
    wide = np.median(lam) + 5 * (lam - np.median(lam))
    error = np.where(level <= 1250, 30, 30 + 0.05 * level)      # ppm: the accuracy that the data paper states
    rows = [("the answer of this report", 1.32),
            ("readings above 2000 ppm set to 2000 ppm", answer(need_of_each_draw(r, np.minimum(level, 2000), dt, lam, c))),
            ("interval of the daily rate five times as wide", answer(need_of_each_draw(r, level, dt, wide, c))),
            ("sensor too high by its stated error", answer(need_of_each_draw(r, level - error, dt, lam, c - 30))),
            ("sensor too low by its stated error", answer(need_of_each_draw(r, level + error, dt, lam, c + 30))),
            ("rate during the day 0.20 per hour, not 0.51", answer(need_of_each_draw(r, level, dt, np.full(4000, 0.20), c))),
            ("rate during the day 0.35 per hour, not 0.51", answer(need_of_each_draw(r, level, dt, np.full(4000, 0.35), c))),
            ("rate during the day 0.70 per hour, not 0.51", answer(need_of_each_draw(r, level, dt, np.full(4000, 0.70), c)))]
    fig, ax = plt.subplots(figsize=(WIDE * 0.86, 2.0))
    ax.axvline(1.32, color=LIMIT, lw=1)
    for i, (name, value) in enumerate(rows):
        colour = LIMIT if i == 0 else MODEL
        ax.plot([1.32, value], [-i, -i], color=colour, lw=1.6, alpha=0.5)
        ax.plot(value, -i, "o", color=colour, ms=6, mec="white", mew=0.8)
        left = value < 1.32
        ax.text(value + (-0.022 if left else 0.022), -i, f"{value:.2f}", ha="right" if left else "left", va="center", weight="bold", fontsize=8)
    ax.set_yticks([-i for i in range(len(rows))], [name for name, _ in rows], fontsize=8, color=INK)
    ax.tick_params(left=False)
    ax.spines["left"].set_visible(False)
    ax.set(xlim=(0.62, 1.78), ylim=(-7.6, 0.6), xlabel=r"increase $\Delta\lambda$ for 9 February (per hour)")
    save(fig, "office_assumptions")


ALL = [data, typical_day, fitted, days, priors, errors, chains, checks, week, why, more_air, needs, assumptions]
if __name__ == "__main__":
    for draw in ALL:
        if not sys.argv[1:] or draw.__name__ in sys.argv[1:]:
            draw()
