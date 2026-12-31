import duckdb

con = duckdb.connect("funnel.db")
con.sql("""
CREATE OR REPLACE TABLE events AS
SELECT *, CAST(substr(event_time::VARCHAR,1,19) AS TIMESTAMP) AS ts
FROM read_csv_auto('data/*.csv')
""")

con.sql("""
SELECT event_type, COUNT(*) AS n, COUNT(DISTINCT user_id) AS users
FROM events
GROUP BY 1
ORDER BY n DESC
""").show()