# 4. Office with a head count

[← All data sets](../README.md)

A second office, in December 2017 and January 2018. Here the number of people is known.

<img src="../report_sources/figures/diagram_room_count.png" width="560" alt="An office with three numbered people">

*The office as one well-mixed zone (sketch), with three people counted.*

![The fitted and the predicted days](../report_sources/figures/room_4_head_count.png)

*Grey: measured. Blue: the model with its 90 % band, cut at the top. Yellow: the number of people. Dotted red: 1000 ppm. Long gaps in the record are shortened.*

## The three tasks

| Task | Result |
|---|---|
| **1. Fit** (5 days) | 0.66 air changes per hour, one value for all days. The mean error of the curve is 28 ppm. |
| **2. Predict** (10 January) | 96 % of the readings are within 25 %. A flat line reaches 79 %, because the room is mostly empty. |
| **3. Ventilate** (22 December) | The code gives 34 m³/h. Under other plausible assumptions, the answer goes from 28 to 70 m³/h. |

## What matters most here

- **Sensitivity analysis.** On an empty day, the fresh air does not influence the level at all.
- **Identifiability analysis.** So empty days do not determine the fresh air. Three of the five fitted days are empty. With a value for each day, only 17 % of the predictions are good.
- **Experimental design.** Record more days with people, and the empty evenings after them.
- **Counterfactual analysis.** The calculation finds a source that rises with the number of people. This supports the method. The answer is still less precise than the code says.

## Files

| File | What it is |
|---|---|
| [head_count_report.pdf](head_count_report.pdf) | the article, 4 pages |
| [co2_count.ipynb](co2_count.ipynb) | first the data, then the analysis with its outputs |
| [co2_count.py](co2_count.py) | the script: only the settings differ from [co2_room.py](../1_office/co2_room.py) |
| [plots.py](plots.py) | the figures of the notebook and the script |
| [data/](data) | the readings |
| [results/](results) | figures, numbers and saved draws |
