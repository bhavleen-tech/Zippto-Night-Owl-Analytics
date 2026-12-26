"""Zippto Night Owl – public analytics dashboard. Aggregate data only."""
from pathlib import Path
import html, json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Zippto | Night Owl Analytics",page_icon="🌙",layout="wide",initial_sidebar_state="expanded")
DATA=Path(__file__).resolve().parent/"data"
NAVY,TEAL,CORAL,BLUE,GOLD="#162C49","#0D9488","#E35D6A","#4475DF","#E3A847"
MUTED="#64748B"
COLORS={"Day":BLUE,"Night":TEAL}
st.markdown("""
<style>
.stApp {background:#f3f6fa;}
[data-testid="stMainBlockContainer"] {max-width:1500px;padding-top:1.45rem;padding-bottom:2rem;}
[data-testid="stHeader"] {background:rgba(243,246,250,.95);}
[data-testid="stSidebar"] {background:#14243b;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"], [data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {color:#e7edf6 !important;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#a6b8d3 !important;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:.33rem .15rem;}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {background:#263b56;color:white;border-color:#49627f;}
[data-testid="stSidebar"] input {color:#14243b !important;}
[data-testid="stSidebar"] [data-baseweb="select"] {background:white;}
[data-testid="stSidebar"] [data-baseweb="select"] span {color:#14243b;}
[data-testid="stMainBlockContainer"] h1,[data-testid="stMainBlockContainer"] h2,[data-testid="stMainBlockContainer"] h3,[data-testid="stMainBlockContainer"] p {color:#14243b;}
[data-testid="stMainBlockContainer"] h3 {font-size:1.05rem;letter-spacing:-.018em;margin-bottom:.2rem;}
[data-testid="stMainBlockContainer"] [data-testid="stCaptionContainer"] p {color:#64748b;}
[data-testid="stVerticalBlockBorderWrapper"] > div {border-radius:17px;}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {background:white;}
.hero {background:linear-gradient(112deg,#13253e 0%,#193a52 65%,#12605e 100%);border-radius:19px;padding:25px 30px;color:white;position:relative;overflow:hidden;margin-bottom:6px;}
.hero::after {content:"";position:absolute;width:270px;height:270px;border:1px solid rgba(119,232,213,.18);border-radius:50%;right:-55px;top:-95px;box-shadow:0 0 0 32px rgba(119,232,213,.055),0 0 0 65px rgba(119,232,213,.04);pointer-events:none;}
.hero-overline {font-size:11px;font-weight:700;letter-spacing:.17em;color:#a9ede2;}
.hero-name {font-weight:800;font-size:clamp(25px,3.2vw,43px);letter-spacing:-.045em;margin:8px 0 5px;line-height:1.1;color:white;}
.hero-sub {font-size:14px;color:#dce8f3;line-height:1.5;max-width:740px;position:relative;z-index:1;}
.hero-period {display:inline-block;margin-top:15px;font-size:12px;color:#e5f6f3;background:rgba(255,255,255,.08);padding:6px 10px;border:1px solid rgba(255,255,255,.15);border-radius:7px;}
.kpi-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:13px;margin:7px 0 8px;}
.kpi {background:#fff;border:1px solid #dce5ef;border-top:3px solid var(--accent);padding:14px 15px 13px;border-radius:13px;min-width:0;box-shadow:0 2px 7px rgba(23,43,77,.035);}
.k-label {font-size:12px;font-weight:650;color:#64748b;margin-bottom:8px;}
.k-value {font-size:clamp(19px,2vw,31px);font-weight:800;color:#14243b;letter-spacing:-.045em;line-height:1.13;white-space:nowrap;}
.k-detail {margin-top:6px;font-size:11.5px;line-height:1.35;color:#64748b;}
.k-value.negative {color:#bf475a;} .k-value.positive {color:#087b71;}
.insight {border-left:4px solid #0d9488;background:#e7f5f2;border-radius:9px;padding:13px 16px;color:#183f3c;font-size:13.5px;line-height:1.5;margin:1px 0 5px;}
.insight strong {color:#0c4e49;} .warn {border-left-color:#e35d6a;background:#fff1f2;color:#684049;} .warn strong {color:#9e3648;}
.sidebar-brand {padding:8px 2px 15px;border-bottom:1px solid #354b65;margin-bottom:12px;}
.brand-small {color:#9de1d6;font-size:11px;letter-spacing:.17em;font-weight:700;}
.brand-name {color:white;font-size:25px;letter-spacing:-.045em;font-weight:800;line-height:1.05;margin-top:7px;}
.brand-meta {color:#a6b8d3;font-size:12px;margin-top:8px;}
.footer {color:#64748b;border-top:1px solid #dce5ef;padding:15px 0 4px;margin-top:18px;font-size:12px;line-height:1.5;}
@media(max-width:1100px){.kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
@media(max-width:570px){.kpi-grid{gap:8px;}.kpi{padding:11px 10px;}.k-value{font-size:20px;}.hero{padding:20px;}}
</style>
""",unsafe_allow_html=True)

