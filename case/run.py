import csv,sqlite3,json
from pathlib import Path
from decimal import Decimal
root=Path(__file__).resolve().parents[1]
base=root/'case'
db=sqlite3.connect(':memory:')
db.row_factory=sqlite3.Row
def check(ok,label):
 if not ok:raise ValueError(label)
 print('PASS',label)
def val(sql):return db.execute(sql).fetchone()[0]
for name,file in [('orders','sap_sales_orders'),('inventory','d365_inventory'),('customers','erp_customers')]:
 with (root/'data/raw'/(file+'.csv')).open(encoding='utf-8-sig',newline='') as f:
  c=csv.reader(f);cols=next(c)
  if not all(s.isidentifier() for s in cols): raise ValueError('Bad header')
  db.execute('create table '+name+'('+','.join(x+(' numeric' if x in ('unit_cost','stock_qty','reorder_point','credit_limit') else ' text') for x in cols)+')')
  db.executemany('insert into '+name+' values ('+','.join('?' for _ in cols)+')',c)
check(val('select count(*) from orders')==10050,'Source rows')
check(val('select count(distinct order_id) from orders')==10000,'Unique orders')
check(val('select count(*) from (select distinct * from orders)')==10000,'No conflicting duplicates')
for t,k,n in [('inventory','product_id',200),('customers','customer_id',500)]:
 check(val(f'select count(*)=count(distinct {k}) and count(*)={n} from {t}'),t+' keys')
db.executescript((base/'controls.sql').read_text())
check(val('select sum(RowN) from Audit')==10050,'No join inflation')
check(val('select sum(CopyN) from Audit')==50,'Extra copies')
check(val('select sum(RowN-GoodN-CopyN-HoldN) from Audit')==0,'Mutually exclusive dispositions')
check(val('select sum(OrderN) from Sales')==val('select sum(GoodN) from Audit'),'Accepted population')
check(val('select round(sum(AmountN)*100) from Sales')==val("select sum(cents) from review where reason='Accepted' and status='completed'"),'Completed value')
check(val('select sum(PendingN) from Accounts')==val("select count(*) from review where reason='Accepted' and status='pending'"),'Pending orders')
check(val('select count(*) from Stock')==200,'SKU grain')
check(val('select sum(GapN) from Stock')==sum(max(0,r[0]-r[1]) for r in db.execute('select reorder_point,stock_qty from inventory')),'Reorder gaps')
check(val('select round(sum(FillN)*100) from Stock')==sum(max(0,a-b)*int(Decimal(str(c))*100) for a,b,c in db.execute('select reorder_point,stock_qty,unit_cost from inventory')),'Cost at trigger')
data={}
for t in ['Audit','Sales','Stock','Accounts','Exceptions']:
 rows=[dict(x) for x in db.execute("select order_id,reason,region,status from review where reason!='Accepted' order by reason,order_id" if t=='Exceptions' else 'select * from '+t)]
 with (base/'outputs'/(t+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 if t!='Exceptions':data[t]=rows
html=(base/'template.html').read_text(encoding='utf8').replace('__DATA__',json.dumps(data,ensure_ascii=True).replace('</','<\\/'))
(root/'docs/index.html').write_text(html,encoding='utf8')
model=base/'powerbi/RetailSync.SemanticModel/model.bim'
if model.exists():
 for t in json.loads(model.read_text(encoding='utf8'))['model']['tables']:
  e=t['partitions'][0]['source']['expression']
  rows=[json.loads('['+l.strip().rstrip(',')[1:-1]+']') for l in e[2:-4]]
  check(rows==[list(r.values()) for r in data[t['name']]],t['name']+' matches Power BI snapshot')
print('Complete. Open docs/index.html')
