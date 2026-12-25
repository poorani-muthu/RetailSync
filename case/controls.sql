-- The original generator appends identical records. Reject conflicting copies in Python.
CREATE VIEW review AS
WITH ranked AS (
 SELECT *,ROW_NUMBER() OVER(PARTITION BY order_id ORDER BY rowid) seq FROM orders
)
SELECT o.order_id,o.product_id,o.customer_id,o.order_date,o.status,o.region,
 CAST(ROUND(o.amount*100) AS INTEGER) cents,i.category,c.account_status,c.segment,c.credit_limit,
 CASE WHEN seq>1 THEN 'Duplicate copy'
      WHEN o.amount='' THEN 'Missing amount'
      WHEN o.amount+0>=1000000 THEN 'Large amount'
      WHEN o.order_date='' THEN 'Missing date'
      WHEN c.customer_id IS NULL THEN 'Unknown customer'
      WHEN i.product_id IS NULL THEN 'Unknown SKU'
      ELSE 'Accepted' END reason
FROM ranked o LEFT JOIN inventory i USING(product_id) LEFT JOIN customers c USING(customer_id);
CREATE VIEW Audit AS
SELECT region Region,reason Reason,count(*) RowN,sum(reason='Accepted') GoodN,
 sum(reason='Duplicate copy') CopyN,sum(reason NOT IN ('Accepted','Duplicate copy')) HoldN
FROM review GROUP BY region,reason;
CREATE VIEW Sales AS
SELECT region Region,category Category,substr(order_date,1,7) Period,count(*) OrderN,
 sum(status='completed') DoneN,sum(status='returned') ReturnN,
 sum(CASE WHEN status='completed' THEN cents ELSE 0 END)/100.0 AmountN
FROM review WHERE reason='Accepted' GROUP BY region,category,substr(order_date,1,7);
CREATE VIEW Stock AS
WITH q AS (SELECT *,max(reorder_point-stock_qty,0) gap FROM inventory)
SELECT product_id SKU,warehouse Depot,category Category,stock_qty UnitsN,reorder_point TriggerN,
 CASE WHEN gap>0 THEN 'Below' ELSE 'At or above' END Position,
 CAST(gap>0 AS INTEGER) FlagN,gap GapN,round(gap*unit_cost,2) FillN,round(stock_qty*unit_cost,2) ValueN
FROM q ORDER BY FillN DESC;
CREATE VIEW Accounts AS
WITH q AS (SELECT customer_id,account_status,segment,credit_limit,count(*) n,sum(cents) amount
 FROM review WHERE reason='Accepted' AND status='pending' GROUP BY customer_id,account_status,segment,credit_limit)
SELECT customer_id Account,segment Segment,account_status State,
 CASE WHEN account_status='Suspended' THEN 'Suspended'
 WHEN account_status='Inactive' THEN 'Inactive'
 WHEN amount>100*credit_limit THEN 'Limit check' ELSE 'Routine' END Priority,
 n PendingN,amount/100.0 OpenN,credit_limit LimitN,CAST(amount>100*credit_limit AS INT) OverN,
 CAST(account_status!='Active' OR amount>100*credit_limit AS INT) ReviewN
FROM q ORDER BY ReviewN DESC,OpenN DESC;