@st.cache_data
def load():
    return (pd.read_csv(DATA/"daily_metrics.csv",parse_dates=["date"]),pd.read_csv(DATA/"experiment.csv"),
            pd.read_csv(DATA/"customer_segments.csv"),pd.read_csv(DATA/"night_cohorts.csv",parse_dates=["cohort"]),
            json.loads((DATA/"metadata.json").read_text()))
d,experiment,segments,cohorts,meta=load()
START,END=d.date.min().date(),d.date.max().date()
CITIES=sorted(d.city.unique().tolist())
PERIOD=f"{START:%d %b %Y} – {END:%d %b %Y}"
def div(n,den): return n/den if den else 0.0
def num(v): return f"{v:,.0f}"
def pct(v): return f"{v:.1f}%"
def rupee(v,dec=2): return ("−" if v<0 else "")+f"₹{abs(v):,.{dec}f}"
def lakh(v): return ("−" if v<0 else "")+f"₹{abs(v)/100000:,.2f}L"
def safe(v): return html.escape(str(v))
def kpis(cards):
    parts=[f'<div class="kpi" style="--accent:{color}"><div class="k-label">{safe(label)}</div><div class="k-value {safe(status)}">{safe(value)}</div><div class="k-detail">{safe(detail)}</div></div>' for label,value,detail,color,status in cards]
    st.markdown('<div class="kpi-grid">'+''.join(parts)+'</div>',unsafe_allow_html=True)
def hero(name,subtitle,period=PERIOD):
    st.markdown(f'<div class="hero"><div class="hero-overline">ZIPPTO &nbsp; / &nbsp; NIGHT OWL ANALYTICS</div><div class="hero-name">{safe(name)}</div><div class="hero-sub">{safe(subtitle)}</div><div class="hero-period">{safe(period)} &nbsp; · &nbsp; IST</div></div>',unsafe_allow_html=True)
def insight(title,body,warning=False):
    st.markdown(f'<div class="insight {"warn" if warning else ""}"><strong>{safe(title)}</strong> &nbsp; {safe(body)}</div>',unsafe_allow_html=True)
def plot(fig,key,height=310,legend=False,y_title=None,x_title=None):
    fig.update_layout(template="plotly_white",height=height,margin=dict(l=12,r=14,t=27,b=12),
        paper_bgcolor="#FFFFFF",plot_bgcolor="#FFFFFF",font=dict(family="Arial, sans-serif",color=NAVY,size=12),
        showlegend=legend,legend=dict(orientation="h",yanchor="bottom",y=1.01,xanchor="left",x=0,font=dict(size=11)),
        hoverlabel=dict(bgcolor="#14243B",font_color="white"),xaxis_title=x_title,yaxis_title=y_title,dragmode=False)
    fig.update_xaxes(tickfont=dict(color=MUTED),automargin=True)
    fig.update_yaxes(gridcolor="#E7EDF4",zerolinecolor="#94A3B8",tickfont=dict(color=MUTED),automargin=True)
    st.plotly_chart(fig,key=key,width="stretch",config={"displayModeBar":False,"scrollZoom":False})
