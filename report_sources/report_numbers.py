"""The numbers of the reports that co2_room.py does not print. Run: python report_sources/report_numbers.py (about five minutes)

It uses the saved draws. Nothing is fitted.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent / "figures" / "src"))
from rooms import answer, need_of_each_draw, run  # noqa: E402


def interval(draws):
    return "{1:.3g} ({0:.3g} to {2:.3g})".format(*np.quantile(draws, [0.05, 0.5, 0.95]))


# --- the office of the assignment
r, simple = run("co2_room"), run("co2_room", BY_DAY=False)
post, fit, test, day = r.post, r.fit_df, r.test_df, "2015-02-09"
c_out, k9 = np.median(post["c_out"]), r.days.index(day)
print("== office: the typical day")
resting = post["c_out"] + post["g"] / post["lam"]
print("level it approaches", interval(resting), " share of draws above 1000 ppm", f"{np.mean(resting > 1000):.0%}")
print("hours to 1000 ppm", np.log((468 / 0.63) / (443 + 468 / 0.63 - 1000)) / 0.63)
print("one adult", r.G_PER_PERSON, "ppm per hour")
print("rate of 9 February", interval(post["lam_day"][:, k9]), " source", interval(post["g_day"][:, k9]))
print("constant source rests at", c_out + np.median(post["g_day"][:, k9]) / np.median(post["lam_day"][:, k9]))

# what the readings of an empty day determine (the changed 7 February is computed in figures/src/draw_office.py, what_if)
k7 = r.days.index("2015-02-07")
noon = int((fit["time"] - pd.Timestamp("2015-02-07 12:00")).abs().values.argmin())
print("7 February: rate", interval(post["lam_day"][:, k7]), " source", interval(post["g_day"][:, k7]), " band at noon", [round(float(b[noon])) for b in r.fit_band])

print("== office: one rate for all days, against a rate for each day")
occ = fit["occ"].values > 0
for name, q in [("one", simple), ("each day", r)]:
    error = q.fit_band[1] - fit["co2_clean"].values
    print(f"{name:9s} mean distance: all {np.abs(error).mean():.0f}, empty {np.abs(error[~occ]).mean():.0f}, occupied {np.abs(error[occ]).mean():.0f};",
          "signed, occupied:", {d: round(error[occ & (fit['day'] == d).values].mean()) for d in ["2015-02-06", day]})
print("highest level of the curve on 9 February", r.fit_band[1][(fit["day"] == day).values].max())
print("inside the band, fitted days", np.mean((r.fit_band[0] <= fit["co2"]) & (fit["co2"] <= r.fit_band[2])),
      "on 9 February", np.mean(((r.fit_band[0] <= fit["co2"]) & (fit["co2"] <= r.fit_band[2]))[fit["day"] == day]))

print("== office: neighbouring errors")
excess = r.fit_band[1] - c_out
z = ((fit["co2"] - r.fit_band[1]) / np.sqrt(np.median(post["sigma"])**2 + (np.median(post["rel_error"]) * excess)**2)).values[r.use]
same = np.diff(fit["segment"].values[r.use]) == 0
rho = np.corrcoef(z[:-1][same], z[1:][same])[0, 1]
print("correlation of neighbours, 10 minutes apart", rho, " effective number", len(z) * (1 - rho) / (1 + rho), "of", len(z))

print("== office: the unseen week")
y, people, flat = test["co2"].values, test["occ"].values > 0, r.flat
first = test["time"].values < test["time"].values[len(test) // 2]
print("the first half ends at", test["time"].iloc[len(test) // 2], " readings above 2000 ppm:", (y > 2000).sum(), " of them spikes:", (test["spike"] & (y > 2000)).sum())
mid = r.test_band[1]
for name, rows in [("all", people | True), ("occupied", people), ("empty", ~people), ("first half", first), ("first half, occupied", first & people)]:
    print(f"{name:22s} within 25 %: model {np.mean(np.abs(mid - y)[rows] <= .25 * y[rows]):.0%}, flat {np.mean(np.abs(flat - y)[rows] <= .25 * y[rows]):.0%};",
          f"mean distance: model {np.abs(mid - y)[rows].mean():.0f}, flat {np.abs(flat - y)[rows].mean():.0f} ppm")
print("the flat line passes from", flat / 1.25, "to", flat / 0.75)
sunday = test[test["time"].dt.strftime("%Y-%m-%d") == "2015-02-15"]
print("Sunday from", sunday["co2"].iloc[0], "to", sunday["co2"].iloc[-1])
night = test[(test["time"] >= "2015-02-17 20:00") & (test["time"] < "2015-02-18 07:00")]
hourly = night.set_index("time")["co2_clean"].resample("1h").mean()
print("last night without spikes: hourly means", hourly.min(), "to", hourly.max(), " highest reading", night["co2_clean"].max())
print("lowest level after 16 February", test["co2_clean"][test["day"] >= "2015-02-16"].min())
shares = []
for seed in range(1000, 1120):                                         # other random numbers for the new days
    r.predict.__globals__["SEED"] = seed
    m = r.band_of(r.predict(test))[1]
    good = np.abs(m - y) <= .25 * y
    shares.append([good.mean(), good[people].mean()])
print("120 other seeds: all", np.min(shares, 0)[0], np.max(shares, 0)[0], " occupied", np.min(shares, 0)[1], np.max(shares, 0)[1])
r.predict.__globals__["SEED"] = 3924

print("== office: 9 February with more air")
level, dt, lam9 = r.measured, r.dt, r.lam_now
needs = need_of_each_draw(r, level, dt, lam9, post["c_out"])
replay = np.median(r.run_again(1.32), axis=0)
print("needs", np.quantile(needs, [0, .5, .9, 1]), "answer", answer(needs), " flow", 1.32 * r.ROOM_VOLUME_M3, 1.32 * r.ROOM_VOLUME_M3 / 3.6)
print("peak", level.max(), "at", r.day_df["time"].iloc[level.argmax()], " replay", replay.max(), "at", r.day_df["time"].iloc[replay.argmax()])
print("hours above 1000 ppm", (fit["co2_clean"] > 1000)[fit["day"] == day].sum() / 60, " readings above 2000 ppm", (level > 2000).sum())
wide = np.median(lam9) + 5 * (lam9 - np.median(lam9))
print("interval of the rate five times as wide", answer(need_of_each_draw(r, level, dt, wide, post["c_out"])))
print("readings above 2000 ppm set to 2000", answer(need_of_each_draw(r, np.minimum(level, 2000), dt, lam9, post["c_out"])))
accuracy = np.where(level <= 1250, 30, 30 + 0.05 * level)       # ppm: the accuracy that the data paper states
for sign in (-1, 1):
    print("all readings changed by the stated error, sign", sign, answer(need_of_each_draw(r, level + sign * accuracy, dt, lam9, post["c_out"] + 30 * sign)))
print("probability that 1.32 is enough, with the wide interval", np.mean(need_of_each_draw(r, level, dt, wide, post["c_out"]) <= 1.32))
for rate in [0.20, 0.35, 0.51, 0.70]:
    print("rate during the day", rate, answer(need_of_each_draw(r, level, dt, np.full(4000, rate), post["c_out"])))
constant = post["g_day"][:, [k9]] * r.day_df["occ"].values[None, :-1]
print("with the constant source of the fit", answer(need_of_each_draw(r, level, dt, lam9, post["c_out"], constant)))
half_hours = pd.Series(r.people, index=r.day_df["time"].values[:-1]).resample("30min").mean()
print("adults, half-hour means: highest", half_hours.max(), "at", half_hours.idxmax())
for d in r.days:
    part = fit[fit["day"] == d]
    if (part["occ"] > 0).sum() >= 60:
        part = part[part["occ"].cumsum() > 0]
        need = answer(need_of_each_draw(r, part["co2_clean"].values, np.diff(part["hours"]), post["lam_day"][:, r.days.index(d)], post["c_out"]))
        print(" ", d, "peak", round(part["co2_clean"].max()), "hours above", round((part["co2_clean"] > 1000).sum() / 60, 1), "need", need)
for n in (2, 3, 4):
    print(" ", n, "people, EN 16798-1:", (7 * n + 0.7 * 5.85 * 3.5) * 3.6 / 72.3, "per hour")

# --- the office with a head count
one, each = run("co2_count"), run("co2_count", BY_DAY=True)
post, df = one.post, one.fit_df
print("\n== head count: the fit")
print("one adult", one.G_PER_PERSON, " one person in adults", np.median(post["g"]) / one.G_PER_PERSON, " one person adds", interval(post["g"] / post["lam"]))
print("a rate for each day: typical", interval(each.post["lam"]), " days", dict(zip(each.days, [interval(v) for v in each.post["lam_day"].T])))
print("  c_out", interval(each.post["c_out"]), " good", each.good)
print("one rate: good", one.good)
occ = df["occ"].values > 0
error = np.abs(one.fit_band[1] - df["co2_clean"].values)
print("mean distance: all", error.mean(), "empty", error[~occ].mean(), "occupied", error[occ].mean(), " highest level of the curve", one.fit_band[1].max())
late = (one.test_df["time"] > "2018-01-11 02:00").values
print("late night: band", one.test_band[0][late].mean(), one.test_band[2][late].mean(), "measured", one.test_df["co2"][late].mean())
print("== head count: 22 December")
level, dt, lam, c = one.measured, one.dt, one.lam_now, post["c_out"]
print("peak", level.max(), "at", one.day_df["time"].iloc[level.argmax()], " hours above 1000 ppm", ((level[1:] > 1000) * dt).sum())
print("draws below 1000 ppm", {s: round(float(one.probability(s)), 3) for s in (0.38, 0.39, 0.40)}, " needs", np.quantile(need_of_each_draw(one, level, dt, lam, c), [0, .5, .9, 1]))
print("rate of the evening", answer(need_of_each_draw(one, level, dt, 0.81, np.median(c))), " limit 950", answer(need_of_each_draw(one, level, dt, lam, c, limit=950)),
      " both", answer(need_of_each_draw(one, level, dt, 0.81, np.median(c), limit=950)))
print("slowest hour of an evening", answer(need_of_each_draw(one, level, dt, 0.50, np.median(c))),
      " fastest hour and limit 950", answer(need_of_each_draw(one, level, dt, 1.32, np.median(c), limit=950)))
source, count = np.median(one.source, axis=0), one.day_df["occ"].values[:-1]
for n in range(4):
    rows = count == n
    mean = (source * dt)[rows].sum() / dt[rows].sum()
    print("  people", n, " source", round(mean), "ppm per hour =", round(mean / one.G_PER_PERSON, 2), "adults")
print("design flow for 3 people", 7 * 3 + 0.7 * 27.6, "L/s =", (7 * 3 + 0.7 * 27.6) * 3.6 / 83, "per hour")

# --- the bedroom and the laboratory
bed, lab = run("co2_bedroom"), run("co2_lab")
print("\n== bedroom: one adult", bed.G_PER_PERSON, " answer", bed.answer, bed.flow, " rate", interval(bed.lam_now))
print("rates", dict(zip(bed.days, [interval(v) for v in bed.post["lam_day"].T])))
print("sources in adults", dict(zip(bed.days, [interval(v / bed.G_PER_PERSON) for v in bed.post["g_day"].T])))
hourly = pd.Series(bed.people, index=bed.day_df["time"].values[:-1])[bed.day_df["occ"].values[:-1] > 0]
print("recovered source, occupied: mean", hourly.mean(), " two-hour means", hourly.resample("2h").mean().round(1).tolist())

# the night of 30 January: the rate from the rise alone and from the fall alone, for several windows (hours after 23:00)
night, air = bed.fit_df, np.median(bed.post["c_out"])
hours, co2 = (night["time"] - pd.Timestamp("2023-01-30 23:00")).dt.total_seconds().values / 3600, night["co2"].values


def rise(end):
    k = (hours >= 0) & (hours <= end)
    return least_squares(lambda p: p[0] + (co2[k][0] - p[0]) * np.exp(-p[1] * hours[k]) - co2[k], [2150, 0.8]).x[1]


def fall(end):
    k = (hours >= 11) & (hours <= end)
    return -np.polyfit(hours[k], np.log(co2[k] - air), 1)[0]


print("rate from the rise", [round(float(rise(end)), 2) for end in range(3, 9)], " from the fall", [round(float(fall(end)), 2) for end in (12, 13, 14)])
print("constant level of 2150 ppm: increase", np.median(bed.lam_now) * 1150 / (1000 - air), " two adults: rate", 936 / (2150 - air), "increase", 936 / (1000 - air) - 936 / (2150 - air),
      " replay with this rate", answer(need_of_each_draw(bed, bed.measured, bed.dt, 0.56, air)))
print("\n== laboratory: one adult", lab.G_PER_PERSON, " answer", lab.answer, lab.flow, " rate", interval(lab.lam_now), " source of one person", interval(lab.post["g"] / lab.G_PER_PERSON))
raw = pd.read_csv(lab.HERE / "data" / "lab.csv", parse_dates=["time"])
rate = 3.6 * raw["Supply airflow (l/s)"].clip(lower=0) / 21.9
here = raw["time"].dt.strftime("%Y-%m-%d") == "2025-10-16"
print("measured rate on 16 October", rate[here].min(), rate[here].median(), rate[here].max(), " all days, 5 % to 95 %", rate.quantile([.05, .5, .95]).tolist())
print("incoming air on 16 October", raw["Supply air CO2 (ppm)"][here].min(), raw["Supply air CO2 (ppm)"][here].max())
