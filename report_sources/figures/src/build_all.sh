#!/bin/sh
# Draw all figures again, from the saved draws. Needs the Python packages of requirements.txt, tectonic and pdftoppm.
set -e
cd "$(dirname "$0")"
python draw_office.py
python draw_rooms.py
python draw_swap.py
python draw_overview.py
# The pictures of the rooms are in ../rooms_3d. To draw them again (needs playwright and Chrome): python rooms_3d/render_rooms.py
for name in room room_night room_bedroom room_count room_laboratory four_rooms step levels three_steps; do
    tectonic -o ../pdf "diagram_$name.tex"
    pdftoppm -r 220 -png -singlefile "../pdf/diagram_$name.pdf" "../diagram_$name"
done