def heading(title,caption=None):
    st.markdown(f"### {title}")
    if caption: st.caption(caption)
def summarize(frame,group):
    cols=["orders","gmv","refund_gmv","net_gmv","net_revenue","rider_cost","packaging","variable_cost","fixed_cost","contribution","on_time","timed"]
    x=frame.groupby(group,as_index=False)[cols].sum()
    x["aov"]=x.gmv.div(x.orders.replace(0,np.nan))
    x["cm_per_order"]=x.contribution.div(x.orders.replace(0,np.nan))
    x["refund_pct"]=x.refund_gmv.div(x.gmv.replace(0,np.nan))*100
    x["on_time_pct"]=x.on_time.div(x.timed.replace(0,np.nan))*100
    return x
def bar(frame,x,y,colors,horizontal=False,fmt=None):
    values=frame[y]
    texts=[fmt(v) if pd.notna(v) else "—" for v in values] if fmt else None
    kw=dict(marker_color=colors,text=texts,textposition="outside",cliponaxis=False)
    if horizontal:
        fig=go.Figure(go.Bar(y=frame[x],x=values,orientation="h",hovertemplate="%{y}: %{x:,.2f}<extra></extra>",**kw))
        fig.update_xaxes(showgrid=True,gridcolor="#E7EDF4",zeroline=True)
        fig.update_yaxes(showgrid=False)
        lo=min(0,float(values.min())); hi=max(0,float(values.max())); pad=max(0.01,(hi-lo)*.24)
        fig.update_xaxes(range=[lo-pad if lo<0 else 0,hi+pad])
    else:
        fig=go.Figure(go.Bar(x=frame[x],y=values,hovertemplate="%{x}: %{y:,.2f}<extra></extra>",**kw))
        lo=min(0,float(values.min()));hi=max(0,float(values.max()));pad=max(.01,(hi-lo)*.2)
        fig.update_yaxes(range=[lo-pad if lo<0 else 0,hi+pad],zeroline=True)
    return fig
def donut(labels,values,colors,center,subtitle):
    fig=go.Figure(go.Pie(labels=labels,values=values,hole=.71,marker=dict(colors=colors,line=dict(color="white",width=3)),textinfo="percent",textfont=dict(color="white",size=13),hovertemplate="%{label}: %{value:,}<br>%{percent}<extra></extra>"))
    fig.add_annotation(text=f"<b>{center}</b><br><span style='font-size:11px'>{subtitle}</span>",showarrow=False,font=dict(size=21,color=NAVY))
    return fig
with st.sidebar:
    st.markdown('<div class="sidebar-brand"><div class="brand-small">BUSINESS INTELLIGENCE</div><div class="brand-name">Zippto<br>Night Owl</div><div class="brand-meta">AccioJob · India AI Open</div></div>',unsafe_allow_html=True)
    page=st.radio("Navigate",["Executive Overview","Night Profitability","Free-Delivery Experiment","Customer Intelligence","FutureScope Forecast"])
    st.divider()
    if page in ["Executive Overview","Night Profitability"]:
        st.markdown("**Dashboard filters**")
        if st.button("Reset filters",width="stretch"):
            st.session_state["city_filter"]=CITIES
            st.session_state["date_filter"]=(START,END)
        city_selection=st.multiselect("City",CITIES,default=CITIES,key="city_filter")
        picked=st.date_input("Order date (IST)",(START,END),min_value=START,max_value=END,format="DD/MM/YYYY",key="date_filter")
        if not city_selection:
            st.warning("Select at least one city.")
            st.stop()
        if isinstance(picked,(tuple,list)) and len(picked)==2: date_start,date_end=picked
        else:
            date_start,date_end=START,END
            st.caption("Select an end date to apply the range.")
        f=d[d.city.isin(city_selection)&d.date.between(pd.Timestamp(date_start),pd.Timestamp(date_end))].copy()
        period=f"{date_start:%d %b %Y} – {date_end:%d %b %Y} | {len(city_selection)} {'city' if len(city_selection)==1 else 'cities'}"
        st.caption("City/date filters apply to Overview and Profitability.")
        agg=summarize(f,"hour_band").set_index("hour_band").reindex(["Day","Night"]).fillna(0)
        n,day=agg.loc["Night"],agg.loc["Day"]
    else: st.caption("Full launch period. Fixed experiment and cohort denominators are retained.")
    st.divider()
    st.caption("Prepared by Bhavleen Kaur · Data Science")
    st.markdown("[Project repository](https://github.com/bhavleen-tech/Zippto-Night-Owl-Analytics)")

