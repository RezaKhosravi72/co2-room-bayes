# CO₂ in a room: a small Bayesian model

How fast does the air in a room change, and how much more fresh air would have kept the worst day below 1000 ppm? This repository answers both questions from CO₂ readings and a record of when people were present.

![9 February: the measured day, and the same day with more air](animations/nine_february.gif)

*9 February 2015. Top: the day as it was measured. Bottom: the same people with 96 m³/h more fresh air. The arrows show the air flow, and the colour of the room shows the CO₂ level. The people are recovered from the measured curve, in seated adults. ([video](animations/nine_february.mp4))*

## The model

The room is one well-mixed zone:

$$\frac{dC}{dt} = \lambda\,(C_\mathrm{out} - C) + g\,o(t)$$

| Symbol | In the code | Meaning |
|---|---|---|
| $C$ | `C` | CO₂ level in the room (ppm) |
| $\lambda$ | `lam` | air-change rate: room volumes of fresh air per hour |
| $C_\mathrm{out}$ | `c_out` | CO₂ level of the incoming air (ppm) |
| $g$ | `g` | source of the people (ppm per hour) |
| $o(t)$ | `occ` | 1 if the room is occupied, 0 if it is empty, or the number of people |

Each day has its own rate and source, drawn from a population of days. The posterior is sampled with NUTS in PyMC.

![The fitting days of the office with two models](figures/office_fit.png)

*The first office, 2 to 10 February 2015. Orange: one rate and one source for all days. Blue: a rate and a source for each day.*

## The answer for the first office

These are the numbers of the submitted run. The draws in this repository give 1180 ppm, 53 % and the same 1.32 per hour.

1. On a typical working day the CO₂ level approaches about 1190 ppm, so a full day is likely to cross 1000 ppm.
2. For 9 February, the worst day, staying below 1000 ppm with 90 % probability needs 1.32 more air changes per hour, or 96 m³/h. This assumes that the room exchanged as much air during the day as in the evening. The errors are correlated, so the 90 % is too optimistic: a wider interval needs 1.40 per hour, or 102 m³/h.
3. In a new week the model is only a little better than a flat line, 52 against 42 % of the readings within 25 %, probably because the door was open and other air entered. The data have no record of it.

![A weekend of the new week: the measured level rises, and the level in the model falls](animations/new_week.gif)

*13 to 16 February 2015. Top: the room as it was measured. Bottom: the room in the model. Nobody is inside from Friday evening on. The model gives the incoming air one constant level, so an empty room can only fall towards it. ([video](animations/new_week.mp4))*

## Four rooms

The same code runs on three more public records. Only the settings differ. The columns give the share of the readings within 25 % on days that were not fitted, and the extra air for the worst day.

| Room | People | Model (flat line) | Extra air per hour | Can the extra air be trusted? |
|---|---|---|---|---|
| Office | present or not | 53 % (42 %) | 1.32 | yes, with the limits in the report |
| Office with a head count | 0 to 3 | 96 % (79 %) | 0.40 | only as a range, 0.33 to 0.84 |
| Bedroom | present or not | 84 % (59 %) | 3.90 | no: it needs a source of four to five adults |
| Small laboratory | 0 to 4 | 88 % (19 %) | 4.53 | no: its ventilation changes many times a day |

The office with a head count uses one rate and one source for all days, because only two of its fitted days have people. With a rate for each day its share is only 17 %. The table comes from the saved draws in this repository.

## The same office with the two weeks swapped

Here the model learns from the later week and predicts the first one. The code is the same, but the result is not.

![Both weeks of the office, with the level of the incoming air that the model learns from each](figures/swap_weeks.png)

*Both weeks. Dashed: the level of the incoming air that the model learns from this week. Yellow: the room is occupied.*

| | First week fitted | Later week fitted |
|---|---|---|
| Checks of the sampler | pass | **fail**: 1641 divergences |
| Within 25 %, model (flat line) | 53 % (42 %) | 24 % (19 %) |
| Extra air per hour for the worst day | 1.32 (9 February) | 0.79 (17 February) |
| Can the extra air be trusted? | yes, with the limits in the report | no: it needs a source of less than half a person |

The model learns the ventilation and the incoming air from evenings on which the empty room returns to a steady level. In the later week this does not happen. Report 4 explains the result.

## Run it

```
pip install -r requirements.txt
python co2_room.py
```

The script reads the saved draws and takes about ten seconds. It prints the results and writes the figures to `results/`.

- **Fit again:** set `FIT = True` in part 1. This takes minutes.
- **The notebooks** hold the same code, part by part, with all outputs. They are set to fit again. Set `FIT = False` to use the saved draws.
- **Check the code:** `python checks.py` compares the exact time step with a numerical solver. `python checks.py fit` also simulates data with known parameters and fits them (minutes).
- **Draw the figures again:** `figures/src/build_all.sh`. This also needs [tectonic](https://tectonic-typesetting.github.io) and `pdftoppm`.

## The reports

| Report | Content |
|---|---|
| [1_submitted_report.pdf](reports/1_submitted_report.pdf) | the three pages that were submitted |
| [2_office_report.pdf](reports/2_office_report.pdf) | the long version: derivations, priors, checks, prediction, the day with more air, limits |
| [3_three_other_rooms_report.pdf](reports/3_three_other_rooms_report.pdf) | the same model in the three other rooms, and what it can say in a new room |
| [4_swapped_weeks_report.pdf](reports/4_swapped_weeks_report.pdf) | the first office again, fitted to the later week: why the result changes, and how to notice a wrong answer |

## The files

| File | Content |
|---|---|
| `co2_room.py` | the whole analysis of the first office: settings, data, model, three tasks |
| `co2_room.ipynb`, `co2_count.ipynb`, `co2_bedroom.ipynb`, `co2_lab.ipynb` | the same analysis for each of the four rooms |
| `co2_swap.ipynb` | the first office with the two weeks swapped |
| `plots.py` | the figures of the analysis |
| `checks.py` | the solver check and the recovery test |
| `data/` | the four records, with [sources and licences](data/SOURCES.md) |
| `results/` | figures, numbers and saved draws of each room (`datatest2/`: the swapped weeks) |
| `figures/`, `animations/`, `reports/` | the figures of the reports, the animations and the reports, with their sources in `src/` |

## Notes

- This is a simplified rewrite of code that was written for an assignment in a PhD application. The submitted report refers to the file names of the submitted version, which differ from the names here.
- The data are public, and all four sources use the licence CC BY 4.0. See [data/SOURCES.md](data/SOURCES.md).

Author: Reza Khosravi. Tools: see [TOOLS.md](TOOLS.md).
