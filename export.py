import duckdb

con = duckdb.connect("funnel.db")

con.sql("""
CREATE TEMP TABLE items AS
WITH c AS (
  SELECT user_id, product_id, MIN(ts) AS cart_ts, arg_min(price, ts) AS price
  FROM events WHERE event_type='cart' GROUP BY 1,2
),
p AS (
  SELECT user_id, product_id, MAX(ts) AS buy_ts
  FROM events WHERE event_type='purchase' GROUP BY 1,2
),
r AS (
  SELECT user_id, product_id, MAX(ts) AS remove_ts
  FROM events WHERE event_type='remove_from_cart' GROUP BY 1,2
)
SELECT price,
  CASE WHEN p.buy_ts >= c.cart_ts THEN 'bought'
       WHEN r.remove_ts >= c.cart_ts THEN 'removed, not bought'
       ELSE 'left without removing' END AS outcome
FROM c
LEFT JOIN p USING (user_id, product_id)
LEFT JOIN r USING (user_id, product_id)
""")

con.sql("""
WITH s AS (
  SELECT user_session,
    MAX((event_type='view')::INT) AS v,
    MAX((event_type='cart')::INT) AS c,
    MAX((event_type='purchase')::INT) AS p
  FROM events WHERE user_session IS NOT NULL GROUP BY 1
)
SELECT SUM(v)::BIGINT AS viewed, SUM(v*c)::BIGINT AS carted,
  SUM(v*c*p)::BIGINT AS purchased
FROM s
""").write_csv("funnel.csv")

con.sql("""
SELECT
  CASE WHEN price <= 0 THEN '0: bad data'
       WHEN price < 5 THEN '1: under 5'
       WHEN price < 10 THEN '2: 5 to 10'
       WHEN price < 20 THEN '3: 10 to 20'
       ELSE '4: 20+' END AS price_band,
  COUNT(*) AS carted_items,
  ROUND(100.0*COUNT(*) FILTER (WHERE outcome='bought')/COUNT(*), 2) AS buy_pct
FROM items GROUP BY 1 ORDER BY 1
""").write_csv("price.csv")

con.sql("""
SELECT outcome, COUNT(*) AS items FROM items GROUP BY 1
""").write_csv("outcome.csv")

con.sql("""
WITH m AS (
  SELECT DISTINCT user_id, date_trunc('month', ts) AS mth
  FROM events WHERE event_type='purchase'
),
f AS (SELECT user_id, MIN(mth) AS cohort FROM m GROUP BY 1),
t AS (
  SELECT cohort, date_diff('month', cohort, mth) AS month_no, COUNT(*) AS users
  FROM m JOIN f USING (user_id) GROUP BY 1,2
)
SELECT strftime(cohort, '%Y-%m') AS cohort, month_no, users,
  ROUND(100.0*users/MAX(users) OVER (PARTITION BY t.cohort), 2) AS retention_pct
FROM t ORDER BY 1,2
""").write_csv("retention.csv")

print("done")