if page=="Executive Overview":
    hero("Executive overview","Demand, delivery performance and profitability across day and night operations.",period)
    total=int(agg.orders.sum()); share=div(n.orders,total)*100
    kpis([("Delivered orders",num(total),"Cleaned orders in selected period",BLUE,""),
          ("Night order share",pct(share),f"{num(n.orders)} night orders",TEAL,""),
          ("Night net revenue",lakh(n.net_revenue),"After discounts and delivery fees",GOLD,""),
          ("Night contribution",lakh(n.contribution),f"{rupee(n.cm_per_order)} per order",CORAL,"negative" if n.contribution<0 else "positive")])
    insight("Decision signal: profitability first." if n.contribution<0 else "Decision signal: monitor unit economics.",f"Night delivery represents {pct(share)} of orders and contributes {rupee(n.cm_per_order)} per order after fixed night-store costs.",n.contribution<0)
    l,r=st.columns([1.65,1],gap="medium")
    with l:
        with st.container(border=True):
            heading("Order volume over time","Daily delivered orders · filtered by city and date")
            t=f.groupby(["date","hour_band"]).orders.sum().reset_index()
            fig=go.Figure()
            for band in ["Day","Night"]:
                a=t[t.hour_band==band]
                fig.add_scatter(x=a.date,y=a.orders,name=band,mode="lines",line=dict(color=COLORS[band],width=2.6),fill="tozeroy" if band=="Night" else None,fillcolor="rgba(13,148,136,.10)",hovertemplate="%{x|%d %b}: %{y:,.0f}<extra>"+band+"</extra>")
            plot(fig,"orders_trend",310,True,y_title="Orders")
    with r:
        with st.container(border=True):
            heading("Day / night mix","Share of delivered orders")
            plot(donut(["Day","Night"],[day.orders,n.orders],[BLUE,TEAL],pct(share),"Night share"),"mix",310,True)
    l,r=st.columns(2,gap="medium")
    with l:
        with st.container(border=True):
            heading("Net GMV by city","GMV after refunds · ₹ lakh")
            city=summarize(f,"city").sort_values("net_gmv")
            city["net_gmv_lakh"]=city.net_gmv/1e5
            plot(bar(city,"city","net_gmv_lakh",[BLUE]*len(city),True,lambda v:f"₹{v:.1f}L"),"city_gmv",285)
    with r:
        with st.container(border=True):
            heading("On-time delivery","Delivered within promised minutes")
            fig=bar(agg.reset_index(),"hour_band","on_time_pct",[BLUE,TEAL],fmt=pct)
            fig.update_yaxes(range=[0,110],ticksuffix="%")
            plot(fig,"on_time",285)
    with st.container(border=True):
        heading("Day vs night performance","Operational and financial KPIs")
        rows=["Delivered orders","Average order value","Net GMV","Refund rate","On-time delivery","Net revenue","Contribution / order"]
        def vals(x): return [num(x.orders),rupee(x.aov),lakh(x.net_gmv),pct(x.refund_pct),pct(x.on_time_pct),lakh(x.net_revenue),rupee(x.cm_per_order)]
        st.dataframe(pd.DataFrame({"Metric":rows,"Day":vals(day),"Night":vals(n)}),hide_index=True,width="stretch")
        st.download_button("Download filtered metrics (CSV)",f.to_csv(index=False).encode(),"zippto_filtered_metrics.csv","text/csv")

