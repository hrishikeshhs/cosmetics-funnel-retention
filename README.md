# cosmetics-funnel-retention# Where do cosmetics shoppers drop off?

Funnel and retention analysis using Python, DuckDB (SQL) and Power BI.

- 2.49% session conversion (view, cart, purchase)
- 43% of carted user-product pairs removed and not bought
- 8.5-9.8% next-month repeat buying (Nov-Jan cohorts)

Data: https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop
## Recommendation
Test a reminder for items removed from the cart.

- Why: 43% of carted user-product pairs were removed and not bought.
- Test: randomly split these users. Send one group a reminder and the other nothing.
- Measure: purchase rate of the removed item within 7 days.
- Limit: the data does not show why people removed items.
