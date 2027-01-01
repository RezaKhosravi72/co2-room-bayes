#!/bin/sh
# Draw all figures again, from the saved draws. Needs the Python packages of requirements.txt, tectonic and pdftoppm.
set -e
cd "$(dirname "$0")"
python draw_office.py
python draw_rooms.py
python draw_swap.py
python draw_overview.py
# The pictures of the rooms are in ../rooms_3d. To draw them again (needs playwright and Chrome): python rooms_3d/render_rooms.py
for name in sketch_office sketch_corridor sketch_bedroom sketch_count sketch_laboratory diagram_four_rooms diagram_step diagram_levels diagram_three_steps; do
    tectonic -o ../pdf "$name.tex"
    pdftoppm -r 300 -png -singlefile "../pdf/$name.pdf" "../$name"
done
