"""Run the code of one notebook with the saved draws, and return everything that it defines.

The figures and the numbers of the reports therefore come from the code in the notebooks.
Nothing is fitted, and no file is written.
"""
import contextlib
import io
import json
import re
import types
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
FOLDER = {"co2_room": REPO / "1_office", "co2_swap": REPO / "2_office_swapped", "co2_bedroom": REPO / "3_bedroom",
          "co2_count": REPO / "4_head_count", "co2_lab": REPO / "5_laboratory"}


def run(notebook, **settings):
    """For example run("co2_room", BY_DAY=False). The names of the notebook become attributes."""
    cells = json.loads((FOLDER[notebook] / f"{notebook}.ipynb").read_text(encoding="utf-8"))["cells"]
    code = ["".join(cell["source"]) for cell in cells if cell["cell_type"] == "code"]
    code = [cell for cell in code if "numbers.json" not in cell and "least_squares" not in cell]
    text = "\n\n".join(code).replace("%matplotlib inline", "").replace("import plots\n", "")
    for name, value in {"FIT": False, "HERE": FOLDER[notebook], **settings}.items():
        value = f"Path({str(value)!r})" if isinstance(value, Path) else repr(value)
        text, found = re.subn(rf"(?m)^{name} = .*$", lambda _: f"{name} = {value}", text)
        assert found == 1, f"{notebook} has no setting {name}"
    no_figures = types.SimpleNamespace(**{name: lambda *a, **k: None for name in
                                          ["data", "week", "days", "more_air", "each_day", "columns"]})
    names = {"__name__": notebook, "plots": no_figures}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(text, notebook, "exec"), names)
    return types.SimpleNamespace(**names)


def need_of_each_draw(room, level, dt, lam, c_out, source=None, limit=1000):
    """The smallest increase of the rate that keeps the level below the limit, for each draw."""
    lam, c_out = np.atleast_1d(lam).astype(float), np.atleast_1d(c_out).astype(float)
    source = room.recover_source(level, dt, lam, c_out) if source is None else source
    low, high = np.zeros(len(lam)), np.full(len(lam), 50.0)
    for _ in range(25):                                         # halve the interval
        middle = (low + high) / 2
        enough = room.simulate(level[0], dt, lam + middle, c_out, source).max(axis=1) < limit
        low, high = np.where(enough, low, middle), np.where(enough, middle, high)
    return high


def answer(needs, probability=0.90):
    """The increase that is enough with this probability, rounded up to 0.01 per hour."""
    return np.ceil(100 * np.quantile(needs, probability) - 0.001) / 100
