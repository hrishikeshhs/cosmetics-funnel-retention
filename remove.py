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
),
r AS (
  SELECT user_id, product_id, MAX(ts) AS remove_ts
  FROM events WHERE event_type='remove_from_cart'
  GROUP BY 1,2
)
SELECT
  CASE WHEN p.buy_ts >= c.cart_ts THEN 'bought'
       WHEN r.remove_ts >= c.cart_ts THEN 'removed, not bought'
       ELSE 'left without removing' END AS outcome,
  COUNT(*) AS items,
  ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (), 2) AS pct
FROM c
LEFT JOIN p USING (user_id, product_id)
LEFT JOIN r USING (user_id, product_id)
GROUP BY 1
ORDER BY items DESC
""").show()