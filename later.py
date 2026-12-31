import duckdb

con = duckdb.connect("funnel.db")
con.sql("""
WITH c AS (
  SELECT user_id, product_id, MIN(ts) AS cart_ts
  FROM events WHERE event_type='cart'
  GROUP BY 1,2
),
p AS (
  SELECT user_id, product_id, MAX(ts) AS buy_ts
  FROM events WHERE event_type='purchase'
  GROUP BY 1,2
)
SELECT COUNT(*) AS carted_items,
  COUNT(*) FILTER (WHERE p.buy_ts >= c.cart_ts) AS later_bought,
  ROUND(100.0*COUNT(*) FILTER (WHERE p.buy_ts >= c.cart_ts)/COUNT(*), 2) AS buy_pct
FROM c LEFT JOIN p USING (user_id, product_id)
""").show()