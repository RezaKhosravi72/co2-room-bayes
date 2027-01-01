# The sources of the articles

[← All data sets](../README.md)

| File or folder | What it is |
|---|---|
| `*_report.tex` | the five articles in LaTeX. `report_style.tex` holds the layout, and `the_model.tex` is a section that three of them share |
| [report_numbers.py](report_numbers.py) | prints the numbers of the articles from the saved draws |
| [figures/](figures) | the figures as PNG, and as PDF in `figures/pdf` |
| [figures/src/](figures/src) | the code of the figures. [build_all.sh](figures/src/build_all.sh) draws all of them again |
| [figures/src/rooms_3d/](figures/src/rooms_3d) | the rooms in 3D. `render_rooms.py` draws them in Chrome, and the `diagram_*.tex` files add the words |

To build one article, run `tectonic office_report.tex` in this folder.

The short version, `office_report_condensed.pdf`, has no LaTeX file here. Its four figures are `figures/fig1_fit.png` to `figures/fig4_note.png`.
