"""The figures of the office report. Run: python figures/src/draw_office.py [names]   (saved draws, nothing is fitted)"""
import sys

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import halfnorm, lognorm, norm

from rooms import FOLDER, answer, need_of_each_draw, run
from style import (HALF, INK, LIMIT, MEASURED, MODEL, ONE_RATE, PEOPLE, SOFT, WIDE, band, changes, clock, dates, limit,
                   line, people, save, with_strip)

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
    axes[0].text(2.5, np.median(post["lam"]) + 0.08, "typical day", fontsize=7, ha="center")
    axes[0].text(5.5, 1.72, "empty weekend", fontsize=7, color=SOFT, ha="center", va="bottom")
    axes[1].set_xticks(range(r.J), [str(int(d[-2:])) for d in r.days])
    axes[1].set_xlabel("day of February 2015")
    save(fig, "office_days")


def priors():
    """Prior and posterior of each parameter."""
    fig, axes = plt.subplots(2, 4, figsize=(HALF, 2.25), gridspec_kw={"wspace": 0.22, "hspace": 0.75})
    panels = [("lam", lognorm(0.7, scale=0.5), (0, 2.2), [0, 1, 2], r"$\lambda$ (h$^{-1}$)"), ("c_out", norm(430, 30), (350, 510), [380, 480], r"$C_\mathrm{out}$ (ppm)"),
              ("g", lognorm(0.5, scale=388.4), (0, 1200), [0, 500, 1000], r"$g$ (ppm/h)"), ("sigma", halfnorm(scale=20), (0, 60), [0, 25, 50], r"$\sigma$ (ppm)"),
              ("spread_lam", halfnorm(scale=0.5), (0, 1.6), [0, 1], r"$s_\lambda$"), ("spread_g", halfnorm(scale=0.5), (0, 1.6), [0, 1], "$s_g$"),
              ("rel_error", halfnorm(scale=0.2), (0, 0.6), [0, 0.25, 0.5], r"$\rho$")]
    for ax, (key, prior, span, ticks, name) in zip(axes.flat, panels):
        x = np.linspace(*span, 400)
        density = prior.pdf(x) / prior.pdf(x).max()
        ax.fill_between(x, density, color=PEOPLE, alpha=0.35, lw=0, label="prior")
        ax.plot(x, density, color="#b98f1e", lw=0.9)
        height, edges = np.histogram(post[key], 40)
        ax.stairs(height / height.max(), edges, color=MODEL, fill=True, alpha=0.85, label="posterior")
        ax.set(xlim=span, ylim=(0, 1.05), yticks=[], xticks=ticks)
        ax.set_xticks(ticks, [f"{v:g}" for v in ticks])
        ax.set_xlabel(name, fontsize=8.5, color=INK, labelpad=1)
        ax.tick_params(labelsize=7)
        ax.spines["left"].set_visible(False)
    axes[1, 3].axis("off")
    axes[1, 3].legend(*axes[0, 0].get_legend_handles_labels(), loc="center", handlelength=1.1)
    save(fig, "office_priors")


def scaled_errors():
    """The excess of the curve, the error of each fitted reading, and the error divided by its standard deviation."""
    x = (r.fit_band[1] - c_out)[r.use]
    e = (fit["co2"].values - r.fit_band[1])[r.use]
    return x, e, e / np.hypot(np.median(post["sigma"]), np.median(post["rel_error"]) * x)


def error_size():
    """The error grows with the excess."""
    x, e, _ = scaled_errors()
    grid = np.linspace(0, 1320, 300)
    width = 1.645 * np.hypot(np.median(post["sigma"]), np.median(post["rel_error"]) * grid)
    fig, ax = plt.subplots(figsize=(HALF, 1.95))
    ax.fill_between(grid, -width, width, color=MODEL, alpha=0.15, lw=0)
    ax.plot(x, e, ".", color=MEASURED, ms=2.4, alpha=0.8)
    ax.axhline(0, color=INK, lw=0.6)
    ax.text(20, -390, "area: 90 % of the errors,\nby the error model", color=MODEL, fontsize=7.5, va="center", linespacing=1.15)
    ax.set(xlim=(-15, 1320), ylim=(-480, 480), xlabel=r"excess $x_t$ of the model curve (ppm)", ylabel="reading − curve (ppm)")
    save(fig, "office_error_size")


