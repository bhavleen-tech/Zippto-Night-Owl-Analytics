import pandas as pd, numpy as np, json, zipfile, glob, pathlib
import argparse
parser=argparse.ArgumentParser(description="Rebuild public aggregate snapshots from the original cleaned workbook and challenge ZIP.")
parser.add_argument("--workbook",required=True,type=pathlib.Path)
parser.add_argument("--dataset",required=True,type=pathlib.Path)
args=parser.parse_args()
out=pathlib.Path(__file__).resolve().parent/"data"
out.mkdir(exist_ok=True)
source=args.workbook
z=zipfile.ZipFile(args.dataset)
use=['order_id','customer_id','city','store_id','gmv','refund_gmv','net_gmv','net_revenue','rider_cost_per_order','packaging_cost','variable_cost','hour_band','date','promised_minutes','delivered_minutes']
d=pd.read_excel(source,sheet_name='orders_with_economics',usecols=use,engine='openpyxl')
d['date']=pd.to_datetime(d['date']).dt.normalize()
d['on_time']=((d.delivered_minutes.notna()) & (d.delivered_minutes<=d.promised_minutes)).astype(int)
d['timed']=d.delivered_minutes.notna().astype(int)
d['city']=d.city.str.strip()
d['hour_band']=d.hour_band.str.title()
d['orders']=1
d['refund_gmv']=d.refund_gmv.fillna(0)
d['night_orders']=d.hour_band.eq('Night').astype(int)
assert d.order_id.nunique()==173726 and d.night_orders.sum()==29343
stores=pd.read_csv(z.open('stores.csv'))
cost=json.load(z.open('cost_sheet.json'))
cities=sorted(d.city.unique())
dates=pd.date_range(d.date.min(),d.date.max())
idx=pd.MultiIndex.from_product([dates,cities,['Day','Night']],names=['date','city','hour_band'])
metric=['orders','gmv','refund_gmv','net_gmv','net_revenue','rider_cost_per_order','packaging_cost','variable_cost','on_time','timed']
daily=d.groupby(['date','city','hour_band'])[metric].sum().reindex(idx,fill_value=0).reset_index()
store_counts=stores[stores.night_enabled==True].groupby('city').size().to_dict()
daily['fixed_cost']=np.where(daily.hour_band=='Night',daily.city.map(store_counts)*cost['night_store_cost_per_store_per_night_inr'],0)
daily['contribution']=daily.net_revenue-daily.variable_cost-daily.fixed_cost
daily['date']=daily.date.dt.strftime('%Y-%m-%d')
daily=daily.rename(columns={'rider_cost_per_order':'rider_cost','packaging_cost':'packaging'})
daily.round(4).to_csv(out/'daily_metrics.csv',index=False)
# Experiment: all assigned users are denominators. Fixed costs are not attributable to groups.
assign=pd.read_csv(z.open('experiment_assignment.csv'))
assert assign.customer_id.is_unique and len(assign)==42000
night=d[d.hour_band=='Night'].copy()
ng=night.merge(assign[['customer_id','experiment_group']],on='customer_id',how='left',validate='many_to_one')
assert ng.experiment_group.notna().all()
exper=ng.groupby('experiment_group').agg(converted=('customer_id','nunique'),night_orders=('order_id','size'),gmv=('gmv','sum'),refund_gmv=('refund_gmv','sum'),net_revenue=('net_revenue','sum'),variable_cost=('variable_cost','sum'),on_time=('on_time','sum'),timed=('timed','sum')).join(assign.groupby('experiment_group').size().rename('assigned')).reset_index()
exper['contribution_before_fixed']=exper.net_revenue-exper.variable_cost
exper.round(4).to_csv(out/'experiment.csv',index=False)
# Customer segments and repeat rate (all post-launch orders)
c=d.groupby('customer_id').agg(orders=('order_id','size'),night_orders=('night_orders','sum'),gmv=('gmv','sum'),net_revenue=('net_revenue','sum'))
c['segment']=np.select([c.night_orders.eq(0),c.orders.eq(c.night_orders)],['Day only','Night only'],default='Day + Night')
c['repeat_night']=c.night_orders.ge(2)
segments=c.groupby('segment').agg(customers=('orders','size'),orders=('orders','sum'),night_orders=('night_orders','sum'),repeat_night=('repeat_night','sum'),gmv=('gmv','sum'),net_revenue=('net_revenue','sum')).reset_index()
segments.round(4).to_csv(out/'customer_segments.csv',index=False)
# Night-customer cohorts: first post-launch night order, weekly repeat night order activity
start=pd.Timestamp(d.date.min())
night['week']=((night.date-start).dt.days//7).astype(int)
act=night[['customer_id','week']].drop_duplicates()
first=act.groupby('customer_id').week.min().rename('cohort')
act=act.join(first,on='customer_id')
act['age']=act.week-act.cohort
counts=act.groupby(['cohort','age']).customer_id.nunique()
sizes=first.value_counts()
rows=[]
for cohort in sorted(sizes.index):
 for age in range(int(night.week.max()-cohort)+1):
  n=int(counts.get((cohort,age),0))
  rows.append({'cohort':(start+pd.Timedelta(weeks=int(cohort))).strftime('%Y-%m-%d'),'week_since_first':age,'active_customers':n,'cohort_size':int(sizes[cohort]),'retention_pct':100*n/int(sizes[cohort])})
pd.DataFrame(rows).round(4).to_csv(out/'night_cohorts.csv',index=False)
# Descriptive and transparent linear trend (illustrative, 8 historical points, 4 future)
# Generate in app so it remains linked to the verified daily source.
raw_meta={'source':'Official Zippto Night Owl v1.1 + cleaned orders_with_economics workbook','start':str(start.date()),'end':str(d.date.max().date()),'night_enabled_stores':sum(store_counts.values()),'assigned_customers':len(assign),'post_launch_orders':len(d),'day_orders':int((d.hour_band=='Day').sum()),'night_orders':int(d.night_orders.sum()),'post_launch_customers':len(c),'night_customers':int(c.night_orders.gt(0).sum()),'repeat_night_customers':int(c.repeat_night.sum()),'night_cost_per_store_per_night':cost['night_store_cost_per_store_per_night_inr'],'all_period_delivered_orders':316981}
(out/'metadata.json').write_text(json.dumps(raw_meta,indent=2))
print(raw_meta)
print(daily.groupby('hour_band')[['orders','net_revenue','fixed_cost','contribution']].sum().to_string())
print(exper.to_string(index=False))
print(segments.to_string(index=False))
assert len(daily)==448 and abs(daily[daily.hour_band=='Night'].contribution.sum()+631513.4296)<0.02
assert daily.fixed_cost.sum()==2060800
assert exper.night_orders.sum()==29343
assert segments.customers.sum()==len(c)
print('All reconciliation checks passed.')
