# Live economy dashboard

[Open the dashboard](https://themusamubarak.name.ng/economy-dashboard.html)

Compares Nigeria, Ghana, Kenya, South Africa and Egypt using figures fetched when the page opens.

- `assets/js/economy.js` gets the data and draws every chart (no chart library)
- `assets/data/economy.json` is a saved copy, shown if a live service cannot be reached
- `snapshot.py` refreshes that copy: `python projects/economy-dashboard/snapshot.py`

Data: World Bank, World Development Indicators (CC BY 4.0), and Exchange Rate API.

The figures under "What I found" on the page are written by hand. Check them again when the
World Bank revises its data.

## Questions to practise
- Why can an economy grow and still be smaller in US dollars?
- Why does the page check that the live data is complete before using it?
- Why start the "size" chart at 100 instead of showing dollars?
- How would you build the same measures in Power BI? (Get data > Web, with the World Bank address.)
