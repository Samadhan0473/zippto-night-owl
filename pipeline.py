"""Run: python pipeline.py <folder with raw CSV files>"""
import sqlite3, sys, re, pandas as pd
raw = sys.argv[1] if len(sys.argv) > 1 else 'raw'
db = sqlite3.connect(':memory:')
for table, f in [('raw_orders','orders'),('stores','stores'),('rider_cost','cost_rider_by_hour'),('experiment','experiment_assignment')]:
    pd.read_csv(f'{raw}/{f}.csv', dtype=str, keep_default_na=False).to_sql(table, db, index=False)
db.executescript(open('clean.sql').read())
out = ['# Answer table']
for block in re.split(r'(?m)^--(?=Q)', open('questions.sql').read())[1:]:
    title, sql = block.split('\n', 1)
    r = pd.read_sql(sql, db)
    head = '| ' + ' | '.join(r.columns) + ' |\n|' + '---|'*len(r.columns)
    rows = '\n'.join('| ' + ' | '.join(map(str, v)) + ' |' for v in r.astype(object).values.tolist())
    out.append(f'## {title}\n\n{head}\n{rows}\n\n```sql\n{sql.strip()}\n```')
    print(title, r.to_dict('records'))
open('ANSWERS.md','w').write('\n\n'.join(out))
for t in ['raw_orders','s1','s2','refunds','orders_clean']:
    print(t, db.execute(f'select count(*) from {t}').fetchone()[0])
cols = 'order_id,customer_id,store_id,city,ist,week,hr,night,post,grp,gmv,discount,refund,promised,delivered,cm'
d = pd.read_sql(f'select {cols} from orders_clean', db).round(2)
d.to_csv('data/orders_clean.csv.gz', index=False)
pd.read_csv(f'{raw}/experiment_assignment.csv').to_csv('data/assignment.csv.gz', index=False)
