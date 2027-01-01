"""CO2 in an office with a head count: fit a model, predict a new day, and find how much more air one day needs.

Run:  python co2_count.py      (the notebook co2_count.ipynb holds the same code, part by part)
Only part 1, the settings, differs from ../1_office/co2_room.py.

The model:  dC/dt = lam * (c_out - C) + g * occ

    C       CO2 level in the room (ppm)
    lam     air-change rate (per hour): how fast the air of the room is replaced
    c_out   CO2 level of the incoming air (ppm)
    g       CO2 source while people are in the room (ppm per hour)
    occ     1 if the room is occupied, 0 if it is empty (or the number of people)

The letters for the shapes:  N readings, J days, D posterior draws.
"""
import json
from pathlib import Path

import arviz as az
import numpy as np
import pandas as pd
import pymc as pm
import pytensor.tensor as pt

import plots

# --- 1. the settings: for another room or another question, change only this part
HERE = Path(__file__).parent

# the files
FIT_FILES = ["count.csv"]
TEST_FILES = []                      # there is only one file ...
TEST_LAST_DAYS = 2                   # ... so its last two days are predicted
COL_TIME = ["Date", "Time"]          # the date and the time are two columns
COL_CO2 = "S5_CO2"
COL_OCC = "Room_Occupancy_Count"     # the number of people
TIME_FORMAT = None                   # None: pandas finds it. Day first: "%d.%m.%Y %H:%M"
READ_CSV = {}                        # a German file, for example: {"sep": ";", "decimal": ","}

# the room
ROOM_VOLUME_M3 = 83.0                # 6 m x 4.6 m x 3 m. The height is a guess
DAY_STARTS_HOUR = 6                  # a day runs from 06:00 to 06:00. For a bedroom: 12
MAX_GAP_MIN = 30                     # a longer gap between two readings starts a new segment
SPIKE_MINUTES, SPIKE_PPM = 15, 100   # spike: over 100 ppm away from the median of 15 minutes

# the priors: what we know before we see the data
G_PER_PERSON = 0.0052 * 3600 / (ROOM_VOLUME_M3 * 1000) * 1e6    # one adult, 0.0052 litres per s
PRIOR_LAM = (0.5, 0.7)               # per hour: median, and standard deviation of the log
PRIOR_COUT = (430.0, 30.0)           # ppm: mean and standard deviation
PRIOR_G = (1.0 * G_PER_PERSON, 0.5)  # ppm per hour: ONE adult, because occ is a head count
PRIOR_DAY_SPREAD = 0.5               # how much the days differ from each other, on the log scale
PRIOR_SIGMA = 20.0                   # ppm: the error in an empty room
PRIOR_REL_ERROR = 0.2                # the error that grows with the excess: about 20 % of it

# the fit
FIT = False                          # False: read the saved draws. True: fit the model again (minutes)
BY_DAY = False                       # one rate for all days: only two fitted days have people
FIT_EVERY_MINUTES = 10               # one reading every 10 minutes enters the fit
DRAWS, TUNE, CHAINS, TARGET_ACCEPT, SEED = 1000, 1500, 4, 0.95, 3924

# the questions
TOLERANCE = 0.25                     # task 2: a good prediction is within 25 % of the reading
BAND = 0.90                          # task 2: the band should hold 90 % of the readings
DESIGN_DAY = None                    # task 3: for example "2015-02-05". None: the highest day
LIMIT_PPM = 1000                     # task 3: the level must stay below this limit ...
PROBABILITY = 0.90                   # ... with at least this probability


