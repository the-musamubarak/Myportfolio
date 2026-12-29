# Practice before an interview

Open each workbook next to this page and find the formula it talks about.

## Accounting (Monthly-Accounts.xlsx)
- **Why does a balance sheet always balance?** Every posting has a debit and an equal credit. Adding up equal pairs always gives two equal sides. See `Model`, row 31: every total is 0.
- **How is profit different from cash?** A sale counts as profit on the day of the invoice. Cash arrives only when the customer pays. Buying stock and repaying a loan use cash but are not costs in the profit and loss.
- **The company made a profit from January to November, so why did the bank balance fall?** Customers owed more, more stock was bought, and it bought a motorcycle and repaid part of a loan.
- **What is gross margin?** Sales minus the cost of the goods sold, as a share of sales.
- **What is depreciation?** The cost of equipment spread over the years it is used. No cash leaves the bank when it is recorded, so the cash flow adds it back.
- **What does the current ratio say?** How many naira of short-term assets there are for each naira owed to suppliers.
- **Why group unpaid invoices by age?** The older a debt is, the less likely it is to be paid.
- **How were double postings found?** `COUNTIFS` counts how often a voucher and account have appeared so far. A count above 1 is a repeat.

## Project monitoring (Project-Monitoring.xlsx)
- **What is the difference between an output and an outcome?** An output is what the project did, such as people trained. An outcome is what changed, such as families eating three meals a day.
- **Why compare with the target to date?** Comparing with the final target would make every young project look late.
- **Can you add up the people reached?** Only as attendances. One person can join several activities.
- **Do the survey results prove the project worked?** No. Other things may have changed too. You would need a similar group that did not take part.
- **What would you do about start-up grants in Borno?** Ask the team why, check whether money or approvals are late, then agree a new date or move the target.

## Staff (Staff-Report.xlsx)
- **How is turnover worked out?** People who left, divided by the average number of staff at the start and end of the year.
- **Why the middle pay (median) and not the average?** A few very high salaries pull an average up.
- **How is the number of staff on any date found?** `COUNTIFS` counts people who started on or before the date and had not left by then.
- **Does the pay chart prove unfair pay?** No. It compares people at the same level, but not their experience or department. It shows where to look.
- **Why no names?** Staff data is private. IDs are enough for the analysis.

## Africa, food prices and sales
- **Why the median for food prices?** One market with an odd price would pull an average.
- **Why compare each market with itself a year earlier?** Otherwise a change in which markets reported would look like a change in price.
- **Why are missing years blank and not zero?** Zero is a value. Blank means nobody measured it.
- **Nigeria's economy shrank in dollars but grew in real terms. How?** The naira lost value against the dollar, while the amount produced still rose.
- **`INDEX` and `MATCH`, or `XLOOKUP`?** `MATCH` finds the position and `INDEX` returns the value there. `XLOOKUP` does both, but needs Excel 2021 or Microsoft 365.
- **When is a pivot table better than formulas?** For quick questions about new data. Formulas are better for a fixed report that must update by itself.

## Rebuild these yourself
1. Copy `Raw Data` from the sales workbook into a new file. Clean the names with `TRIM` and a lookup list, and the prices with `SUBSTITUTE` and `VALUE`.
2. Make it a table with Ctrl+T, then insert a pivot table of sales by city and category.
3. Add a drop-down with Data Validation, and a `SUMIFS` that follows it.
4. Add one chart that reads the `SUMIFS` results.
5. Do the same cleaning in Power Query, and compare the totals.
