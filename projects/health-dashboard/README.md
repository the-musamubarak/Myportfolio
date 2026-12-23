# Nigeria health dashboard

[Open the dashboard](https://themusamubarak.name.ng/health-dashboard.html)

| File | What it does |
|---|---|
| `update_states.py` | Fetches 30 survey measures for 36 states, the FCT, six zones and Nigeria. Saves `assets/data/health-states.json` |
| `update.py` | Fetches WHO's yearly and COVID figures. Saves `assets/data/health.json` |
| `.github/workflows/update-health-data.yml` | Runs both on the 3rd of each month |
| `assets/js/health.js` | Filters, cards, charts, table, downloads and pictures |
| `assets/js/health-map.js` | The 3D map |
| `assets/js/charts.js` | Line and bar charts |

**Data:** The DHS Program through the Humanitarian Data Exchange (CC BY-ND 4.0, published values unchanged), the World Health Organization, and United Nations state borders (CC BY-IGO).

**Libraries:** [three.js](https://threejs.org) 0.188.0 (only the parts used) and [html-to-image](https://github.com/bubkoo/html-to-image), both MIT. The Montserrat font is under the SIL Open Font License.

The borders file was made once from the UN file: `npx mapshaper adm1.json -simplify 5% keep-shapes -clean -o precision=0.001`

The "About the data" text is written by hand. Check it when new surveys arrive.

## Questions to practise
- Why are there no figures for 2016 or 2022?
- Why does the malaria page stop at 2021 when the vaccine page reaches 2025?
- A state moved by 0.5 points. Is that a real change? Why does the dashboard say "Little change"?
- Why do some figures have a star?
- Why is there no state filter for tuberculosis and COVID-19?
- Survey and WHO figures differ. Which would you use, and why?
- Imo's child malnutrition is almost zero in 2025. What would you check before using that figure?