# --- 2. the data: read the files into one table, with one row per reading
def load(files):
    """Read the files, sort them by time, and mark the segments, the days and the spikes."""
    raw = pd.concat(pd.read_csv(HERE / "data" / name, **READ_CSV) for name in files)
    time_columns = [COL_TIME] if isinstance(COL_TIME, str) else COL_TIME
    for name in time_columns + [COL_CO2, COL_OCC]:
        if name not in raw.columns:
            raise SystemExit(f"There is no column {name!r}. The file has {list(raw.columns)}.")

    time = raw[time_columns[0]]
    if len(time_columns) == 2:                                  # join the date and the time
        time = time + " " + raw[time_columns[1]]
    df = pd.DataFrame({"time": pd.to_datetime(time, format=TIME_FORMAT),
                       "co2": raw[COL_CO2].astype(float),
                       "occ": raw[COL_OCC].astype(float)})
    df = df.dropna().sort_values("time").drop_duplicates("time").reset_index(drop=True)
    df["hours"] = (df["time"] - df["time"].iloc[0]).dt.total_seconds() / 3600

    # after a long gap a new segment starts, because nobody knows what happened in the gap
    df["segment"] = (df["hours"].diff() > MAX_GAP_MIN / 60).cumsum()
    df["day"] = (df["time"] - pd.Timedelta(hours=DAY_STARTS_HOUR)).dt.date.astype(str)

    # a spike is a wrong reading: it does not enter the fit, and co2_clean bridges it
    window = max(3, readings_in(SPIKE_MINUTES, df))
    median = df.groupby("segment")["co2"].transform(
        lambda s: s.rolling(window, center=True, min_periods=1).median())
    df["spike"] = (df["co2"] - median).abs() > SPIKE_PPM
    df["co2_clean"] = df["co2"].mask(df["spike"]).interpolate(limit_direction="both")
    return df


def readings_in(minutes, df):
    """How many readings the sensor takes in this many minutes (at least 1)."""
    return max(1, round(minutes / 60 / df["hours"].diff().median()))


def describe(title, df):
    """Print what is in the table, and warn if the data cannot support the fit."""
    minutes = 60 * df["hours"].diff().median()
    print(f"{title}: {len(df)} readings, one every {minutes:.3g} minutes")
    print(f"  from {df['time'].iloc[0]} to {df['time'].iloc[-1]}")
    print(f"  {df['day'].nunique()} days, {df['segment'].nunique()} segments, "
          f"{df['spike'].sum()} spikes")
    print(f"  CO2 from {df['co2'].min():.0f} to {df['co2'].max():.0f} ppm")
    print(f"  occupancy from {df['occ'].min():g} to {df['occ'].max():g}, "
          f"occupied {(df['occ'] > 0).mean():.0%} of the time")
    if df["segment"].nunique() > 0.05 * len(df):
        print("  WARNING: many segments. Set MAX_GAP_MIN above the time between readings.")
    if (df["occ"] > 0).all() or (df["occ"] == 0).all():
        print("  WARNING: always or never occupied. Then the rate and the source stay unknown.")
    if df["occ"].max() > 1:
        print("  WARNING: a head count, so g is ONE person: PRIOR_G = (1.0 * G_PER_PERSON, 0.5)")
    if df["co2_clean"].min() < 350:
        print("  WARNING: below 350 ppm. Outdoor air has about 420, so the sensor reads too low.")


fit_df = load(FIT_FILES)
if TEST_FILES:
    test_df = load(TEST_FILES)
else:                                                           # one file: cut off its last days
    last_days = fit_df["day"].unique()[-TEST_LAST_DAYS:] if TEST_LAST_DAYS else []
    is_test = fit_df["day"].isin(last_days)
    test_df = fit_df[is_test].reset_index(drop=True)
    fit_df = fit_df[~is_test].reset_index(drop=True)

describe("Fitted days", fit_df)
if len(test_df):
    describe("Predicted days", test_df)

RESULTS = HERE / "results" / Path(FIT_FILES[0]).stem            # one folder for each room
RESULTS.mkdir(parents=True, exist_ok=True)
plots.data(fit_df, RESULTS / "1_data.png")


