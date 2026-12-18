"""Generate original executive dashboard previews using actual normalized public records.
These are reproducible Python renders, not screenshots from Power BI Desktop.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from matplotlib import use
use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter
ROOT=Path(__file__).resolve().parents[1]
BG='#F1F5F8';WHITE='#FFFFFF';INK='#142C43';MUTED='#536B7D';TEAL='#087E8B';BLUE='#185ABD';GOLD='#E6A23C';GRID='#DFE7ED'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.labelcolor':MUTED,'xtick.color':MUTED,'ytick.color':MUTED,'font.size':10})
def read(p,t):return pd.read_csv(ROOT/p/'data'/f'{t}.csv',low_memory=False)
def panel(fig,x,y,w,h,fc=WHITE):
    fig.patches.append(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.005,rounding_size=0.012',transform=fig.transFigure,facecolor=fc,edgecolor='#DDE6EE',linewidth=.8,zorder=-2))
def dashboard(p,title,source,cards,insight):
    fig=plt.figure(figsize=(14,8.2),dpi=110,facecolor=BG)
    fig.text(.045,.94,title,color=INK,fontsize=23,fontweight='bold',va='center')
    fig.text(.045,.897,source,color=MUTED,fontsize=10,va='center')
    for i,(label,value,detail) in enumerate(cards):
        x=.045+i*.232
        panel(fig,x,.725,.216,.135)
        fig.text(x+.016,.826,label,color=MUTED,fontsize=10,va='center')
        fig.text(x+.016,.781,value,color=INK,fontsize=21,fontweight='bold',va='center')
        fig.text(x+.016,.743,detail,color=MUTED,fontsize=8.5,va='center')
    panel(fig,.045,.214,.55,.478);panel(fig,.613,.214,.342,.478)
    ax=fig.add_axes([.102,.29,.464,.32]);bx=fig.add_axes([.713,.29,.203,.32])
    panel(fig,.045,.082,.91,.095,fc='#E2EFF2')
    fig.text(.062,.152,'Management interpretation',fontsize=11,color=TEAL,fontweight='bold',va='center')
    fig.text(.062,.108,insight,fontsize=10,color=INK,va='center')
    fig.text(.045,.026,'Stanley Osei-Wusu  |  Public-source portfolio • reproducible Python preview, not a Power BI screenshot',fontsize=9,color=MUTED)
    fig.text(.955,.026,'Desktop acceptance pending',ha='right',fontsize=9,color=MUTED)
    return fig,ax,bx
def axis(ax,grid='y'):
    ax.set_facecolor(WHITE)
    ax.grid(axis=grid,color=GRID,linewidth=.7);ax.set_axisbelow(True)
    for s in ax.spines.values():s.set_visible(False)
    ax.tick_params(length=0,labelsize=9)
def line(ax,series,fmt,label_interval=1,mark_partial=False):
    axis(ax)
    xx=np.arange(len(series)); ax.plot(xx,series.values,color=TEAL,lw=2.7,marker='o',ms=4)
    ax.fill_between(xx,series.values,0,color=TEAL,alpha=.07)
    idx=list(range(0,len(xx),label_interval))
    if idx[-1]!=len(xx)-1:idx.append(len(xx)-1)
    ax.set_xticks(idx,labels=[str(series.index[i]) for i in idx],rotation=28,ha='right')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x)))
    if mark_partial:
        y=float(series.iloc[-1]);ax.annotate('Partial month',(xx[-1],y),xytext=(-9,16),textcoords='offset points',ha='right',fontsize=8,color='#946200')
def bars(ax,series,fmt,max_label=23,colors=None):
    axis(ax,'x');v=series.sort_values()
    labels=[str(x) if len(str(x))<=max_label else str(x)[:max_label-1]+'…' for x in v.index]
    rect=ax.barh(labels,v.values,color=colors or TEAL,height=.58)
    ax.bar_label(rect,labels=[fmt(x) for x in v],padding=4,color=INK,fontsize=9,fontweight='semibold')
    ax.set_xlim(0,max(v)*1.30);ax.tick_params(axis='x',labelbottom=False)
def labels(fig,left,right):
    fig.text(.065,.653,left,color=INK,fontsize=13,fontweight='bold')
    fig.text(.633,.653,right,color=INK,fontsize=12,fontweight='bold')
def save(p,fig):
    fig.savefig(ROOT/p/'preview.png',facecolor=fig.get_facecolor(),dpi=110)
    plt.close(fig)
def cur(x,s='£'):return f'{s}{x/1e6:,.1f}m'
def pct(x):return f'{x:.1%}'
def count(x):return f'{x:,.0f}'
def retail():
    p='01-retail-performance';f=read(p,'FactSales').merge(read(p,'DimCountry'),on='CountryKey')
    pos=f[(~f.IsCreditOrNegative)&(f.Quantity>0)];neg=-f.loc[f.LineValueGBP<0,'LineValueGBP'].sum()
    f['Month']=pd.to_datetime(f.Date).dt.strftime('%Y-%m')
    countries=pos.groupby('Country').LineValueGBP.sum().nlargest(5)
    net=f.LineValueGBP.sum(); sales=pos.LineValueGBP.sum()
    fig,ax,bx=dashboard(p,'Retail trading intelligence','UCI Online Retail II  |  UK online retailer  |  1 Dec 2009–9 Dec 2011  |  GBP',
      [('Net invoiced value',cur(net),'Retained invoice-line value'),('Positive sales',cur(sales),'Positive non-credit invoices'),('Sales invoices',count(pos.InvoiceID.nunique()),'Distinct positive invoice IDs'),('Negative value rate',pct(neg/sales),'Negative value / positive sales')],
      'Prioritise credit and negative-value exposure by market; December 2011 is incomplete and is not comparable to a full month.')
    labels(fig,'Monthly net invoiced value','Top markets · positive sales')
    line(ax,f.groupby('Month').LineValueGBP.sum(),lambda x:cur(x),4,True)
    bars(bx,countries,lambda x:cur(x),17);save(p,fig)
def procurement():
    p='02-supplier-risk';f=read(p,'FactAwards').merge(read(p,'DimCommodity'),on='CommodityKey')
    total=f.AwardAmountUSD.sum();supplier=f.groupby('SupplierKey').AwardAmountUSD.sum();disc=f.AwardAmountUSD.notna().mean()
    f['Year']=pd.to_datetime(f.Date).dt.year
    fig,ax,bx=dashboard(p,'Procurement concentration','World Bank Group  |  Corporate procurement contract awards  |  USD disclosed values',
      [('Reported award value',f'${total/1e9:.2f}bn','Disclosed awards only'),('Award records',count(len(f)),'One exact duplicate removed'),('Top-ten supplier share',pct(supplier.nlargest(10).sum()/total),'Of disclosed value'),('Amount disclosure',pct(disc),'Unknown values not imputed')],
      'Review exposure in high-value categories and unknown award amounts. Reporting threshold changes limit annual comparability.')
    labels(fig,'Major award value by calendar year','Largest categories · disclosed')
    line(ax,f.groupby('Year').AwardAmountUSD.sum(),lambda x:cur(x,'$'),2)
    bars(bx,f.groupby('Commodity').AwardAmountUSD.sum().nlargest(5),lambda x:cur(x,'$'),17);save(p,fig)
def finance():
    p='03-financial-benchmarking';f=read(p,'FactFinancials').merge(read(p,'DimCompany'),on='CompanyKey');f['Company']=f.Company.replace({'TARGET CORPORATION':'Target','Walmart Inc.':'Walmart','Kroger Co.':'Kroger'})
    f['Margin']=f.OperatingIncomeUSD/f.RevenueUSD;l=f[f.YearEnd.eq(2026)]
    rev=l.RevenueUSD.sum();op=l.OperatingIncomeUSD.sum();ocf=l.OperatingCashFlowUSD.sum()
    fig,ax,bx=dashboard(p,'Public retailer financial benchmarking','SEC EDGAR  |  Walmart, Target, Kroger  |  fiscal years ending Jan/Feb 2021–2026  |  USD',
      [('FY26 revenue',f'${rev/1e9:.1f}bn','Combined revenue'),('Operating margin',f'{op/rev:.2%}','FY26 weighted margin'),('Operating cash flow',f'${ocf/1e9:.1f}bn','FY26 actual reported OCF'),('OCF margin',pct(ocf/rev),'FY26 OCF / revenue')],
      'Investigate why cash generation and margins diverge across peers; business models and filing definitions matter.')
    labels(fig,'Operating margin by fiscal year ending','FY26 operating margin')
    axis(ax)
    for (name,g),color in zip(f.groupby('Company'),[TEAL,BLUE,GOLD]):
        g=g.sort_values('YearEnd');ax.plot(g.YearEnd,g.Margin,lw=2.5,marker='o',label=name,color=color)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:pct(x)));ax.set_xticks(sorted(f.YearEnd.unique()))
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),frameon=False,ncol=3,fontsize=8)
    bars(bx,l.set_index('Company').Margin,lambda x:f'{x:.2%}');save(p,fig)
def energy():
    p='04-manufacturing-energy';f=read(p,'FactEnergy').merge(read(p,'DimLoad'),on='LoadKey');d=f.AverageDemandKW
    low=f.LaggingPFPercent.lt(90)
    fig,ax,bx=dashboard(p,'Industrial energy intelligence','DAEWOO Steel  |  observed 15-minute intervals in 2018  |  kWh and interval-average kW',
      [('Measured energy',f'{f.EnergyKWh.sum()/1e3:,.1f} MWh','35,040 intervals'),('Peak demand',f'{d.max():.1f} kW','15-minute interval average'),('Load factor',pct(d.mean()/d.max()),'Mean / maximum demand'),('Low PF intervals',pct(low.mean()),'Lagging PF < 90%')],
      'Investigate the repeating hourly demand peaks and low power-factor intervals; measured energy alone cannot establish OEE or savings.')
    labels(fig,'Average interval demand by hour','Energy by recorded load')
    line(ax,f.groupby('Hour').AverageDemandKW.mean(),lambda x:f'{x:.0f} kW',3)
    bars(bx,f.groupby('LoadType').EnergyKWh.sum()/1000,lambda x:f'{x:.0f} MWh');save(p,fig)
def campaign():
    p='05-customer-conversion';f=read(p,'FactCampaign').merge(read(p,'DimChannel'),on='ChannelKey').merge(read(p,'DimPriorOutcome'),on='PriorOutcomeKey')
    fig,ax,bx=dashboard(p,'Customer campaign conversion','UCI Bank Marketing  |  Portuguese bank  |  2008–2010 historical campaign observations',
      [('Contact records',count(len(f)),'Not unique customers'),('Subscriptions',count(f.Outcome.sum()),'Positive term-deposit labels'),('Conversion rate',pct(f.Outcome.mean()),'Positive labels / records'),('Contacts per record',f'{f.CampaignContacts.mean():.2f}','Reported campaign contacts')],
      'Prior outcome and contact frequency are useful segmentation variables; channel differences are associative, not causal uplift.')
    labels(fig,'Conversion by reported contact frequency','Channel conversion')
    axis(ax);groups=f.groupby('ContactBand').Outcome.agg(['mean','size']);groups=groups.reindex(sorted(groups.index,key=lambda x:int(str(x).replace('–','-').split('-')[0].replace('+',''))))
    rect=ax.bar(groups.index.astype(str),groups['mean'],color=TEAL,width=.6)
    ax.bar_label(rect,labels=[pct(x) for x in groups['mean']],padding=3,fontsize=9,color=INK);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:pct(x)))
    ax.set_ylim(0,groups['mean'].max()*1.25)
    bars(bx,f.groupby('Channel').Outcome.mean(),pct);save(p,fig)
def service():
    p='06-service-reporting';f=read(p,'FactRequests').merge(read(p,'DimDepartment'),on='DepartmentKey')
    target=f.ClosedByCutoff.eq(1)&f.HasTarget.eq(1);openat=pd.to_datetime(f.OpenedAt);closed=pd.to_datetime(f.ClosedAt,errors='coerce')
    cuts=pd.date_range('2025-02-01','2026-01-01',freq='MS')
    backlog=pd.Series([int((openat.lt(c)&(closed.isna()|closed.ge(c))).sum()) for c in cuts],index=[(c-pd.Timedelta(days=1)).strftime('%b') for c in cuts])
    fig,ax,bx=dashboard(p,'Public service SLA and backlog','City of Boston 311  |  2025 opening cohort  |  31 Dec 2025 cutoff',
      [('Opened requests',count(len(f)),'2025 cohort only'),('Year-end backlog',count(len(f)-f.ClosedByCutoff.sum()),'Not closed at cutoff'),('Overdue open',count(f.OverdueOpenAtCutoff.sum()),'Open with target already passed'),('On-time closure',pct(f.MetTargetByCutoff.sum()/target.sum()),'Closed by cutoff with target')],
      'Focus triage on overdue open requests and department queues; closure SLA excludes unresolved and target-missing requests.')
    labels(fig,'Open cohort backlog at month end','Departments · overdue open')
    line(ax,backlog,count,2);bars(bx,f.groupby('Department').OverdueOpenAtCutoff.sum().nlargest(6),count);save(p,fig)
if __name__=='__main__':
    for fn in (retail,procurement,finance,energy,campaign,service):fn()
