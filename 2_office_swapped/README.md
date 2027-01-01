# 2. The same office, the two weeks swapped

[← All data sets](../README.md)

The same office and the same code. Now the later week is fitted, and the first week is predicted. Does the result depend on the week?

<img src="../report_sources/figures/sketch_corridor.png" width="520" alt="The empty office at night with an open door">

*A possible reason for the high nights of the later week (sketch). Nobody measured the air in the corridor.*

![The fitted and the predicted days](../report_sources/figures/room_2_office_swapped.png)

*Grey: measured. Blue: the model with its 90 % band, cut at the top. Yellow: the room is occupied. Dotted red: 1000 ppm.*

## The three tasks

| Task | Result |
|---|---|
| **1. Fit** (11 to 18 February) | The sampler fails its checks, with 1641 divergences. The mean error of the curve is 88 ppm. |
| **2. Predict** (2 to 10 February) | 24 % of the readings are within 25 %. A flat line reaches 19 %. |
| **3. Ventilate** (17 February) | The code gives 58 m³/h. I would not use it, because its source is less than half a person. |

## What this room shows

The model needs evenings in which the level falls back. The first week has them, and the later week does not. The code still gives a number for 17 February, but this number depends on how many people were there and on the CO₂ level of the incoming air. Together they change it by a factor of more than four. It would help to count the people, and to measure the supply air flow and the CO₂ level of the incoming air.

## Files

| File | What it is |
|---|---|
| [swapped_weeks_report.pdf](swapped_weeks_report.pdf) | the article, 4 pages |
| [co2_swap.ipynb](co2_swap.ipynb) | the analysis with its outputs. Part 13 tests whether the answer is possible |
| [co2_swap.py](co2_swap.py) | the script: only the two file names differ from [co2_room.py](../1_office/co2_room.py) |
| [plots.py](plots.py) | the figures of the notebook and the script |
| [data/](data) | the readings |
| [results/](results) | figures, numbers and saved draws |