# --- 3. the physics: in each step, the level moves towards a target
def simulate(start, dt, lam, c_out, source):
    """The CO2 level at every reading, one row per draw.

    start    the first level             a number or (D,)
    dt       the hours of each step      (S,)
    lam      the air-change rate         (D,)
    c_out    the incoming air            (D,)
    source   the source in each step     (D, S)
    returns the level                    (D, S + 1)
    """
    level = np.empty((len(lam), len(dt) + 1))
    level[:, 0] = start
    for k in range(len(dt)):
        target = c_out + source[:, k] / lam                     # where the level would settle
        decay = np.exp(-lam * dt[k])                            # the part of the way that is left
        level[:, k + 1] = target + (level[:, k] - target) * decay
    return level


def recover_source(level, dt, lam, c_out):
    """The same step solved for the source: which source gives the measured level? (D, S)"""
    source = np.empty((len(lam), len(dt)))
    for k in range(len(dt)):
        decay = np.exp(-lam * dt[k])
        target = (level[k + 1] - level[k] * decay) / (1 - decay)
        source[:, k] = lam * (target - c_out)
    return source


# check it on two cases with a known answer: 100 hours in steps of one minute
one, minutes = np.ones(1), np.full(6000, 1 / 60)
full = simulate(430, minutes, 0.6 * one, 430 * one, np.full((1, 6000), 450.0))
empty = simulate(1200, minutes, 0.6 * one, 430 * one, np.zeros((1, 6000)))
assert abs(full[0, -1] - (430 + 450 / 0.6)) < 0.01              # long occupied: c_out + g / lam
assert abs(empty[0, 120] - (430 + 770 * np.exp(-1.2))) < 0.01   # empty for 2 hours: exp(-lam * 2)


# --- 4. the same curve as one formula: PyMC differentiates it much faster than the loop
def block_curve(start, lam, g, hours, occ):
    """The excess above c_out at the n readings of a block. hours: (n,), occ: (n - 1,)."""
    grow = pt.exp(lam * (hours - hours[0]))                                    # G_k, (n,)
    driven = pt.concatenate([[0.0], pt.cumsum(occ * (grow[1:] - grow[:-1]))])  # the sum, (n,)
    return (start + g / lam * driven) / grow                                   # E_k, (n,)


def blocks_of(df):
    """The blocks of a table, as pairs (first row, last row).

    A block is one day inside one segment, so its rate and its source are constant.
    The last row of a block is also the first row of the next one.
    """
    blocks = []
    for _, segment in df.groupby("segment"):
        starts = segment.groupby("day").head(1).index.tolist()  # the first row of each day
        ends = starts[1:] + [segment.index[-1]]
        blocks += list(zip(starts, ends))
    return blocks


def first_rows(df):
    """True for the first reading of each segment. The model is given this reading."""
    return ~df["segment"].duplicated().values


# --- 5. task 1: the Bayesian model
hours, occ, co2 = (fit_df[name].values for name in ["hours", "occ", "co2"])        # each (N,)
days = fit_df["day"].unique().tolist()
J = len(days)

# which readings enter the fit: one every 10 minutes, no spikes, no first readings
first = first_rows(fit_df)
chosen = np.arange(len(fit_df)) % readings_in(FIT_EVERY_MINUTES, fit_df) == 0
use = np.flatnonzero(chosen & ~fit_df["spike"].values & ~first)                    # row numbers
print(f"\nTask 1: {len(use)} readings of {J} days enter the fit")
if len(use) < 20:
    raise SystemExit("These are too few readings. Check TIME_FORMAT and MAX_GAP_MIN.")

