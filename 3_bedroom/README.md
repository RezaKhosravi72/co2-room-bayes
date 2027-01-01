# 3. Bedroom

[← All data sets](../README.md)

A bedroom in January and February 2023. People are there at night. A label says whether the room is occupied.

<img src="../report_sources/figures/diagram_room_bedroom.png" width="560" alt="A bedroom at night with two people">

*The bedroom as one well-mixed zone (sketch). The record does not say how many people sleep here.*

![The fitted and the predicted days](../report_sources/figures/room_3_bedroom.png)

*Grey: measured. Blue: the model with its 90 % band, cut at the top. Yellow: the room is occupied. Dotted red: 1000 ppm.*

## The three tasks

| Task | Result |
|---|---|
| **1. Fit** (6 days) | About 0.9 air changes per hour on a typical day. The mean error of the curve is 117 ppm. |
| **2. Predict** (the next 36 hours) | 84 % of the readings are within 25 %. A flat line reaches 59 %. This is only one night. |
| **3. Ventilate** (the night of 30 January) | The code gives 156 m³/h. I would not use it, because its source is almost four adults. With two adults, the answer is 58 m³/h. |

## What matters most here

- **Sensitivity analysis.** The answer to task 3 is proportional to the fresh air during the night.
- **Identifiability analysis.** The level is almost constant at the end of a night. This gives only the ratio of the source and the fresh air, not each of them.
- **Experimental design.** Count the people, or record whether the door is open.
- **Counterfactual analysis.** The prediction is good, but the advice cannot be used. The prediction needs only the level. The advice needs the source and the fresh air separately.

## Files

| File | What it is |
|---|---|
| [bedroom_report.pdf](bedroom_report.pdf) | the article, 3 pages |
| [co2_bedroom.ipynb](co2_bedroom.ipynb) | first the data, then the analysis with its outputs |
| [co2_bedroom.py](co2_bedroom.py) | the script: only the settings differ from [co2_room.py](../1_office/co2_room.py) |
| [plots.py](plots.py) | the figures of the notebook and the script |
| [data/](data) | the readings |
| [results/](results) | figures, numbers and saved draws |