def error_alike():
    """Neighbouring errors are alike."""
    z, segment = scaled_errors()[2], fit["segment"].values[r.use]
    lags = np.arange(1, 37)
    alike = [np.corrcoef(z[:-m][segment[m:] == segment[:-m]], z[m:][segment[m:] == segment[:-m]])[0, 1] for m in lags]
    fig, ax = plt.subplots(figsize=(HALF, 1.7))
    ax.bar(lags / 6, alike, 0.12, color=MODEL)
    ax.annotate("10 minutes apart: 0.92", (0.2, 0.92), (1.0, 0.92), fontsize=7.5, va="center", arrowprops={"arrowstyle": "-", "color": INK, "lw": 0.6})
    ax.set(xlabel="hours between two readings", ylabel="correlation of the errors", ylim=(0, 1), xlim=(0, 6.1))
    save(fig, "office_error_alike")


def chains():
    """The four chains of the typical rate."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(HALF, 1.45), sharey=True, gridspec_kw={"width_ratios": [4, 1], "wspace": 0.05})
    for k, colour in enumerate([MODEL, ONE_RATE, "#8c2341", "#7b8490"]):
        draws = post["lam"].reshape(4, -1)[k]
        a.plot(draws, color=colour, lw=0.35, alpha=0.8)
        height, edges = np.histogram(draws, 22, (0.3, 1.2), density=True)
        b.plot(height, (edges[1:] + edges[:-1]) / 2, color=colour, lw=1.1)
    a.set(xlim=(0, 1000), ylim=(0.2, 1.3), xticks=[0, 400, 800], xlabel="draw", ylabel=r"typical $\lambda$ (h$^{-1}$)")
    b.set(xticks=[], xlabel="density")
    save(fig, "office_chains")


def simulated():
    """The recovery of known rates."""
    fig, ax = plt.subplots(figsize=(HALF, 2.2))
    table = pd.read_csv(FOLDER["co2_room"] / "results" / "recovery_by_day.csv")
    table = table[table["parameter"].str.startswith("lam")].reset_index(drop=True)
    ax.plot([0, 1.5], [0, 1.5], color=INK, lw=0.7)
    for i, row in table.iterrows():
        colour = "#b9c0c9" if i in (5, 6) else MODEL            # an empty day says nothing about its rate
        ax.plot([row["true"]] * 2, [row["low"], row["high"]], color=colour, lw=2.2, alpha=0.55)
        ax.plot(row["true"], row["median"], "o", color=colour, ms=5, mec="white", mew=0.7, zorder=3)
    ax.text(1.38, 1.44, "fitted = true", fontsize=7, ha="right", va="bottom")
    ax.text(0.48, 1.4, "a short\nmorning", fontsize=7, color=MODEL, ha="right", va="top", linespacing=1.15)
    ax.text(0.62, 1.55, "empty weekend", fontsize=7, color=SOFT, ha="left", va="top")
    ax.set(xlim=(0.2, 1.4), ylim=(0.2, 1.6), xlabel="true rate (per hour)", ylabel="fitted rate (per hour)")
    save(fig, "office_simulated")


def evening():
    """The logarithm of the excess on one evening."""
    part = fit[(fit["segment"] == 1) & (fit["day"] == "2015-02-09")]
    last = part["hours"].values[np.flatnonzero(part["occ"])[-1]]
    part = part[part["hours"] >= last + 10 / 60]
    excess = part["co2_clean"].values - part["co2_clean"].min()
    n = np.argmax(excess <= 80)
    t, log = part["hours"].values[:n] - last, np.log(excess[:n])
    slope, start = np.polyfit(t, log, 1)
    fig, ax = plt.subplots(figsize=(HALF, 1.8))
    ax.plot(t[::3], log[::3], ".", color=MEASURED, ms=3.2)
    ax.plot(t, start + slope * t, color=LIMIT, lw=1.1)
    ax.text(0.97, 0.93, f"slope −{-slope:.2f} per hour", transform=ax.transAxes, ha="right", va="top", color=LIMIT, fontsize=8)
    ax.text(0.04, 0.08, "readings", transform=ax.transAxes, color=SOFT, fontsize=7.5)
    ax.set(xlabel="hours after the people left", ylabel=r"$\ln$ of the level above the night")
    save(fig, "office_evening")


def evenings():
    """The rate from the evening alone, against the fitted rate."""
    fig, ax = plt.subplots(figsize=(HALF, 2.0))
    v = np.array([0, 1.6])
    ax.fill_between(v, 0.85 * v, 1.15 * v, color=MODEL, alpha=0.13, lw=0)
    ax.plot(v, v, color=INK, lw=0.7)
    for d, (alone, fitted_rate) in r.evenings.items():
        far = abs(fitted_rate / alone - 1) > 0.15
        ax.plot(alone, fitted_rate, "o", color=LIMIT if far else MODEL, ms=5.5, mec="white", mew=0.7)
        ax.annotate(f"{int(d[-2:])} February", (alone, fitted_rate), (-6, 5), textcoords="offset points", ha="right", fontsize=7, color=LIMIT if far else SOFT)
    ax.text(1.38, 0.82, "shaded: at most\n15 % apart", fontsize=7, color=MODEL, ha="right", va="center", linespacing=1.15)
    ax.set(xlim=(0, 1.4), ylim=(0, 1.5), xlabel="rate from the evening alone (per hour)", ylabel="fitted rate (per hour)")
    save(fig, "office_evenings")


def week():
    """The unseen week."""
    fig, axes = with_strip(WIDE, 2.45)
    ax, strip = axes[:, 0]
    band(ax, test, r.test_band[0], r.test_band[2], MODEL)
    line(ax, test, test["co2_clean"], color=MEASURED, lw=1.3, label="measured")
    line(ax, test, r.test_band[1], color=MODEL, lw=1.2, label="prediction (90 % band)")
    ax.axhline(c_out, color=INK, ls="--", lw=0.9, label="flat line: nobody comes")
    ax.set(ylim=(350, 2450), xlim=(test["time"].iloc[0], test["time"].iloc[-1]), ylabel="CO$_2$ (ppm)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, columnspacing=1.3)
    people(strip, test, "occupied")
    dates(strip)
    save(fig, "office_week")


def scores():
    """The share of good predictions."""
    fig, ax = plt.subplots(figsize=(HALF, 1.6))
    shares = {"all minutes": (52, 42), "occupied": (46, 13), "empty": (53, 50)}         # the run of the condensed report
    for i, (name, (model, flat)) in enumerate(shares.items()):
        for shift, value, colour in [(-0.19, model, MODEL), (0.19, flat, "#c5cbd3")]:
            ax.bar(i + shift, value, 0.35, color=colour)
            ax.text(i + shift, value + 2, value, ha="center", fontsize=8)
    ax.set_xticks(range(3), shares, fontsize=8, color=INK)
    ax.set(ylim=(0, 80), yticks=[0, 25, 50, 75], ylabel="within 25 % (%)")
    ax.text(0.62, 72, "model", color=MODEL, fontsize=8, weight="bold")
    ax.text(1.12, 72, "flat line", color=SOFT, fontsize=8, weight="bold")
    save(fig, "office_scores")


def sunday():
    """The empty room rises on a Sunday."""
    part = test[(test["time"] >= "2015-02-14") & (test["time"] <= "2015-02-16 06:00")]
    i = part.index
    fig, ax = plt.subplots(figsize=(HALF, 1.95))
    ax.axvspan(T("2015-02-15"), T("2015-02-16"), color="#f1f3f6", lw=0)
    ax.fill_between(part["time"], r.test_band[0][i], r.test_band[2][i], color=MODEL, alpha=0.18, lw=0)
    ax.plot(part["time"], part["co2_clean"], color=MEASURED)
    ax.plot(part["time"], r.test_band[1][i], color=MODEL)
    ax.text(T("2015-02-15 11:00"), 720, "measured", color=SOFT, fontsize=7.5, ha="right")
    ax.text(T("2015-02-15 23:00"), 478, "prediction, 90 % band", color=MODEL, fontsize=7.5, ha="right")
    ax.text(T("2015-02-15 12:00"), 895, "Sunday", color=SOFT, fontsize=7.5, ha="center", va="top")
    ax.set(ylim=(400, 900), xlim=(part["time"].iloc[0], part["time"].iloc[-1]), ylabel="CO$_2$ (ppm)")
    dates(ax)
    save(fig, "office_sunday")


def criterion():
    """Where a flat line passes the criterion."""
    y, low, high = np.linspace(300, 1300, 200), c_out / 1.25, c_out / 0.75
    fig, ax = plt.subplots(figsize=(HALF, 2.0))
    ax.fill_between(y, 0.75 * y, 1.25 * y, color=MODEL, alpha=0.15, lw=0)
    ax.axhline(c_out, color=INK, ls="--", lw=0.9)
    ax.plot([low, high], [c_out, c_out], color=INK, lw=3.5, solid_capstyle="butt")
    for value in (low, high):
        ax.plot([value, value], [200, c_out], color=INK, lw=0.6, ls=":")
        ax.text(value, 188, f"{value:.0f}", ha="center", va="top", fontsize=7)
    ax.text(1290, c_out - 25, "flat line at 443 ppm", ha="right", va="top", fontsize=7.5)
    ax.text(1010, 1010, "accepted\npredictions", color=MODEL, ha="center", va="center", fontsize=7.5, linespacing=1.15)
    ax.set(xlim=(300, 1300), ylim=(200, 1500), xticks=[800, 1000, 1200], xlabel="measured (ppm)", ylabel="predicted (ppm)")
    save(fig, "office_criterion")


def source():
    """9 February: the source that the measured curve implies."""
    fig, axes = with_strip(HALF, 2.0)
    ax, strip = axes[:, 0]
    times = r.day_df["time"]
    half_hours = pd.Series(r.people, index=times.values[:-1]).resample("30min").mean()
    ax.fill_between(half_hours.index, half_hours, step="post", color=MODEL, alpha=0.18, lw=0)
    ax.step(half_hours.index, half_hours, where="post", color=MODEL)
    ax.axhline(0, color=INK, lw=0.6)
    ax.set(ylabel="source (seated adults)", ylim=(-0.4, 4.6), yticks=range(5))
    people(strip, r.day_df, "label")
    clock(strip, [9, 12, 15, 18, 21, 0])
    strip.set_xlim(times.iloc[0], T("2015-02-10 02:00"))
    save(fig, "office_source")


def more_air():
    """9 February as measured, and with more air."""
    fig, axes = with_strip(HALF, 2.2)
    ax, strip = axes[:, 0]
    times = r.day_df["time"]
    ax.plot(times, r.measured, color=MEASURED, lw=1.8)
    ax.plot(times, np.median(r.run_again(1.32), axis=0), color=MODEL, lw=1.8)
    limit(ax, T("2015-02-10 01:50"), ha="right")
    ax.text(T("2015-02-09 19:20"), 1720, "as measured", color=SOFT, fontsize=8)
    ax.text(T("2015-02-09 14:10"), 375, "with 96 m$^3$/h more", color=MODEL, fontsize=8, ha="center")
    ax.set(ylabel="CO$_2$ (ppm)", ylim=(310, 2150))
    people(strip, r.day_df, "occupied")
    clock(strip, [9, 12, 15, 18, 21, 0])
    strip.set_xlim(times.iloc[0], T("2015-02-10 02:00"))
    save(fig, "office_more_air")


def needs():
    """The increase that each draw needs."""
    each = need_of_each_draw(r, r.measured, r.dt, r.lam_now, post["c_out"])
    fig, ax = plt.subplots(figsize=(HALF, 1.55))
    edges = np.linspace(1.24, 1.35, 45)
    centre = (edges[1:] + edges[:-1]) / 2
    height = np.histogram(each, edges)[0]
    ax.bar(centre, height, np.diff(edges) * 0.86, color=np.where(centre < np.quantile(each, 0.9), MODEL, "#b9c0c9"))
    ax.axvline(1.32, color=LIMIT, lw=1.1)
    ax.text(1.3215, height.max() * 1.02, "answer: 1.32", color=LIMIT, fontsize=8, va="top")
    ax.text(1.272, height.max() * 0.8, "90 % of\nthe draws", color=MODEL, fontsize=7.5, ha="right", linespacing=1.15)
    ax.set(yticks=[], xlabel=r"increase $\Delta\lambda$ that one draw needs (per hour)", xlim=(1.238, 1.352))
    ax.spines["left"].set_visible(False)
    save(fig, "office_needs")


def standard():
    """The rates before and after the change, on one line."""
    fig, ax = plt.subplots(figsize=(HALF, 1.6))
    ax.axvspan(1.41, 2.11, 0.1, 0.95, color=PEOPLE, alpha=0.35, lw=0)
    ax.text(1.76, 0.9, "EN 16798-1,\n2 to 4 people", ha="center", va="top", fontsize=7.5, linespacing=1.15)
    ax.annotate("", (1.80, 0.47), (0.54, 0.47), arrowprops={"arrowstyle": "-|>", "color": MODEL, "lw": 1.6})
    ax.plot([0.51, 1.83], [0.47, 0.47], "o", color=MODEL, ms=6)
    ax.text(0.51, 0.56, "0.51\n9 February", ha="center", fontsize=7.5, linespacing=1.15)
    ax.text(1.83, 0.36, "1.83", ha="center", va="top", weight="bold")
    ax.text(1.1, 0.51, "+ 1.32", ha="center", color=MODEL, weight="bold")
    ax.plot([0.35, 1.26], [0.13, 0.13], color=MEASURED, lw=5, alpha=0.6)
    ax.text(0.02, 0.2, "the measured working days", ha="left", fontsize=7.5, color=SOFT)
    ax.set(xlim=(0, 2.3), ylim=(0, 1), yticks=[], xlabel="air changes per hour")
    ax.spines["left"].set_visible(False)
    save(fig, "office_standard")


def identify():
    """An empty room with four rates: without an excess, and with one."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(HALF, 1.9), sharey=True, gridspec_kw={"wspace": 0.12})
    t, c = np.linspace(0, 6, 300), 443.0                        # hours, and the incoming air (ppm)
    for rate, colour, at in [(0.1, "#8fb3dc", (3.3, 1215)), (0.5, "#4f86c6", (2.7, 800)), (1.0, MODEL, (1.75, 635)), (2.0, "#0b3156", (0.25, 500))]:
        a.plot(t, np.full_like(t, c), color=MODEL, lw=1.8)
        b.plot(t, c + 1000 * np.exp(-rate * t), color=colour, lw=1.6)
        b.text(*at, f"{rate:g}/h", color=colour, fontsize=7.5)
    a.text(3, 500, "all four rates", ha="center", fontsize=7.5, color=MODEL)
    for ax, title in [(a, "Start at 443 ppm"), (b, "Start at 1443 ppm")]:
        ax.set(xlim=(0, 6), ylim=(330, 1500), xticks=[0, 2, 4, 6], xlabel="hours")
        ax.set_title(title, fontsize=8)
    a.set_ylabel("CO$_2$ (ppm)")
    save(fig, "office_identify")


