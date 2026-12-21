# Rebuild this project yourself

Work through these in order. Write your own version first, then compare it with the files here.

## 1. Look at the raw data
Open the CSV in Excel or pandas. Answer:
- How many rows, states, markets and foods are there?
- Which states have prices after November 2023? (This is why the project covers two states.)
- Pick one food. Which units does it use?

## 2. Clean it (`clean.py`)
- Keep retail prices for Borno and Yobe from 2019.
- Convert each price to one unit. Example: 2,700 naira for 2.7 kg is 1,000 naira per kg.
- Find strange prices. Look at sugar in late 2024 and milk in mid 2022.

**Be ready to explain:** why the middle price (median) and not the average? Why a limit of 3 times?

Check: you should have 26,157 clean rows from 45 markets if you use the file updated on 29 November 2026.

## 3. Ask questions in SQL (`analysis.sql`)
Try each before reading the answer:
- How many markets reported each month?
- What was the median price of local rice each month?
- How did September to November 2025 compare with the same months in 2024?
- Did each market's own price change, or did the survey visit different markets?

**Be ready to explain:** what `ROW_NUMBER() OVER (PARTITION BY ...)` does, and what a self join is.

Check: sorghum changed by about -56% from 2024 to 2025, then +13% from 2025 to 2026.

## 4. Build it in Power BI
- Get data > Text/CSV > `clean_prices.csv` (made by `clean.py`).
- Create a date column from `month`, then a proper date table.
- Measures to start with:

```
Median Price = MEDIAN ( prices[price] )
Price Last Year = CALCULATE ( [Median Price], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
Change % = DIVIDE ( [Median Price] - [Price Last Year], [Price Last Year] )
```

- Add a line chart by month, slicers for food and state, and a table of markets.
- This `Change %` compares all markets, so it will not exactly match the SQL, which compares
  each market with itself. Explain that difference in an interview.

## 5. Challenge the findings
- Do the results change if the limit is 2 times or 4 times?
- Are Borno and Yobe different from each other?
- What would you need to say *why* prices changed?
- Rewrite the findings on the website in your own words.
