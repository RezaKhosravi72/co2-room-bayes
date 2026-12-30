# CO₂ in a room: a small Bayesian model

How much more fresh air keeps an office below 1000 ppm of CO₂? The model answers from the CO₂ readings and a record of when people were in the room.

![The worst day as measured, and the same day with more fresh air](animations/nine_february.gif)

*The worst day. Top: as measured. Bottom: the same people with 96 m³/h more fresh air.*

## The model

$$\frac{dC}{dt} = \lambda\,(C_\mathrm{out} - C) + g\,o(t)$$

Fresh air at the level $C_\mathrm{out}$ enters at the rate $\lambda$. People add CO₂ at the rate $g$ while the room is occupied, $o(t) = 1$. Each day has its own $\lambda$ and $g$, and the posterior is sampled with NUTS in PyMC.

## The answer

1. On a typical day the level approaches about **1190 ppm**, so a full working day is likely to cross 1000 ppm.
2. The worst day needs **1.32 more air changes per hour** (96 m³/h) to stay below 1000 ppm with 90 % probability. With correlated errors it needs 1.40 (102 m³/h). Both assume the same ventilation by day as in the evening.
3. In a new week the model is only a little better than a flat line: 52 against 42 % of the readings are within 25 %.

![A weekend of the new week, measured and in the model](animations/new_week.gif)

*Why the new week is hard. Top: in the empty room the measured level rises. Bottom: in the model it can only fall.*

## Run it

```
pip install -r requirements.txt
python co2_room.py
```

This takes about ten seconds, because it reads the saved draws. Set `FIT = True` to fit again. The notebooks hold the same code, one for each room.

## Read more

1. [The submitted report](reports/1_submitted_report.pdf): three pages
2. [The office](reports/2_office_report.pdf): derivations, priors, checks and limits
3. [Three other rooms](reports/3_three_other_rooms_report.pdf): where the same model works, and where it does not
4. [The two weeks swapped](reports/4_swapped_weeks_report.pdf): a fit that fails, and how to notice it

This is a simplified version of code that I wrote for an assignment in a PhD application. The data are public (CC BY 4.0, [sources](data/SOURCES.md)).

Author: Reza Khosravi. Tools: [TOOLS.md](TOOLS.md).
