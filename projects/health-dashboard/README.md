# Nigeria health dashboard

[Open the dashboard](https://themusamubarak.name.ng/health-dashboard.html)

- `update.py` fetches WHO's figures, checks them and saves `assets/data/health.json`
- `.github/workflows/update-health-data.yml` runs it on the 3rd of each month
- `assets/js/health.js` builds the five pages, and `assets/js/charts.js` draws the charts

Data: World Health Organization, through the Humanitarian Data Exchange, and WHO's COVID-19 file.

The text under "What I found" and "Limits" on the page is written by hand. Check it when WHO revises its data.

## Questions to practise
- Tuberculosis cases rose four times. Why is that good news?
- Why do low COVID numbers not mean there is little COVID?
- Why does the script stop when the new file has less data than the old one?
- WHO and the World Bank give different life expectancy figures. Which would you use, and why?
- What is the difference between an estimated case and a reported case?