with pm.Model() as model:
    # the priors
    c_out = pm.Normal("c_out", *PRIOR_COUT)
    lam = pm.LogNormal("lam", np.log(PRIOR_LAM[0]), PRIOR_LAM[1])
    g = pm.LogNormal("g", np.log(PRIOR_G[0]), PRIOR_G[1])
    sigma = pm.HalfNormal("sigma", PRIOR_SIGMA)
    rel_error = pm.HalfNormal("rel_error", PRIOR_REL_ERROR)

    # the rate and the source of each day: the typical value times a factor of the day
    if BY_DAY:
        spread_lam = pm.HalfNormal("spread_lam", PRIOR_DAY_SPREAD)
        z_lam = pm.Normal("z_lam", 0, 1, shape=J)
        lam_day = pm.Deterministic("lam_day", lam * pt.exp(spread_lam * z_lam))    # (J,)
        spread_g = pm.HalfNormal("spread_g", PRIOR_DAY_SPREAD)
        z_g = pm.Normal("z_g", 0, 1, shape=J)
        g_day = pm.Deterministic("g_day", g * pt.exp(spread_g * z_g))              # (J,)
    else:
        lam_day, g_day = [lam] * J, [g] * J

    # the curve, block by block, as the excess above c_out
    pieces = []
    for a, b in blocks_of(fit_df):
        j = days.index(fit_df["day"][a])                        # the day of this block
        if first[a]:                                            # start at the first reading
            start = fit_df["co2_clean"][a] - c_out
            pieces.append(pt.stack([start]))
        block = block_curve(start, lam_day[j], g_day[j], hours[a:b + 1], occ[a:b])
        pieces.append(block[1:])                                # the rows a + 1 to b
        start = block[-1]                                       # the next block starts here
    excess = pt.concatenate(pieces)                             # (N,)

    # the likelihood: the error has a constant part, and a part that grows with the excess
    error = pt.sqrt(sigma**2 + (rel_error * excess[use])**2)
    pm.Normal("obs", mu=c_out + excess[use], sigma=error, observed=co2[use])


# --- 6. task 1: draw from the posterior, and check the sampler
draws_file = RESULTS / ("draws_by_day.npz" if BY_DAY else "draws_one_for_all.npz")
if FIT:
    with model:
        idata = pm.sample(DRAWS, tune=TUNE, chains=CHAINS, cores=CHAINS, random_seed=SEED,
                          target_accept=TARGET_ACCEPT, progressbar=False)

    names = [name for name in idata.posterior.data_vars if not name.startswith("z_")]
    checks = az.summary(idata, var_names=names).astype(float)
    r_hat = checks["r_hat"].max()                               # at most 1.01: the chains agree
    size = checks[["ess_bulk", "ess_tail"]].min().min()         # at least 400: enough draws
    divergences = int(idata.sample_stats["diverging"].sum())    # 0: no step went wrong
    print(f"  R-hat {r_hat:.3f}, effective sample size {size:.0f}, divergences {divergences}")
    if r_hat > 1.01 or size < 400 or divergences > 0:
        print("  WARNING: a check failed. Compare with BY_DAY = False, or TARGET_ACCEPT = 0.99.")

    # put the four chains one after the other: one row per draw
    post = {name: np.concatenate(idata.posterior[name].values) for name in names}
    if not BY_DAY:                                              # every day has the same values
        post["lam_day"] = np.tile(post["lam"][:, None], J)
        post["g_day"] = np.tile(post["g"][:, None], J)
        post["spread_lam"] = post["spread_g"] = np.zeros(len(post["lam"]))
    np.savez_compressed(draws_file, days=days, **post)
else:
    post = dict(np.load(draws_file))
    if post.pop("days").tolist() != days:
        raise SystemExit("The saved draws belong to other days. Set FIT = True.")
D = len(post["lam"])                                            # 4000 draws


