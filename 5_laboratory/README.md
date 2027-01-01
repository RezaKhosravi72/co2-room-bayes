# 5. Laboratory

[← All data sets](../README.md)

A small laboratory in October and November 2025. The number of people is known, and the supply air flow is measured.

<img src="../report_sources/figures/diagram_room_laboratory.png" width="560" alt="A small laboratory with two people">

*The laboratory as one well-mixed zone (sketch).*

![The fitted and the predicted days](../report_sources/figures/room_5_laboratory.png)

*Grey: measured. Blue: the model with its 90 % band, cut at the top. Yellow: the number of people. Dotted red: 1000 ppm. Long gaps in the record are shortened.*

## The three tasks

| Task | Result |
|---|---|
| **1. Fit** (12 days) | About 2.1 air changes per hour on a typical day. The mean error of the curve is 65 ppm. |
| **2. Predict** (3 later days) | 88 % of the readings are within 25 %. A flat line reaches 19 %. |
| **3. Ventilate** (16 October) | The code gives 100 m³/h. I would not use it, because the model has one value per day and the measured air flow changes many times a day. |

## What matters most here

- **Sensitivity analysis.** The level inside a day depends on the air flow. The peaks and valleys show this, and the total score does not.
- **Identifiability analysis.** A good prediction does not prove that the fresh air is right. Here the measured air flow shows the error.
- **Experimental design.** Record the supply air flow. With it, the mean error of a simple model on the predicted days falls from 103 to 60 ppm.
- **Counterfactual analysis.** Advice on more fresh air needs the true value for each hour.

## Files

| File | What it is |
|---|---|
| [laboratory_report.pdf](laboratory_report.pdf) | the article, 2 pages |
| [co2_lab.ipynb](co2_lab.ipynb) | first the data, then the analysis with its outputs. Part 13 uses the measured air flow |
| [co2_lab.py](co2_lab.py) | the script: only the settings differ from [co2_room.py](../1_office/co2_room.py) |
| [plots.py](plots.py) | the figures of the notebook and the script |
| [data/](data) | the readings |
| [results/](results) | figures, numbers and saved draws |
