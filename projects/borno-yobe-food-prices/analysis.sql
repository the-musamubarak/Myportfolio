-- Step 2. Each query answers one question. Table: prices(month, state, market, food, unit, price)
-- SQLite has no built-in median in every version, so we rank the prices and take the middle.

-- name: coverage
-- Which months can we trust? Count the markets reporting in each state.
SELECT month, state, COUNT(DISTINCT market) AS markets
FROM prices
GROUP BY month, state
ORDER BY month, state;

-- name: monthly
-- What was the typical price of each food each month? ('Both' joins the two states.)
WITH scoped AS (
  SELECT month, state, market, food, price FROM prices
  UNION ALL
  SELECT month, 'Both', market, food, price FROM prices
),
ranked AS (
  SELECT month, state, food, price,
         ROW_NUMBER() OVER (PARTITION BY month, state, food ORDER BY price) AS r,
         COUNT(*)     OVER (PARTITION BY month, state, food)                AS n
  FROM scoped
)
SELECT food, state, month, AVG(price) AS price, MAX(n) AS markets
FROM ranked
WHERE r IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY food, state, month
HAVING MAX(n) >= 4          -- fewer than 4 markets is too thin to call typical
ORDER BY food, state, month;

-- name: harvest
-- How do prices compare at the same time of year? September to November only,
-- so that normal seasonal changes do not mislead us.
WITH ranked AS (
  SELECT substr(month, 1, 4) AS year, food, unit, price,
         ROW_NUMBER() OVER (PARTITION BY substr(month, 1, 4), food ORDER BY price) AS r,
         COUNT(*)     OVER (PARTITION BY substr(month, 1, 4), food)                AS n
  FROM prices
  WHERE substr(month, 6, 2) IN ('09', '10', '11')
)
SELECT food, unit, year, AVG(price) AS price, MAX(n) AS prices_collected
FROM ranked
WHERE r IN ((n + 1) / 2, (n + 2) / 2) AND year >= '2023'
GROUP BY food, unit, year
ORDER BY food, year;

-- name: matched
-- Did prices really move, or did the survey just visit different markets?
-- Compare each market only with itself one year earlier.
WITH pairs AS (
  SELECT a.food, a.state, substr(a.month, 1, 4) AS year, a.price / b.price AS ratio
  FROM prices a
  JOIN prices b
    ON b.food = a.food AND b.market = a.market AND b.state = a.state
   AND b.month = (CAST(substr(a.month, 1, 4) AS INTEGER) - 1) || substr(a.month, 5)
  WHERE substr(a.month, 6, 2) IN ('09', '10', '11') AND a.month >= '2025'
),
scoped AS (
  SELECT food, state, year, ratio FROM pairs
  UNION ALL
  SELECT food, 'Both', year, ratio FROM pairs
),
ranked AS (
  SELECT food, state, year, ratio,
         ROW_NUMBER() OVER (PARTITION BY food, state, year ORDER BY ratio) AS r,
         COUNT(*)     OVER (PARTITION BY food, state, year)                AS n
  FROM scoped
)
SELECT food, state, year, (AVG(ratio) - 1) * 100 AS change_pct, MAX(n) AS pairs
FROM ranked
WHERE r IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY food, state, year
ORDER BY food, state, year;

-- name: markets
-- Where is each food cheapest now? Average of the last three months in each market.
SELECT food, state, market, AVG(price) AS price, COUNT(*) AS months, MAX(month) AS latest
FROM prices
WHERE month > (SELECT strftime('%Y-%m', MAX(month) || '-01', '-3 months') FROM prices)
GROUP BY food, state, market
HAVING COUNT(*) >= 2
ORDER BY food, price;
