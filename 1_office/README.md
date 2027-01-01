# 1. Office

[← All data sets](../README.md)

One office in February 2015. A label says whether the room is occupied. It does not say how many people are there.

<img src="../report_sources/figures/sketch_office.png" width="520" alt="An office with three people">

*An office as one well-mixed zone (sketch). The number of people is only an example.*

![The fitted and the predicted days](../report_sources/figures/room_1_office.png)

*Grey: measured. Blue: the model with its 90 % band, cut at the top. Yellow: the room is occupied. Dotted red: 1000 ppm.*

## The three tasks

| Task | Result |
|---|---|
| **1. Fit** (2 to 10 February) | About 0.6 air changes per hour on a typical day. The mean error of the curve is 35 ppm. |
| **2. Predict** (11 to 18 February) | 52 % of the readings are within 25 %. A flat line reaches 42 %. In this week, the level of the empty room rises, and the model cannot follow. |
| **3. Ventilate** (9 February) | 1.32 more air changes per hour, or 96 m³/h. This is the answer that I would use, with the assumptions in the article. |

## What matters most here

- **Sensitivity analysis.** The answer to task 3 depends most on the fresh air during the day.
- **Identifiability analysis.** The evening of 9 February determines the fresh air of that day. The empty weekend does not.
- **Experimental design.** The informative situation is an empty room that still holds CO₂ from the people. A count of the people would help next.
- **Counterfactual analysis.** 9 February is computed again with the same people and more fresh air.

## Files

| File | What it is |
|---|---|
| [office_report.pdf](office_report.pdf) | the article, 10 pages: derivations, priors, checks and limits |
| [office_report_condensed.pdf](office_report_condensed.pdf) | a short version, 3 pages |
| [co2_room.ipynb](co2_room.ipynb) | the analysis, one cell for each part, with its outputs |
| [co2_room.py](co2_room.py) | the same code as one script |
| [checks.py](checks.py) | two checks with a known answer: the exact time step, and fits to simulated readings |
| [plots.py](plots.py) | the figures of the notebook and the script |
| [data/](data) | the readings |
| [results/](results) | figures, numbers and saved draws |