elif page=="Night Profitability":
    hero("Night profitability","Understand the difference between revenue growth and contribution after delivery and store costs.",period)
    kpis([("Night net revenue",lakh(n.net_revenue),"Net revenue, not GMV",TEAL,""),
          ("Night variable cost",lakh(n.variable_cost),"Rider + packaging",GOLD,""),
          ("Night fixed cost",lakh(n.fixed_cost),"All enabled store-nights",BLUE,""),
          ("Night contribution",lakh(n.contribution),f"{rupee(n.cm_per_order)} per order",CORAL,"negative" if n.contribution<0 else "positive")])
    insight("Fixed-cost effect.",f"Contribution before fixed expense is {lakh(n.net_revenue-n.variable_cost)}. After night-store expenses, contribution is {lakh(n.contribution)}.",n.contribution<0)
    l,r=st.columns([1.25,1],gap="medium")
    with l:
        with st.container(border=True):
            heading("Revenue-to-contribution bridge","Night operations · ₹ lakh")
            fig=go.Figure(go.Waterfall(x=["Net revenue","Rider","Packaging","Night stores","Contribution"],measure=["absolute","relative","relative","relative","total"],y=[n.net_revenue/1e5,-n.rider_cost/1e5,-n.packaging/1e5,-n.fixed_cost/1e5,0],connector=dict(line=dict(color="#A7B6C9",width=1)),increasing=dict(marker=dict(color=TEAL)),decreasing=dict(marker=dict(color=CORAL)),totals=dict(marker=dict(color=NAVY)),text=[lakh(n.net_revenue),lakh(-n.rider_cost),lakh(-n.packaging),lakh(-n.fixed_cost),lakh(n.contribution)],textposition="outside",cliponaxis=False))
            fig.update_yaxes(tickprefix="₹",ticksuffix="L")
            plot(fig,"bridge",330)
    with r:
        with st.container(border=True):
            heading("Contribution per order","Day vs night · after fixed costs")
            fig=bar(agg.reset_index(),"hour_band","cm_per_order",[BLUE,CORAL if n.cm_per_order<0 else TEAL],fmt=rupee)
            fig.update_yaxes(tickprefix="₹")
            plot(fig,"cm_order",330)
    with st.container(border=True):
        heading("Night contribution by city","Ranked by contribution per night order.")
        city=summarize(f[f.hour_band=="Night"],"city").sort_values("cm_per_order")
        l,r=st.columns([1,1.1],gap="medium")
        with l:
            v=city.dropna(subset=["cm_per_order"])
            if len(v):
                fig=bar(v,"city","cm_per_order",[CORAL if z<0 else TEAL for z in v.cm_per_order],True,rupee)
                fig.update_xaxes(tickprefix="₹")
                fig.update_yaxes(categoryorder="array",categoryarray=list(v.city)[::-1])
                plot(fig,"city_cm",300)
            else: st.caption("No night orders in this selection.")
        with r:
            tab=pd.DataFrame({"City":city.city,"Orders":city.orders.map(num),"Fixed cost":city.fixed_cost.map(lakh),"Contribution":city.contribution.map(lakh),"CM / order":city.cm_per_order.map(lambda v:rupee(v) if pd.notna(v) else "N/A")})
            st.dataframe(tab,hide_index=True,width="stretch")
    with st.container(border=True):
        heading("Weekly night contribution","After fixed costs · ₹ lakh")
        t=f[f.hour_band=="Night"].copy()
        t["week"]=t.date-pd.to_timedelta(t.date.dt.weekday,unit="D")
        w=t.groupby("week",as_index=False).contribution.sum()
        w["week_label"]=w.week.dt.strftime("%d %b")
        w["contribution_lakh"]=w.contribution/1e5
        plot(bar(w,"week_label","contribution_lakh",[CORAL if z<0 else TEAL for z in w.contribution],fmt=lambda v:f"₹{v:.2f}L"),"weekly_cm",285)

