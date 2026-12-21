# Food prices in Borno and Yobe

Which foods became affordable again after the 2024 price rise, and did it last?

- [Analysis](https://themusamubarak.name.ng/food-prices.html)
- [Price tracker](https://themusamubarak.name.ng/food-price-tracker.html)

## Run it
1. Install pandas: `pip install pandas`
2. Download the "Nigeria - Food Prices" CSV from
   https://data.humdata.org/dataset/wfp-food-prices-for-nigeria into this folder.
3. `python clean.py wfp_food_prices_nga.csv`
4. `python build.py`

`clean.py` cleans the data, `analysis.sql` answers the questions, and `build.py` runs the SQL
and writes the website's data file. A newer download will give newer results, so the numbers
in the written analysis must then be checked again.

Data: World Food Programme, through the Humanitarian Data Exchange, CC BY-IGO.
The step-by-step walkthrough is in [GUIDE.md](GUIDE.md).