def what_if():
    """7 February with the same draws: empty, as it was, and with people from 09:00 to 18:00."""
    j, rng = r.days.index("2015-02-07"), np.random.default_rng(3924)
    hour = 6 + np.arange(18 * 60 + 1) / 60
    present = ((hour[:-1] >= 9) & (hour[:-1] < 18)).astype(float)
    lam, g, c = post["lam_day"][:, j], post["g_day"][:, j], post["c_out"]
    fig, ax = plt.subplots(figsize=(HALF, 2.1))
    for people_in, colour, text, at in [(present, ONE_RATE, "with people\n(computed)", (18.6, 1750)), (0 * present, MEASURED, "empty, as it was", (10.5, 230))]:
        curve = r.simulate(c, np.diff(hour), lam, c, g[:, None] * people_in[None])
        reading = curve + np.hypot(post["sigma"][:, None], post["rel_error"][:, None] * (curve - c[:, None])) * rng.standard_normal(curve.shape)
        low, mid, high = np.quantile(reading, [0.05, 0.5, 0.95], axis=0)
        ax.fill_between(hour, low, high, color=colour, alpha=0.25 if colour == ONE_RATE else 0.5, lw=0)
        ax.plot(hour, np.median(curve, axis=0), color=colour, lw=1.4)
        ax.text(*at, text, color="#a65a12" if colour == ONE_RATE else SOFT, fontsize=7.5, linespacing=1.15)
        print("   at 18:00:", low[720].round(), high[720].round())
    limit(ax, 6.2)
    ax.set(xlim=(6, 24), ylim=(100, 2800), xticks=[6, 9, 12, 15, 18, 21, 24], xlabel="hour of 7 February", ylabel="CO$_2$ (ppm)")
    save(fig, "office_what_if")


