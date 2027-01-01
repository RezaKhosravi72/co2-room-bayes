# The sources of the reports

[← All data sets](../README.md)

| File or folder | What it is |
|---|---|
| `*_report.tex` | the five reports in LaTeX. `report_style.tex` holds the layout, and `the_model.tex` and `four_topics.tex` are shared sections |
| [report_numbers.py](report_numbers.py) | prints the numbers of the reports from the saved draws |
| [figures/](figures) | the figures as PNG, and as PDF in `figures/pdf` |
| [figures/src/](figures/src) | the code of the figures. [build_all.sh](figures/src/build_all.sh) draws all of them again |

To build one report, run `tectonic office_report.tex` in this folder.

The condensed office report has no LaTeX file here. Its four figures are `figures/fig1_fit.png` to `figures/fig4_note.png`.
