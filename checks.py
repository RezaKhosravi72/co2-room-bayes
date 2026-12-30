"""Two checks of co2_room.py with a known answer.

Run:  python checks.py         check 1: the exact update against a numerical solver (seconds)
      python checks.py fit     check 2 as well: fits to simulated readings (several minutes)

Both checks use the code of co2_room.py itself. `run` executes its first parts with other settings.
"""
import contextlib
import io
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

HERE = Path(__file__).parent


def run(last_part, settings):
    """Run the parts 1 to `last_part` of co2_room.py, and return everything that they define."""
    text = (HERE / "co2_room.py").read_text(encoding="utf-8").split(f"# --- {last_part + 1}. ")[0]
    for name, value in settings.items():
        text, found = re.subn(rf"(?m)^{name} = .*$", f"{name} = {value}", text)
        assert found == 1, f"co2_room.py has no setting {name}"
    names = {"__name__": "co2_room", "__file__": str(HERE / "co2_room.py")}
    with contextlib.redirect_stdout(io.StringIO()):             # without its printed lines
        exec(compile(text, "co2_room.py", "exec"), names)
    return names


# --- check 1: does the code solve the equation?
def check_update():
    """The exact update and a numerical solver must give the same curve, within 0.05 ppm."""
    simulate = run(3, {})["simulate"]
    lam, c_out, g = 0.6, 430.0, 450.0
    occ = np.r_[np.zeros(60), np.ones(300), np.zeros(240)]      # 1 hour empty, 5 occupied, 4 empty
    dt = np.full(len(occ), 1 / 60)                              # one reading every minute
    exact = simulate(500.0, dt, np.array([lam]), np.array([c_out]), g * occ[None])[0]

    def slope(hour, level):                                     # the right-hand side of the equation
        return lam * (c_out - level) + g * occ[min(int(hour * 60), len(occ) - 1)]

    hours = np.arange(len(exact)) / 60
    solver = solve_ivp(slope, (0, hours[-1]), [500.0], t_eval=hours,
                       max_step=1 / 600, rtol=1e-9, atol=1e-9).y[0]
    largest = np.abs(exact - solver).max()
    print(f"Check 1: the largest difference to the solver is {largest:.0e} ppm")
    assert largest < 0.05


# --- check 2: does the fit find parameters that we know?
ONE_FOR_ALL = {"c_out": 450.0, "sigma": 10.0, "rel_error": 0.1, "lam_day": [0.7] * 9, "g_day": [450.0] * 9}
BY_DAY = {"c_out": 440.0, "sigma": 11.0, "rel_error": 0.2,
          "lam_day": [0.80, 0.35, 0.60, 1.00, 1.25, 0.60, 0.60, 0.50, 0.50],         # per hour
          "g_day": [470.0, 300.0, 450.0, 660.0, 470.0, 470.0, 470.0, 670.0, 400.0]}  # ppm per hour


def write_readings(true):
    """Simulate the readings with the true parameters, at the real times and with the real label."""
    room = run(4, {})
    df, days = room["fit_df"], room["fit_df"]["day"].unique().tolist()
    hours, occ, first = df["hours"].values, df["occ"].values, room["first_rows"](df)
    level = np.empty(len(df))
    for a, b in room["blocks_of"](df):                          # one block: one rate, one source
        j = days.index(df["day"][a])
        if first[a]:
            level[a] = 500.0
        lam, c_out = np.array([true["lam_day"][j]]), np.array([true["c_out"]])
        source = true["g_day"][j] * occ[None, a:b]
        level[a:b + 1] = room["simulate"](level[a], np.diff(hours[a:b + 1]), lam, c_out, source)[0]
    error = np.sqrt(true["sigma"]**2 + (true["rel_error"] * (level - true["c_out"]))**2)
    co2 = level + error * np.random.default_rng(room["SEED"]).standard_normal(len(level))
    pd.DataFrame({"date": df["time"], "CO2": co2, "Occupancy": occ}).to_csv(HERE / "data" / "simulated.csv", index=False)
    return days


def check_recovery(by_day):
    """Fit the simulated readings, and compare the posterior with the true parameters."""
    true = BY_DAY if by_day else ONE_FOR_ALL
    days = write_readings(true)
    room = run(6, {"FIT_FILES": '["simulated.csv"]', "TEST_FILES": "[]", "FIT": True, "BY_DAY": by_day,
                   "SPIKE_MINUTES, SPIKE_PPM": "15, 1e9"})      # simulated readings have no spikes
    post = room["post"]
    print(f"\nCheck 2, {'a rate for each day' if by_day else 'one rate for all days'}: "
          f"R-hat {room['r_hat']:.3f}, effective sample size {room['size']:.0f}, divergences {room['divergences']}")
    rows = [(name, true[name], post[name]) for name in ["c_out", "sigma", "rel_error"]]
    for j, day in enumerate(days if by_day else ["all days"]):
        rows.append((f"lam {day}", true["lam_day"][j], post["lam_day"][:, j]))
        rows.append((f"g {day}", true["g_day"][j], post["g_day"][:, j]))
    table = pd.DataFrame([[name, value, *np.quantile(draws, [0.5, 0.05, 0.95])] for name, value, draws in rows],
                         columns=["parameter", "true", "median", "low", "high"])
    table["difference in %"] = 100 * (table["median"] / table["true"] - 1)
    print(table.round(3).to_string(index=False))
    table.to_csv(HERE / "results" / f"recovery_{'by_day' if by_day else 'one_for_all'}.csv", index=False)


if __name__ == "__main__":
    check_update()
    if "fit" in sys.argv:
        check_recovery(by_day=False)
        check_recovery(by_day=True)