elif page=="Free-Delivery Experiment":
    hero("Free-delivery experiment","Did removing delivery fees create enough incremental demand to improve contribution?")
    e=experiment.set_index("experiment_group").loc[["control","free_delivery"]].copy()
    e["orders_per_user"]=e.night_orders/e.assigned
    e["conversion_pct"]=100*e.converted/e.assigned
    e["cm_per_user"]=e.contribution_before_fixed/e.assigned
    e["aov"]=e.gmv/e.night_orders
    e["cm_per_order"]=e.contribution_before_fixed/e.night_orders
    c,t=e.loc["control"],e.loc["free_delivery"]
    lift=100*(t.orders_per_user/c.orders_per_user-1); cmchange=100*(t.cm_per_user/c.cm_per_user-1)
    kpis([("Assigned customers",num(e.assigned.sum()),"Intent-to-treat denominator",BLUE,""),
          ("Orders / user lift",f"{lift:+.1f}%","Free delivery vs control",TEAL,"positive" if lift>0 else "negative"),
          ("Control CM / user",rupee(c.cm_per_user),"Before fixed store cost",NAVY,""),
          ("Free delivery CM / user",rupee(t.cm_per_user),f"{cmchange:+.1f}% vs control",CORAL,"negative" if cmchange<0 else "positive")])
    insight("More orders, weaker economics.",f"Free delivery increases orders per assigned user by {lift:.1f}%, but contribution per assigned user changes by {cmchange:+.1f}%. Order growth is not equivalent to profitability.",cmchange<0)
    eplot=e.reset_index(); eplot["group"]=["Control","Free delivery"]
    metrics=[("Night orders per assigned user","Primary experiment demand metric","orders_per_user",lambda v:f"{v:.3f}"),
             ("Contribution per assigned user","Net revenue less variable costs","cm_per_user",rupee),
             ("Night conversion","Assigned customers with ≥1 night order","conversion_pct",pct),
             ("Average order value","GMV per night order","aov",rupee)]
    for i in range(0,len(metrics),2):
        for col,(title,cap,colname,fmt) in zip(st.columns(2,gap="medium"),metrics[i:i+2]):
            with col:
                with st.container(border=True):
                    heading(title,cap)
                    plot(bar(eplot,"group",colname,[NAVY,TEAL],fmt=fmt),"exp_"+colname,295)
    with st.container(border=True):
        heading("Experiment comparison","Includes assigned customers who did not place an order.")
        rows=["Assigned users","Converted users","Night orders","Orders / assigned user","Conversion rate","Average order value","CM / order (before fixed)","CM / user (before fixed)"]
        def vals(x): return [num(x.assigned),num(x.converted),num(x.night_orders),f"{x.orders_per_user:.3f}",pct(x.conversion_pct),rupee(x.aov),rupee(x.cm_per_order),rupee(x.cm_per_user)]
        st.dataframe(pd.DataFrame({"Metric":rows,"Control":vals(c),"Free delivery":vals(t)}),hide_index=True,width="stretch")
        st.caption("Descriptive results. Shared night-store fixed costs are not independently attributable to each experiment arm. See the statistical analysis deliverable for inference and randomisation checks.")

