import duckdb

con = duckdb.connect("funnel.db")
con.sql("""
WITH c AS (
  SELECT user_id, product_id, MIN(ts) AS cart_ts, arg_min(price, ts) AS price
  FROM events WHERE event_type='cart'
  GROUP BY 1,2
),
p AS (
  SELECT user_id, product_id, MAX(ts) AS buy_ts
  FROM events WHERE event_type='purchase'
  GROUP BY 1,2
)
SELECT
  CASE WHEN price <= 0 THEN '0: bad data'
       WHEN price < 5 THEN '1: under 5'
       WHEN price < 10 THEN '2: 5 to 10'
       WHEN price < 20 THEN '3: 10 to 20'
       ELSE '4: 20+' END AS price_band,
  COUNT(*) AS carted_items,
  ROUND(100.0*COUNT(*) FILTER (WHERE p.buy_ts >= c.cart_ts)/COUNT(*), 2) AS buy_pct
FROM c LEFT JOIN p USING (user_id, product_id)
GROUP BY 1
ORDER BY 1
""").show()