# Can Nigeria's electricity supply support electric vehicles?

Model, data and charts for an independent research paper by Musa Mubarak Abdulaziz, December 2026. Not peer reviewed.

- `model.py`: all calculations. Run `python model.py` here (needs pandas and numpy). It writes `data/results.json` and `data/countries.csv`.
- `charts.js` and `render.js`: the figures, drawn with D3. Run `npm install d3@7 topojson-client world-atlas playwright` in a folder, then `node render.js <that folder>`.
- `data/generation.csv`: electricity generation from Our World in Data and Ember.
- `data/nerc_monthly_2025.csv`: read from Figures 11 and 12 of the Nigerian Electricity Regulatory Commission's 2025 annual report.

Charging patterns are simulated from stated assumptions, not measured. Vehicle counts are from 2018.