# --- 7. predict any table: the level of each day, and the error of a reading
def predict(df):
    """Predicted readings, one row per draw: (D, rows of the table).

    It uses the times, the occupancy and the first CO2 reading of each segment. Nothing else.
    """
    rng = np.random.default_rng(SEED)
    c_out = post["c_out"]

    # a fitted day keeps its own rate and source, and a new day draws them from the population
    lam_of, g_of = {}, {}                                       # for each day: (D,)
    for day in df["day"].unique():
        if day in days:
            lam_of[day] = post["lam_day"][:, days.index(day)]
            g_of[day] = post["g_day"][:, days.index(day)]
        else:
            lam_of[day] = post["lam"] * np.exp(post["spread_lam"] * rng.standard_normal(D))
            g_of[day] = post["g"] * np.exp(post["spread_g"] * rng.standard_normal(D))

    # the level, block by block, as in the fit
    hours, occ, first = df["hours"].values, df["occ"].values, first_rows(df)
    level = np.empty((D, len(df)))
    for a, b in blocks_of(df):
        day = df["day"][a]
        if first[a]:
            level[:, a] = df["co2_clean"][a]
        dt = np.diff(hours[a:b + 1])                            # the steps of this block, (S,)
        source = g_of[day][:, None] * occ[a:b]                  # (D, S)
        level[:, a:b + 1] = simulate(level[:, a], dt, lam_of[day], c_out, source)

    # a reading is the level plus an error, with the same two parts as in the fit
    excess = level - c_out[:, None]
    error = np.sqrt(post["sigma"][:, None]**2 + (post["rel_error"][:, None] * excess)**2)
    return level + error * rng.standard_normal(level.shape)


def band_of(draws):
    """The lower end, the middle and the upper end of the band at every reading."""
    return np.quantile(draws, [(1 - BAND) / 2, 0.5, (1 + BAND) / 2], axis=0)


# --- 8. task 1: the result of the fit
print(f"  {'':12s} {'median':>8s}    90 % interval")
names = ["lam", "c_out", "g", "sigma", "rel_error"] + (["spread_lam", "spread_g"] if BY_DAY else [])
for name in names:
    low, mid, high = np.quantile(post[name], [0.05, 0.5, 0.95])
    print(f"  {name:12s} {mid:8.2f}    {low:.2f} to {high:.2f}")

fit_band = band_of(predict(fit_df))                             # (3, N)
mean_error = np.abs(fit_band[1] - fit_df["co2_clean"]).mean()
print(f"  mean distance between the curve and the readings: {mean_error:.0f} ppm")

plots.week(fit_df, fit_band, RESULTS / "2_fit.png")
plots.days(post, days, RESULTS / "3_days.png")


# --- 9. task 2: predict the days that were not fitted
flat = np.median(post["c_out"])                                 # the flat line: nobody comes
good = {}                                                       # the shares of good predictions
if len(test_df):
    test_band = band_of(predict(test_df))
    low, mid, high = test_band
    y = test_df["co2"].values
    occupied = test_df["occ"].values > 0
    print("\nTask 2:       model   flat line   in the band")
    groups = {"all": np.ones(len(y), bool), "occupied": occupied, "empty": ~occupied}
    for name, rows in groups.items():
        if not rows.any():
            continue
        model_share = np.mean(np.abs(mid - y)[rows] <= TOLERANCE * y[rows])
        flat_share = np.mean(np.abs(flat - y)[rows] <= TOLERANCE * y[rows])
        in_band = np.mean((low <= y)[rows] & (y <= high)[rows])
        good[name] = [model_share, flat_share, in_band]
        print(f"  {name:10s} {model_share:6.0%} {flat_share:10.0%} {in_band:12.0%}")
    plots.week(test_df, test_band, RESULTS / "4_prediction.png", flat=flat)
else:
    print("\nTask 2: skipped, because every day is fitted")


# --- 10. task 3: one day again, with the same people and more air
if DESIGN_DAY is None:                                          # the highest level with people
    DAY = fit_df["day"][fit_df["co2_clean"].where(fit_df["occ"] > 0).idxmax()]
else:
    DAY = DESIGN_DAY
if DAY not in days:
    raise SystemExit(f"{DAY} is not a fitted day. The fitted days are {days}.")

day_df = fit_df[fit_df["day"] == DAY]
day_df = day_df[day_df["occ"].cumsum() > 0]                     # from the first person on
if len(day_df) < 2:
    raise SystemExit(f"Nobody was in the room on {DAY}. Take another day.")