elif page=="Customer Intelligence":
    hero("Customer intelligence","Explore post-launch customer segments, repeat night purchases and weekly night retention.")
    nc=int(segments.loc[segments.segment!="Day only","customers"].sum())
    both=int(segments.loc[segments.segment=="Day + Night","customers"].sum())
    repeat=int(segments.repeat_night.sum()); total=int(segments.customers.sum())
    kpis([("Active customers",num(total),"At least one delivered order",BLUE,""),
          ("Night customers",num(nc),f"{pct(div(nc,total)*100)} of active customers",TEAL,""),
          ("Night repeat rate",pct(div(repeat,nc)*100),f"{num(repeat)} with ≥2 night orders",TEAL,"positive"),
          ("Cross-day customers",pct(div(both,nc)*100),f"{num(both)} also ordered by day",GOLD,"")])
    insight("Target an existing customer base.",f"{pct(div(both,nc)*100)} of night customers also shop during the day. Test retention offers against broad promotions.")
    seg=segments.set_index("segment").loc[["Day + Night","Day only","Night only"]].reset_index()
    l,r=st.columns([1,1.2],gap="medium")
    with l:
        with st.container(border=True):
            heading("Customer segments","Delivery behaviour since launch")
            plot(donut(seg.segment,seg.customers,[TEAL,BLUE,GOLD],num(total),"Customers"),"segments",320,True)
    with r:
        with st.container(border=True):
            heading("Orders by customer segment","Day and night order counts")
            fig=go.Figure()
            fig.add_bar(name="Day",x=seg.segment,y=seg.orders-seg.night_orders,marker_color=BLUE)
            fig.add_bar(name="Night",x=seg.segment,y=seg.night_orders,marker_color=TEAL)
            fig.update_layout(barmode="stack")
            plot(fig,"segment_orders",320,True,y_title="Orders")
    with st.container(border=True):
        heading("Night-customer cohort retention","Cohort = week of first post-launch night order; retention = share returning in later calendar weeks.")
        p=cohorts.pivot(index="cohort",columns="week_since_first",values="retention_pct").sort_index()
        sz=cohorts.drop_duplicates("cohort").set_index("cohort").cohort_size
        arr=p.to_numpy(); labels=[f"{v:%d %b} · {int(sz.loc[v]):,}" for v in p.index]
        txt=[[f"{v:.0f}%" if np.isfinite(v) else "" for v in row] for row in arr]
        fig=go.Figure(go.Heatmap(z=arr,x=[f"W{int(c)}" for c in p.columns],y=labels,zmin=0,zmax=100,colorscale=[[0,"#EFF6F6"],[.25,"#B7DFD8"],[.55,"#49A99C"],[1,"#076C65"]],text=txt,texttemplate="%{text}",textfont=dict(size=12),colorbar=dict(title="%",thickness=10),hoverongaps=False,hovertemplate="%{y}<br>%{x}: %{z:.1f}%<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        plot(fig,"cohort",390,x_title="Weeks since first night order")
        st.caption("Empty cells are unobserved weeks, not zero retention. Week 0 is 100% by definition.")
    with st.container(border=True):
        heading("Customer segment details")
        st.dataframe(pd.DataFrame({"Segment":seg.segment,"Customers":seg.customers.map(num),"Delivered orders":seg.orders.map(num),"Night orders":seg.night_orders.map(num),"Repeat night customers":seg.repeat_night.map(num)}),hide_index=True,width="stretch")

else:
    hero("FutureScope forecast","A transparent four-week illustrative forecast of night contribution after fixed costs.")
    w=d[d.hour_band=="Night"].copy()
    w["week"]=w.date-pd.to_timedelta(w.date.dt.weekday,unit="D")
    weekly=w.groupby("week",as_index=False).agg(contribution=("contribution","sum"))
    x=np.arange(len(weekly),dtype=float); slope,intercept=np.polyfit(x,weekly.contribution,1)
    fx=np.arange(len(weekly),len(weekly)+4,dtype=float)
    future=pd.DataFrame({"week":pd.date_range(weekly.week.iloc[-1]+pd.Timedelta(weeks=1),periods=4,freq="7D"),"contribution":slope*fx+intercept})
    avg=weekly.contribution.mean();fsum=future.contribution.sum()
    kpis([("Historical weeks",num(len(weekly)),"Actual post-launch performance",BLUE,""),
          ("Avg. weekly contribution",lakh(avg),"Historical · after fixed costs",CORAL,"negative" if avg<0 else "positive"),
          ("Next 4 weeks forecast",lakh(fsum),"Illustrative linear trend",TEAL,"negative" if fsum<0 else "positive"),
          ("Weekly fitted trend",rupee(slope,0),"Change in contribution per week",GOLD,"negative" if slope<0 else "positive")])
    insight("Forecast is not a commitment.","Only eight historical weeks are available, with no out-of-sample validation. Treat the projection as a directional scenario.",True)
    with st.container(border=True):
        heading("Weekly contribution: actual vs forecast","₹ lakh · solid actual line, dashed illustrative forecast")
        fig=go.Figure()
        fig.add_scatter(x=weekly.week,y=weekly.contribution/1e5,name="Actual",mode="lines+markers",line=dict(color=NAVY,width=3),marker=dict(size=8),hovertemplate="%{x|%d %b}: ₹%{y:.2f}L<extra>Actual</extra>")
        a=pd.concat([weekly.tail(1)[["week","contribution"]],future])
        fig.add_scatter(x=a.week,y=a.contribution/1e5,name="Forecast",mode="lines+markers",line=dict(color=TEAL,width=3,dash="dash"),marker=dict(size=8,symbol="diamond"),hovertemplate="%{x|%d %b}: ₹%{y:.2f}L<extra>Forecast</extra>")
        fig.add_vrect(x0=weekly.week.iloc[-1]+pd.Timedelta(days=3),x1=future.week.iloc[-1]+pd.Timedelta(days=4),fillcolor="#CCECE7",opacity=.3,line_width=0,layer="below")
        fig.add_hline(y=0,line_dash="dot",line_color=MUTED)
        fig.update_yaxes(ticksuffix="L",tickprefix="₹")
        plot(fig,"forecast",385,True,y_title="Contribution")
    l,r=st.columns(2,gap="medium")
    with l:
        with st.container(border=True):
            heading("Forecast values","Weeks following observed data")
            st.dataframe(pd.DataFrame({"Week starting":future.week.dt.strftime("%d %b %Y"),"Forecast contribution":future.contribution.map(lakh)}),hide_index=True,width="stretch")
            st.caption("No confidence interval is asserted.")
    with r:
        with st.container(border=True):
            heading("Planning priorities")
            st.markdown("- Improve contribution per order before expanding night delivery.\n- Review city-level store cost and order volume.\n- Test targeted offers with contribution as the success metric.\n- Re-estimate as actual weeks become available.")
    with st.expander("Forecast method and limitations"):
        st.markdown("Ordinary least squares fits weekly night contribution to a linear time index and projects four weeks forward. No adjustments are made for holidays, pricing changes, new stores or demand shocks.")

with st.expander("Data definitions & methodology"):
    st.markdown("""
**Source:** Official Zippto Night Owl v1.1 dataset and cleaned orders_with_economics workbook. Only aggregate snapshots are included in this public dashboard.

- **Scope:** delivered orders from 28 September to 22 November 2026; night = 00:00–04:00 IST.
- **Net GMV:** GMV minus linked refunds. **AOV:** gross GMV / delivered orders.
- **On-time rate:** orders delivered within promised minutes / orders with delivery time.
- **Net revenue:** 22% of (GMV − discount) + delivery fee, per challenge cost sheet.
- **Contribution:** net revenue − rider cost − packaging − fixed night-store expense. Fixed cost is ₹2,300 per enabled store per night, including nights without orders.
- **Experiment:** all assigned users are included; contribution excludes shared fixed costs.
- **Retention:** cohort determined by first night purchase after launch; return rate measured by subsequent weekly night orders.
- **Forecast:** illustrative extrapolation, not validated predictive modelling.
""")
st.markdown('<div class="footer">Zippto Night Owl Analytics &nbsp;·&nbsp; Bhavleen Kaur &nbsp;·&nbsp; India AI Open, Round 2<br>Source: challenge dataset v1.1 / cleaned post-launch order economics. Aggregated for public viewing.</div>',unsafe_allow_html=True)
