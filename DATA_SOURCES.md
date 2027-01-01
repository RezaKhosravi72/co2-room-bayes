# The data

| File | Room | Source | Licence |
|---|---|---|---|
| `datatest.txt`, `datatraining.txt`, `datatest2.txt` | office, February 2015 | Candanedo, *Occupancy Detection*, UCI Machine Learning Repository, [doi:10.24432/C5X01N](https://doi.org/10.24432/C5X01N) | CC BY 4.0 |
| `count.csv` | office with a head count, December 2017 and January 2018 | Singh and Chaudhari, *Room Occupancy Estimation*, UCI Machine Learning Repository, [doi:10.24432/C5P605](https://doi.org/10.24432/C5P605) | CC BY 4.0 |
| `bedroom.csv` | bedroom, January and February 2023 (room 13 of 16) | Andersen, Johra, Marszal-Pomianowska, Heiselberg and Knudsen, *Dataset of room-level indoor environmental quality measurements and occupancy ground truth for five residential apartments in Denmark*, Zenodo, [doi:10.5281/zenodo.10761326](https://doi.org/10.5281/zenodo.10761326) | CC BY 4.0 |
| `lab.csv`, `lab_test.csv` | small laboratory, October and November 2025 (from `training_data_2` and `ventilation_test`) | Mikala, Xu and Huotari, *Indoor occupancy ground truth dataset with variable ventilation*, Zenodo, [doi:10.5281/zenodo.18299691](https://doi.org/10.5281/zenodo.18299691) | CC BY 4.0 |

**What was changed.** Rows and columns were selected. No value, column name or time format was changed.

**The columns that the model uses**

| File | Time | CO₂ (ppm) | People |
|---|---|---|---|
| office | `date` | `CO2` | `Occupancy`: 1 if the room is occupied, 0 if it is empty |
| `count.csv` | `Date`, `Time` | `S5_CO2` | `Room_Occupancy_Count`: the number of people |
| `bedroom.csv` | `datetime`, the day comes first | `indoor_co2_concentration` | `occupancy_ground_truth`: 1 or 0 |
| `lab.csv`, `lab_test.csv` | `time` | `Room CO2 (ppm)` | `Occupant count`: the number of people |

**The volumes.** The office has 72.3 m³ and the laboratory 21.9 m³. For the other two rooms the source gives only the floor area. Their heights, 3 m and 2.5 m, are guesses.

**The papers on the data**

- L. M. Candanedo, V. Feldheim, Accurate occupancy detection of an office room from light, temperature, humidity and CO₂ measurements using statistical learning models, *Energy and Buildings* 112 (2016) 28–39.
- A. P. Singh et al., IEEE Globecom Workshops, 2018 (the office with a head count).
- K. H. Andersen et al., Exploring occupant detection model generalizability for residential buildings using supervised learning with IEQ sensors, *Building and Environment* (2024) 111319.