def assumptions():
    """The answer for 9 February, when one assumption is changed."""
    level, dt, lam, c = r.measured, r.dt, r.lam_now, post["c_out"]
    wide = np.median(lam) + 5 * (lam - np.median(lam))
    error = np.where(level <= 1250, 30, 30 + 0.05 * level)      # ppm: the accuracy that the data paper states
    rows = [("the answer, with nothing changed", 1.32),
            ("readings above 2000 ppm set to 2000 ppm", answer(need_of_each_draw(r, np.minimum(level, 2000), dt, lam, c))),
            ("interval of the rate five times as wide", answer(need_of_each_draw(r, level, dt, wide, c))),
            ("sensor too high by its stated error", answer(need_of_each_draw(r, level - error, dt, lam, c - 30))),
            ("sensor too low by its stated error", answer(need_of_each_draw(r, level + error, dt, lam, c + 30))),
            ("rate during the day 0.20, not 0.51", answer(need_of_each_draw(r, level, dt, np.full(4000, 0.20), c))),
            ("rate during the day 0.35, not 0.51", answer(need_of_each_draw(r, level, dt, np.full(4000, 0.35), c))),
            ("rate during the day 0.70, not 0.51", answer(need_of_each_draw(r, level, dt, np.full(4000, 0.70), c)))]
    changes(rows, 1.32, (0.52, 1.88), "office_assumptions", r"increase $\Delta\lambda$ for 9 February (per hour)")


ALL = [data, typical_day, fitted, days, priors, error_size, error_alike, chains, simulated, evening, evenings, week, scores, sunday,
       criterion, source, more_air, needs, standard, identify,
       what_if, assumptions]
if __name__ == "__main__":
    for draw in ALL:
        if not sys.argv[1:] or draw.__name__ in sys.argv[1:]:
            draw()
