import duckdb

con = duckdb.connect("funnel.db")
con.sql("""
WITH s AS (
  SELECT user_session,
    MAX((event_type='view')::INT) AS v,
    MAX((event_type='cart')::INT) AS c,
    MAX((event_type='purchase')::INT) AS p
  FROM events
  WHERE user_session IS NOT NULL
  GROUP BY 1
)
SELECT
  SUM(v) AS viewed,
  SUM(v*c) AS carted,
  SUM(v*c*p) AS purchased,
  ROUND(100.0*SUM(v*c)/SUM(v), 2) AS view_to_cart_pct,
  ROUND(100.0*SUM(v*c*p)/SUM(v*c), 2) AS cart_to_buy_pct
FROM s
""").show()