measured = day_df["co2_clean"].values                           # (n,)
dt = np.diff(day_df["hours"])                                   # (n - 1,)
lam_now = post["lam_day"][:, days.index(DAY)]                   # the rate of this day, (D,)
source = recover_source(measured, dt, lam_now, post["c_out"])   # what the people gave, (D, n - 1)
# source = 1.5 * source                                         # half more people on this day


def run_again(more):
    """The level of the day with `more` air changes per hour. Returns (D, n)."""
    return simulate(measured[0], dt, lam_now + more, post["c_out"], source)


def probability(more):
    """The probability that the level stays below the limit: the share of the draws."""
    return np.mean(run_again(more).max(axis=1) < LIMIT_PPM)


# try 0.00, 0.01, 0.02 ... more air changes per hour, and stop at the first that is enough
if probability(50) < PROBABILITY:
    raise SystemExit(f"Even 50 more air changes per hour do not keep {DAY} below the limit.")
step = 0
while probability(step / 100) < PROBABILITY:
    step += 1
answer = step / 100                                             # per hour
flow = answer * ROOM_VOLUME_M3                                  # cubic metres per hour

print(f"\nTask 3: {DAY}, highest level {measured.max():.0f} ppm")
print(f"  rate of this day       {np.median(lam_now):.2f} air changes per hour")
print(f"  more air that it needs {answer:.2f} air changes per hour")
print(f"                         {np.ceil(flow):.0f} cubic metres per hour")
print(f"  probability to stay below {LIMIT_PPM} ppm: {probability(answer):.1%}")
people = np.median(source, axis=0) / G_PER_PERSON               # the source, in adults
plots.more_air(day_df, people, np.median(run_again(answer), axis=0), answer, LIMIT_PPM,
               RESULTS / "5_more_air.png")


# --- 11. a check without the model: the rate from the evenings
def evening_rate(df):
    """The rate from the decay after the last person has left. None if there is no clear decay.

    In an empty room the excess falls as exp(-lam * t), so its logarithm is a line of slope -lam.
    """
    hour = df["hours"].values
    inside = np.flatnonzero(df["occ"])
    if len(inside) * df["hours"].diff().median() < 1:           # less than one hour with people
        return None
    after = hour >= hour[inside[-1]] + 10 / 60                  # wait 10 minutes
    t, x = hour[after], df["co2_clean"].values[after]
    if len(t) < 2 or t[-1] - t[0] < 3:                          # less than three hours of decay
        return None
    x = x - x.min()                                             # above the lowest level
    end = np.argmax(x <= 80)                                    # below 80 ppm: too much noise
    return -np.polyfit(t[:end], np.log(x[:end]), 1)[0] if end >= 10 else None


print("\nCheck: the rate per hour of each day, and its source in adults")
print("  day          evening   fit   adults")
evenings = {}
for (_, day), part in fit_df.groupby(["segment", "day"]):
    rate = evening_rate(part)
    if rate:
        j = days.index(day)
        evenings[day] = [rate, np.median(post["lam_day"][:, j])]
        adults = np.median(post["g_day"][:, j]) / G_PER_PERSON
        print(f"  {day}   {rate:6.2f} {evenings[day][1]:6.2f} {adults:7.1f}")
if not evenings:
    print("  no day has a clear evening")


# --- 12. save the numbers
numbers = {"mean error of the fit (ppm)": mean_error,
           "good predictions (model, flat line, in the band)": good,
           "design day": DAY,
           "more air changes per hour": answer,
           "more air (m3 per hour)": np.ceil(flow),
           "rate from the evening, rate of the fit (per hour)": evenings}
(RESULTS / "numbers.json").write_text(json.dumps(numbers, indent=2, default=float))
print(f"\nThe figures and the numbers are in results/{RESULTS.name}")
