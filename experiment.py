"""Experiment readout + 4-week forecast. Run after pipeline.py"""
import pandas as pd, numpy as np
from scipy import stats
d = pd.read_csv('data/orders_clean.csv.gz', parse_dates=['ist'])
u = pd.read_csv('data/assignment.csv.gz').set_index('customer_id')
p = d[d.post == 1]; n = p[p.night == 1]
def add(name, s): u[name] = s.reindex(u.index).fillna(0)
add('pre_orders', d[d.post == 0].groupby('customer_id').size())
add('night_orders', n.groupby('customer_id').size())
add('converted', (u.night_orders > 0).astype(float))
add('day_orders', p[p.night == 0].groupby('customer_id').size())
u['night_aov'] = n.groupby('customer_id').gmv.mean()            # converters only
stores = 2300*56*16                                              # fixed night store cost
var_cm = n.groupby('customer_id').cm.sum() + stores/len(n)*n.groupby('customer_id').size()
add('night_cm_before_store', var_cm)
add('total_cm_before_store', var_cm.add(p[p.night == 0].groupby('customer_id').cm.sum(), fill_value=0))
def compare(col):
    a = u[u.experiment_group == 'free_delivery'][col].dropna(); b = u[u.experiment_group == 'control'][col].dropna()
    diff = a.mean()-b.mean(); se = np.sqrt(a.var()/len(a)+b.var()/len(b))
    return dict(metric=col, free=round(a.mean(),4), control=round(b.mean(),4), diff=round(diff,4),
        ci_low=round(diff-1.96*se,4), ci_high=round(diff+1.96*se,4), lift_pct=round(100*diff/b.mean(),2),
        p=float(f'{stats.ttest_ind(a,b,equal_var=False).pvalue:.3g}'))
res = pd.DataFrame([compare(c) for c in ['pre_orders','converted','night_orders','night_aov','day_orders','night_cm_before_store','total_cm_before_store']])
res.to_csv('data/experiment_results.csv', index=False); print(res.to_string(index=False))
c = u.experiment_group.value_counts(); print('SRM p', stats.chisquare(c.values).pvalue, c.to_dict())
city = d.drop_duplicates('customer_id').set_index('customer_id').city
print('city balance p (ordering users)', stats.chi2_contingency(pd.crosstab(city.reindex(u.index), u.experiment_group)).pvalue)
w = n.groupby(['week','grp']).size().unstack(); w = w/c[w.columns]
w['lift_pct'] = 100*(w.free_delivery/w.control-1); w.round(4).to_csv('data/weekly_lift.csv'); print(w.round(4).to_string())
# forecast: linear trend x weekday factor
s = n.groupby(n.ist.dt.normalize()).size().asfreq('D', fill_value=0)
def fc(train, h):
    x = np.arange(len(train)); m, k = np.polyfit(x, train.values, 1)
    f = (train/(m*x+k)).groupby(train.index.dayofweek).mean()
    idx = pd.date_range(train.index[-1]+pd.Timedelta(days=1), periods=h)
    return pd.Series((m*np.arange(len(train), len(train)+h)+k)*f.reindex(idx.dayofweek).values, idx)
bt = fc(s[:-14], 14); print('backtest MAPE %', round(100*np.mean(abs(bt-s[-14:])/s[-14:]),1))
out = fc(s, 28).round(); out.to_csv('data/forecast.csv', header=['night_orders'])
print('weekly actual', s.resample('W').sum().to_dict().values(), 'forecast', out.resample('W').sum().tolist())
