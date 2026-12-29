# Excel dashboards

[See the workbooks](https://themusamubarak.name.ng/excel.html)

| File | What it does |
|---|---|
| `africa.py`, `food.py`, `sales.py` | Build one workbook each, saved in `assets/excel` |
| `kit.py` | The shared look: cards, panels, charts and data sheets |
| `pivot.py` | Adds real PivotTables |
| `office.py` | Changes the drop-downs, refreshes the PivotTables and compares the results with separate calculations. Also takes the dashboard picture |
| `check_file.py` | Checks the file against the Office Open XML rules |
| `source/africa-original.xlsx` | The first version of the Africa workbook, with its World Bank download |

**Data:** World Bank, World Development Indicators (CC BY 4.0). World Food Programme, through the Humanitarian Data Exchange (CC BY-IGO). The sales data is made up.

The food workbook needs `wfp_food_prices_nga.csv`. See the [food prices README](../borno-yobe-food-prices/README.md).

## Questions to practise
- Why use the median and not the average for food prices?
- Why compare each market only with itself a year earlier?
- Why are missing years left blank instead of zero?
- How does `INDEX` with `MATCH` find a value? When would you use `XLOOKUP`?
- How does `COUNTIF` find an order that was typed in twice?
- What does a pivot table do that a formula does not, and the other way round?
- Nigeria's economy shrank in dollars but grew in real terms. How can both be true?
