"""Reproducible, source-derived executive previews and case-study narratives.
These are Python chart previews, not screenshots from Power BI Desktop.
"""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
def read(p,t):return pd.read_csv(ROOT/p/'data'/f'{t}.csv',low_memory=False)
def m(p):return json.loads((ROOT/p/'qa.json').read_text())['reference_kpis']
def plot(p,headline,sub,series,fmt,kind='bar'):
    fig,ax=plt.subplots(figsize=(11,4.7),dpi=110)
    fig.patch.set_facecolor('#10243A');ax.set_facecolor('#10243A')
    fig.text(.075,.91,headline,fontsize=19,weight='bold',color='#F5F8FC')
    fig.text(.075,.84,sub,fontsize=10,color='#BBD0DE')
    if kind=='line':
        ax.plot(range(len(series)),series.to_numpy(),color='#5ED3C3',linewidth=2,marker='o',markersize=3)
        idx=list(range(0,len(series),max(1,len(series)//8)))
        ax.set_xticks(idx,labels=[str(series.index[i]) for i in idx],rotation=30,ha='right')
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,pos:fmt(x)))
    else:
        vals=series.sort_values()
        rect=ax.barh(vals.index.astype(str),vals,color='#5ED3C3',height=.57)
        ax.bar_label(rect,labels=[fmt(x) for x in vals],padding=4,color='#F5F8FC',fontsize=10)
        ax.set_xlim(0,max(vals)*1.24);ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x,pos:fmt(x)))
    ax.tick_params(colors='#D3E1EF',labelsize=9,length=0)
    ax.grid(axis='y' if kind=='line' else 'x',alpha=.13,color='white');ax.set_axisbelow(True)
    for s in ax.spines.values():s.set_visible(False)
    fig.text(.075,.025,'Source-derived Python preview  •  Power BI Desktop acceptance pending',fontsize=9,color='#98AFC2')
    fig.subplots_adjust(left=.30 if kind=='bar' else .13,right=.94,top=.76,bottom=.15)
    out=ROOT/p/'preview.png';fig.savefig(out,bbox_inches=None,facecolor=fig.get_facecolor());plt.close(fig)

p='01-retail-performance';f=read(p,'FactSales');f['Month']=pd.to_datetime(f.Date).dt.strftime('%Y-%m')
plot(p,'Retail trading | net invoiced value','Actual UK online retail records • December 2009–December 2011 • GBP',f.groupby('Month').LineValueGBP.sum(),lambda x:f'£{x/1e6:.1f}m','line')
p='02-supplier-risk';f=read(p,'FactAwards').merge(read(p,'DimCommodity'),on='CommodityKey')
plot(p,'Procurement | major award exposure','World Bank Group • reported award value only • USD',f.groupby('Commodity').AwardAmountUSD.sum().nlargest(7),lambda x:f'${x/1e6:.0f}m')
p='03-financial-benchmarking';f=read(p,'FactFinancials').merge(read(p,'DimCompany'),on='CompanyKey');f=f[f.YearEnd.eq(2026)];f['Margin']=f.OperatingIncomeUSD/f.RevenueUSD
f['Company']=f.Company.replace({'TARGET CORPORATION':'Target','Walmart Inc.':'Walmart','Kroger Co.':'Kroger'})
plot(p,'Retailer financial performance','FY ending January/February 2026 • operating margin • SEC 10-K',f.set_index('Company').Margin,lambda x:f'{x:.2%}')
p='04-manufacturing-energy';f=read(p,'FactEnergy')
plot(p,'Industrial energy | interval-average demand','DAEWOO Steel • 2018 • average kW by interval start hour',f.groupby('Hour').AverageDemandKW.mean(),lambda x:f'{x:.0f} kW','line')
p='05-customer-conversion';f=read(p,'FactCampaign').merge(read(p,'DimChannel'),on='ChannelKey')
plot(p,'Campaign conversion | contact channel','Portuguese bank • historical campaign records 2008–2010',f.groupby('Channel').Outcome.mean(),lambda x:f'{x:.1%}')
p='06-service-reporting';f=read(p,'FactRequests').merge(read(p,'DimDepartment'),on='DepartmentKey')
plot(p,'Service backlog | departments','Boston • cases opened in 2025 and overdue at December 31',f.groupby('Department').OverdueOpenAtCutoff.sum().nlargest(7),lambda x:f'{x:,.0f}')
