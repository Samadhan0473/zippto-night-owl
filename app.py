import pandas as pd, streamlit as st
st.set_page_config(page_title='Zippto Night Owl', layout='wide')
@st.cache_data
def load():
    d = pd.read_csv('data/orders_clean.csv.gz')
    d['hour_band'] = pd.cut(d.hr, [-1,3,5,21,23], labels=['00-04 night','04-06','06-22','22-24']).astype(str)
    d['ontime'] = (d.delivered <= d.promised).astype(int)
    return d
d = load()
st.title('Zippto Night Owl: do late-night orders make money?')
for col, label in [('city','City'),('hour_band','Hour band'),('week','Week (Monday)'),('grp','Experiment group')]:
    pick = st.sidebar.multiselect(label, sorted(d[col].dropna().unique()), help='Empty = all')
    if pick: d = d[d[col].isin(pick)]
if d.empty: st.warning('No orders for these filters'); st.stop()
rep = (d.groupby('customer_id').size() >= 2).mean()
kpis = [('Orders', f'{len(d):,}'), ('GMV', f'₹{d.gmv.sum()/1e7:.2f} Cr'), ('AOV', f'₹{d.gmv.mean():.0f}'),
        ('Margin / order', f'₹{d.cm.mean():.2f}'), ('Repeat rate', f'{rep:.1%}'), ('On-time', f'{d.ontime.mean():.1%}')]
for box, (k, v) in zip(st.columns(3)*2, kpis): box.metric(k, v)
def summary(by):
    g = d.groupby(by)
    t = g.agg(orders=('gmv','size'), gmv=('gmv','sum'), aov=('gmv','mean'), margin_per_order=('cm','mean'), ontime_pct=('ontime','mean'))
    t['ontime_pct'] *= 100
    t['repeat_pct'] = d.groupby([by,'customer_id']).size().ge(2).groupby(level=0).mean()*100
    return t.round(2)
w = summary('week')
for col in ['orders','gmv','aov','margin_per_order','ontime_pct','repeat_pct']:
    st.subheader(col.replace('_',' ').title() + ' by week'); st.line_chart(w[col])
st.subheader('Drill down: city → store → orders')
st.dataframe(summary('city'))
city = st.selectbox('City', sorted(d.city.unique())); d = d[d.city == city]
st.dataframe(summary('store_id'))
store = st.selectbox('Store', sorted(d.store_id.unique()))
st.dataframe(d[d.store_id == store][['order_id','ist','gmv','discount','refund','cm','delivered','promised','grp']].head(500))
st.subheader('Experiment (since launch, per assigned user, not affected by filters)')
st.dataframe(pd.read_csv('data/experiment_results.csv'))
st.line_chart(pd.read_csv('data/weekly_lift.csv').set_index('week')['lift_pct'])
st.subheader('4-week night demand forecast (orders per day)')
st.line_chart(pd.read_csv('data/forecast.csv', index_col=0))
