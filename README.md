# CO₂ and fresh air in real rooms

This project studies five public data sets with one small Bayesian model. The rooms are an office, a bedroom, a second office and a laboratory. The first office is studied twice, with the two weeks swapped.

**Start here:** [article on the office](1_office/office_report.pdf) · [its short version](1_office/office_report_condensed.pdf) (3 pages) · [notebook](1_office/co2_room.ipynb)

## The problem

People breathe out CO₂, and fresh air removes it. So the CO₂ level shows how well a room is ventilated. A common target is a level below 1000 ppm.

For each room, two things are recorded: the CO₂ level, and when people were there. Only in the laboratory is the air flow measured too. Each data set is used for the same three tasks.

| Task | Question | How |
|---|---|---|
| **1. Fit** | How much fresh air enters the room, and how much CO₂ do the people add? | Fit the model to a part of the days. |
| **2. Predict** | Does the model predict days that it has not seen? | Compare it with the readings of the other days, and with a flat line. A prediction is good if it is within 25 % of the reading. |
| **3. Ventilate** | How much more fresh air would have kept the worst day below 1000 ppm, with 90 % probability? | Keep the people of that day, change only the fresh air, and compute the day again. |

A model always gives an answer to task 3. [Whether this answer can be used](#when-the-answer-can-be-used) depends on what the readings of the room can show.

## The model

<img src="report_sources/figures/sketch_office.png" width="640" alt="An office with three people: fresh air enters, mixes with the air of the room, and the same flow leaves">

*Fresh air enters, mixes with the air of the room, and the same flow leaves. Dots: CO₂. Small orange arrows: what the people add.*

The room is one well-mixed zone with one CO₂ level $C$:

```math
\frac{dC}{dt} = \lambda\,(C_\mathrm{out} - C) + g\,o(t)
```

| Symbol | Meaning |
|---|---|
| $\lambda$ | the fresh air, in room volumes per hour |
| $C_\mathrm{out}$ | the CO₂ level of the incoming air |
| $g$ | how fast people raise the level, in ppm per hour |
| $o(t)$ | 1 if the room is occupied and 0 if it is empty, or the number of people |

The fit gives a probability distribution for each unknown (NUTS in PyMC). Each day has its own $\lambda$ and $g$. Only the head count office has one value for all days.

## The data sets

Each folder holds one data set with its article, notebook, script, data and results. The code is the same in all folders. Only the settings change.

| Folder | Known about the people | Fitted | Predicted | Read |
|---|---|---|---|---|
| <a href="1_office"><img src="report_sources/figures/rooms_3d/office.jpg" width="170" alt="An office with three people"></a><br>[1_office](1_office) | occupied or empty | 2 to 10 February 2015 | 11 to 18 February 2015 | [article](1_office/office_report.pdf), [notebook](1_office/co2_room.ipynb) |
| <a href="2_office_swapped"><img src="report_sources/figures/rooms_3d/corridor.jpg" width="170" alt="The empty office at night with an open door"></a><br>[2_office_swapped](2_office_swapped) | occupied or empty | 11 to 18 February 2015 | 2 to 10 February 2015 | [article](2_office_swapped/swapped_weeks_report.pdf), [notebook](2_office_swapped/co2_swap.ipynb) |
| <a href="3_bedroom"><img src="report_sources/figures/rooms_3d/bedroom.jpg" width="170" alt="A bedroom with two people asleep"></a><br>[3_bedroom](3_bedroom) | occupied or empty | 6 days, January and February 2023 | the next 36 hours | [article](3_bedroom/bedroom_report.pdf), [notebook](3_bedroom/co2_bedroom.ipynb) |
| <a href="4_head_count"><img src="report_sources/figures/rooms_3d/count.jpg" width="170" alt="An office with three people at desks"></a><br>[4_head_count](4_head_count) | the number of people | 5 days, December 2017 | 10 January 2018 | [article](4_head_count/head_count_report.pdf), [notebook](4_head_count/co2_count.ipynb) |
| <a href="5_laboratory"><img src="report_sources/figures/rooms_3d/laboratory.jpg" width="170" alt="A laboratory with two people"></a><br>[5_laboratory](5_laboratory) | the number of people | 12 days, October and November 2025 | 3 later days | [article](5_laboratory/laboratory_report.pdf), [notebook](5_laboratory/co2_lab.ipynb) |

## The results

![The CO₂ level of each room, measured and in the model](report_sources/figures/all_rooms.png)

*The fitted and the predicted days of each data set. Grey: measured. Blue: the model with its 90 % band, cut at the top of each panel. Yellow: people in the room. Dotted red: 1000 ppm. Long gaps in the records are shortened.*

| Data set | 1. Fit: air changes per hour | 1. Fit: mean error | 2. Predict: within 25 % (flat line) | 3. Ventilate: more fresh air | Can I use the answer to task 3? |
|---|---|---|---|---|---|
| Office | 0.6 | 35 ppm | 52 % (42 %) | 96 m³/h | **Yes**, under the assumptions in the article |
| Office, swapped | not determined | 88 ppm | 24 % (19 %) | 58 m³/h | **No.** The sampler fails its checks. |
| Bedroom | 0.9 | 117 ppm | 84 % (59 %) | 156 m³/h | **No.** It needs almost four adults in a small bedroom. |
| Head count | 0.7 | 28 ppm | 96 % (79 %) | 34 m³/h | **Only as a range**, 28 to 70 m³/h |
| Laboratory | 2.1 | 65 ppm | 88 % (19 %) | 100 m³/h | **No.** The ventilation changes many times a day. |

The air changes are those of a typical day. The 52 % are from the first run, which the article describes. The saved draws in this repository give 53 %.

**A good prediction does not make the answer to task 3 reliable.** The bedroom and the laboratory are predicted well, but their answers cannot be used. The next section says why.

## When the answer can be used

Task 3 asks about a day that nobody measured: the same people, but more fresh air. Its answer depends most on the fresh air $\lambda$ that the room really had on that day, so the readings must show this value.

Not all readings do. In an occupied room with a constant level, twice the source with twice the fresh air gives the same level, so the readings show only the ratio $g/\lambda$. This is the problem of the [bedroom](3_bedroom). In the [laboratory](5_laboratory), the fresh air changes many times a day, and one value per day cannot describe it.

An empty room that still holds CO₂ from the people is different. Its level falls, and the speed of the fall gives $\lambda$. The [office](1_office) has such an evening on its worst day. A new record should therefore include the hours after the people have left, and a count of the people.

<img src="report_sources/figures/office_identify.png" width="480" alt="An empty room with four different rates of fresh air">

*An empty room with four different values of $\lambda$. Left: the level starts at that of the incoming air, and all four give the same line. Right: the level starts 1000 ppm higher, and each value gives its own curve.*

The details are in the [article on the office](1_office/office_report.pdf), Sections 5 and 7 to 9.

## Task 3 in one picture

![The worst day of the office as measured, and with more fresh air](animations/nine_february.gif)

*9 February 2015, the worst day of the office. Top: as measured. Bottom: the same people with 96 m³/h more fresh air. The dots show the CO₂, and the width of the arrows the air flow.*

This answer assumes that the room exchanged as much air during the day as in the evening. Only the evening shows $\lambda$ clearly. The errors of neighbouring readings are alike. If this is taken into account, the day needs 102 m³/h.

## Run the code

```
pip install -r requirements.txt
cd 1_office
python co2_room.py
```

This takes about ten seconds, because it reads the saved draws. Set `FIT = True` in the script to fit the model again.

## Where to find things

```
1_office/           an office: article, short version, notebook, script, checks, data, results
2_office_swapped/   the same office, fitted to the other week
3_bedroom/          a bedroom, with people at night
4_head_count/       an office where the number of people is known
5_laboratory/       a laboratory where the air flow is measured
animations/         two short films, and the code that draws them
report_sources/     the LaTeX files of the articles, and the code of all figures
DATA_SOURCES.md     where the data come from, and their licence
TOOLS.md            software and AI tools
```

## About

The project grew out of an assignment for a PhD application. The short version of the office article is from that assignment. The code is a simplified version of the code of that assignment.

The data are public, under CC BY 4.0 ([sources](DATA_SOURCES.md)). Author: Reza Khosravi. Tools: [TOOLS.md](TOOLS.md).
