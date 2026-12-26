# RetailSync | Which orders and stock items need review?

[![View Dashboard](https://img.shields.io/badge/View_Dashboard-00796B?style=for-the-badge&logo=github&logoColor=white)](https://poorani-muthu.github.io/RetailSync/)
 
[Power BI source](case/powerbi/RetailSync.pbip) · [SQL](case/controls.sql) · [Order exceptions](case/outputs/Exceptions.csv) · [Original ETL project](ENGINEERING.md)

**Start in the South warehouse.** Select Inventory → Position → Below and export the two affected products. Check open deliveries and confirm physical stock before raising a purchase request. Product 0089 accounts for 88.4% of the indicative cost despite having the smaller unit gap.

| SKU | Category | On hand | Reorder point | Gap | Indicative cost in INR |
|---|---|---:|---:|---:|---:|
| PROD0089 | Home | 176 | 420 | 244 | 1,155,771.88 |
| PROD0141 | Apparel | 107 | 486 | 379 | 151,103.51 |

## Decisions from four views

1. **Order checks.** Of 10,050 rows, remove 50 identical copies and hold 278 additional orders. Missing amounts explain 150 holds. The 9,722 remaining orders form the reporting population.
2. **Order outcomes.** 6,840 orders were completed. Among all eligible orders, 477 were returned (4.91%). Compare category rates against volumes before investigating product issues.
3. **Inventory.** Across 200 SKUs, two sit below the trigger. Closing a gap of 623 units at the listed cost would require about INR 1.31 million. The snapshot has no supplier lead times, outstanding purchase orders or quantities sold. A reorder point alone cannot determine the optimal purchase or days of cover.
4. **Pending orders.** Screen 1,478 pending orders across 472 accounts. Verify 16 suspended and 63 inactive accounts and ask finance to review three active accounts with pending value above the listed limit. No receivable balances or payment history are available to establish default risk.

## Reproduce

Use Python 3.11 or later. Run `python case/run.py` from the repository root to reproduce five CSVs and the standalone HTML. The 18 checks include four comparisons with the embedded Power BI snapshot. Open `case/powerbi/RetailSync.pbip` in Power BI Desktop and refresh. The four tables are independent analytical views. The PBIP is a fixed snapshot of the shipped data. Replacing inputs requires updating the model and test baselines.

The source is this repository's simulated SAP-style orders, D365-style stock and ERP customer extract under data/raw. The analysis runs independently of the older Spark and Airflow demo. Keep the provided extract to reproduce these numbers. Running the original generator can change it.

## Definitions and limits

- Each order has one disposition. Check duplicate copies, missing amount, amount of at least one million, missing date, missing customer and missing product in order. The large-value rule is an illustrative review threshold. Conflicting copies cause validation to stop.
- Completed order value sums eligible completed amounts. It excludes pending, cancelled and returned orders. The return denominator includes all eligible statuses.
- Stock cost uses max(reorder point minus stock, 0) times unit cost at SKU level. Inventory is counted once per SKU. No inventory totals are joined onto order lines.
- The credit screen groups pending order value per account and compares it with the recorded limit. Account status takes priority. Both rules are prompts for human review.
- The data is synthetic. INR is an assumed reporting currency. All figures describe this demonstration. No realised savings, prevented losses or production migrations are claimed.
