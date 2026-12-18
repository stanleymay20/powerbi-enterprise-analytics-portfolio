"""Acquire public source data, normalize six enterprise models and compute reference KPIs.
No simulated replacements. Raw snapshots stay local. Dates/units and exclusions are explicit.
"""
from pathlib import Path
import argparse, csv, hashlib, io, json, os, re, time, urllib.request, zipfile
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'.raw'; RAW.mkdir(exist_ok=True)
ASOF='2026-12-18'
WBG='https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice?datasetId=DS00028&resourceId=RS00025&top=1000&type=json&skip='
BOSTON='https://data.boston.gov/dataset/8048697b-ad64-4bfc-b090-ee00169f2323/resource/9d7c2214-4709-478a-a2e8-fb2020a5bb94/download/lagan_311_open_data_2025_rvsd3.csv'
URLS={
 'retail.zip':'https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip',
 'steel.zip':'https://archive.ics.uci.edu/static/public/851/steel+industry+energy+consumption.zip',
 'bank.zip':'https://archive.ics.uci.edu/static/public/222/bank+marketing.zip',
 'walmart.json':'https://data.sec.gov/api/xbrl/companyfacts/CIK0000104169.json',
 'target.json':'https://data.sec.gov/api/xbrl/companyfacts/CIK0000027419.json',
 'kroger.json':'https://data.sec.gov/api/xbrl/companyfacts/CIK0000056873.json',
 'boston.csv':BOSTON,
}
PROJECTS=['01-retail-performance','02-supplier-risk','03-financial-benchmarking','04-manufacturing-energy','05-customer-conversion','06-service-reporting']
SPECS={}
def download(url):
    ua=os.getenv('PUBLIC_DATA_USER_AGENT','Public BI portfolio educational research')
    req=urllib.request.Request(url,headers={'User-Agent':ua,'Accept':'*/*'})
    with urllib.request.urlopen(req,timeout=120) as response:
        return response.read()
def acquire(name):
    p=RAW/name
    if not p.exists():
        p.write_bytes(download(URLS[name]))
        time.sleep(.25)
    return p
def procurement_source():
    p=RAW/'procurement.json'
    if not p.exists():
        rows=[]
        while True:
            result=json.loads(download(WBG+str(len(rows))))
            page=result['data']
            if not page: break
            rows.extend(page)
            if len(rows)>=int(result['count']): break
            time.sleep(.3)
        if len(rows)!=int(result['count']): raise ValueError('Procurement pagination incomplete')
        p.write_text(json.dumps(rows,ensure_ascii=False))
    return p
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def save(p,t,df,key=None):
    if df.empty: raise ValueError(f'{p} {t}: empty')
    if key and (df[key].isna().any() or df[key].duplicated().any()):
        raise ValueError(f'{p} {t}: invalid key {key}')
    folder=ROOT/p/'data'; folder.mkdir(parents=True,exist_ok=True)
    df.to_csv(folder/f'{t}.csv',index=False,date_format='%Y-%m-%dT%H:%M:%S')
    SPECS.setdefault(p,{})[t]={c:('date' if c=='Date' else 'datetime' if pd.api.types.is_datetime64_any_dtype(df[c]) else 'logical' if pd.api.types.is_bool_dtype(df[c]) else 'int' if pd.api.types.is_integer_dtype(df[c]) else 'number' if pd.api.types.is_numeric_dtype(df[c]) else 'text') for c in df.columns}
def dim(p,t,df,cols,key):
    # A stable surrogate key for the observed category combination, without inventing categories.
    df=df.copy()
    d=df[cols].fillna('Unknown').astype(str).drop_duplicates().sort_values(cols).reset_index(drop=True)
    d.insert(0,key,range(1,len(d)+1))
    for c in cols: df[c]=df[c].fillna('Unknown').astype(str)
    out=df.merge(d,on=cols,how='left',validate='many_to_one')
    if out[key].isna().any() or len(out)!=len(df): raise ValueError('Broken dimension relationship')
    save(p,t,d,key)
    return out.drop(columns=cols)
def date_dim(p,dates):
    d=pd.DataFrame({'Date':pd.date_range(dates.min(),dates.max(),freq='D')})
    d['Year']=d.Date.dt.year; d['MonthNo']=d.Date.dt.month; d['Month']=d.Date.dt.strftime('%b')
    d['YearMonth']=d.Date.dt.strftime('%Y-%m'); d['Quarter']=d.Date.dt.quarter
    save(p,'DimDate',d,'Date')
def stats(p,source_files,metrics,rows,exclusions):
    def clean(x):
        if pd.isna(x): return None
        if hasattr(x,'item'): x=x.item()
        return round(x,6) if isinstance(x,float) else x
    return {'status':'REAL SOURCE DATA VALIDATED (Python; not Power BI Desktop)',
        'source_snapshot_retrieved':'2026-12-18' if os.getenv('PORTFOLIO_INITIAL_SNAPSHOT')=='1' else pd.Timestamp.now(tz='UTC').date().isoformat(),
        'source_files':{q.name:{'sha256':sha(q),'bytes':q.stat().st_size} for q in source_files},
        'fact_rows':int(rows),'reference_kpis':{k:clean(v) for k,v in metrics.items()},
        'data_quality':exclusions}
def retail():
    p=PROJECTS[0]; f=acquire('retail.zip')
    with zipfile.ZipFile(f) as z, z.open('online_retail_II.xlsx') as b:
        sheets=pd.read_excel(io.BytesIO(b.read()),sheet_name=None,engine='openpyxl',dtype={'Invoice':str,'StockCode':str})
    d=pd.concat(sheets.values(),ignore_index=True); raw=len(d)
    d=d.rename(columns={'Invoice':'InvoiceID','StockCode':'SKU','Description':'Description','Quantity':'Quantity','InvoiceDate':'Timestamp','Price':'UnitPriceGBP','Country':'Country'})
    d['Timestamp']=pd.to_datetime(d.Timestamp,errors='coerce')
    d['UnitPriceGBP']=pd.to_numeric(d.UnitPriceGBP,errors='coerce')
    d['Quantity']=pd.to_numeric(d.Quantity,errors='coerce')
    d['InvoiceID']=d.InvoiceID.astype('string').str.strip()
    # numeric sales and C-prefixed credit invoices only; zero-price and non-transaction adjustments excluded
    mask=d.InvoiceID.str.fullmatch(r'[Cc]?\d+').fillna(False)&d.SKU.notna()&d.Timestamp.notna()&d.Quantity.ne(0)&d.Quantity.notna()&d.UnitPriceGBP.gt(0)
    d=d.loc[mask,['InvoiceID','SKU','Description','Quantity','Timestamp','UnitPriceGBP','Country']].copy()
    d['Date']=d.Timestamp.dt.normalize(); d['LineValueGBP']=(d.Quantity*d.UnitPriceGBP).round(2)
    d['IsCreditOrNegative']=d.InvoiceID.str.upper().str.startswith('C')|d.Quantity.lt(0)
    # No customer identifiers are retained. Identical invoice lines can be legitimate, so don't deduplicate.
    d['LineID']=range(1,len(d)+1)
    prod=d[['SKU','Description']].dropna(subset=['Description']).drop_duplicates('SKU',keep='last')
    d=d.drop(columns='Description').merge(prod,on='SKU',how='left',validate='many_to_one')
    d=dim(p,'DimProduct',d,['SKU','Description'],'ProductKey')
    d=dim(p,'DimCountry',d,['Country'],'CountryKey')
    date_dim(p,d.Date); save(p,'FactSales',d,'LineID')
    positive=d.loc[~d.IsCreditOrNegative & d.Quantity.gt(0)]
    metrics={'Net invoiced value GBP':d.LineValueGBP.sum(),'Positive sales GBP':positive.LineValueGBP.sum(),'Negative line value GBP':-d.loc[d.LineValueGBP.lt(0),'LineValueGBP'].sum(),
             'Sales invoices':positive.InvoiceID.nunique(),'Net units':d.Quantity.sum(),'Credit or negative lines':d.IsCreditOrNegative.sum()}
    return stats(p,[f],metrics,len(d),{'raw_rows':raw,'excluded_invalid_zero_non_invoice_rows':raw-len(d),'credit_positive_quantity_rows':int((d.IsCreditOrNegative & d.Quantity.gt(0)).sum())})
def procurement():
    p=PROJECTS[1]; f=procurement_source(); d=pd.read_json(f); raw=len(d)
    d=d.drop_duplicates().copy()
    d['Date']=pd.to_datetime(d.award_date,format='%d-%b-%Y',errors='raise')
    d['AwardAmountUSD']=pd.to_numeric(d.contract_award_amount,errors='coerce')
    if d.AwardAmountUSD.dropna().lt(0).any(): raise ValueError('Negative award')
    d=d.rename(columns={'supplier':'Supplier','supplier_country':'RegistrationCountry','commodity_category':'Commodity','wbg_organization':'Institution','quarter_and_fiscal_year':'WBGFiscalPeriod','selection_number':'SelectionNumber'})
    d=d[['Date','Supplier','RegistrationCountry','Commodity','Institution','WBGFiscalPeriod','SelectionNumber','AwardAmountUSD']]
    d=d.sort_values(['Date','Supplier','Commodity','SelectionNumber'],na_position='last').reset_index(drop=True)
    d['AwardRowID']=range(1,len(d)+1)
    d=dim(p,'DimSupplier',d,['Supplier','RegistrationCountry'],'SupplierKey')
    d=dim(p,'DimCommodity',d,['Commodity'],'CommodityKey')
    d=dim(p,'DimInstitution',d,['Institution'],'InstitutionKey')
    date_dim(p,d.Date); save(p,'FactAwards',d,'AwardRowID')
    supply=d.groupby('SupplierKey').AwardAmountUSD.sum()
    return stats(p,[f],{'Reported award value USD':d.AwardAmountUSD.sum(),'Award records':len(d),'Value disclosed records':d.AwardAmountUSD.notna().sum(),
        'Suppliers (name-country combinations)':d.SupplierKey.nunique(),'Top 10 supplier value share':supply.nlargest(10).sum()/supply.sum(),'Supplier HHI (0-10000)':((supply/supply.sum())**2).sum()*10000},
        len(d),{'raw_rows':raw,'exact_duplicate_rows_removed':raw-len(d),'unknown_award_amount_rows':int(d.AwardAmountUSD.isna().sum())})
def annual_facts(data,tag_options,instant=False):
    for tag in tag_options:
        vals=data.get(tag,{}).get('units',{}).get('USD',[])
        by={}
        for v in vals:
            if v.get('form') not in ('10-K','10-K/A') or v.get('filed','')>ASOF: continue
            end=pd.Timestamp(v['end']); year=end.year
            if year not in range(2021,2027) or end.month not in (1,2): continue
            if instant:
                if 'start' in v: continue
            else:
                if 'start' not in v or not 350 <= (end-pd.Timestamp(v['start'])).days <= 380: continue
            old=by.get(year)
            if old is None or (v['filed'],v['accn'])>(old['filed'],old['accn']): by[year]=v
        # A single tag across all six periods, never mix concepts across years.
        if len(by)==6: return by,tag
    raise ValueError(f'No complete annual series for {tag_options}')
def finance():
    p=PROJECTS[2]; files=[acquire(x+'.json') for x in ('walmart','target','kroger')]
    rows=[]; provenance=[]
    for f in files:
        obj=json.loads(f.read_text()); facts=obj['facts']['us-gaap']; name=obj['entityName']
        tags={'RevenueUSD':['Revenues','RevenueFromContractWithCustomerExcludingAssessedTax','SalesRevenueNet'] if f.stem=='walmart' else ['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet'],
              'OperatingIncomeUSD':['OperatingIncomeLoss'],'NetIncomeUSD':['NetIncomeLoss'],'OperatingCashFlowUSD':['NetCashProvidedByUsedInOperatingActivities'],'AssetsUSD':['Assets']}
        extracted={m:annual_facts(facts,t,m=='AssetsUSD') for m,t in tags.items()}
        for fy in range(2021,2027):
            end=extracted['RevenueUSD'][0][fy]['end']
            r={'Company':name,'CIK':str(obj['cik']),'YearEnd':fy,'Date':pd.Timestamp(end)}
            for m,(series,tag) in extracted.items():
                v=series[fy]
                if v['end']!=end: raise ValueError(f'Inconsistent date {name} {fy} {m}')
                r[m]=v['val']
                provenance.append({'Company':name,'YearEnd':fy,'Metric':m,'Tag':tag,'PeriodEnd':end,'Filed':v['filed'],'Accession':v['accn'],'ValueUSD':v['val']})
            rows.append(r)
    d=pd.DataFrame(rows); d['CompanyYearID']=range(1,len(d)+1)
    d=dim(p,'DimCompany',d,['Company','CIK'],'CompanyKey')
    date_dim(p,d.Date); save(p,'FactFinancials',d,'CompanyYearID')
    pd.DataFrame(provenance).to_csv(ROOT/p/'data'/'filing-provenance.csv',index=False)
    latest=d[d.YearEnd.eq(2026)]
    return stats(p,files,{'FY ending 2026 revenue USD':latest.RevenueUSD.sum(),'FY ending 2026 operating income USD':latest.OperatingIncomeUSD.sum(),
        'FY ending 2026 operating margin':latest.OperatingIncomeUSD.sum()/latest.RevenueUSD.sum(),'FY ending 2026 operating cash flow USD':latest.OperatingCashFlowUSD.sum()},
        len(d),{'companies':3,'annual_periods_per_company':6,'all_facts_from_10K_10KA':True,'tag_and_filing_accession_recorded':True})
def steel():
    p=PROJECTS[3]; f=acquire('steel.zip')
    with zipfile.ZipFile(f) as z: d=pd.read_csv(z.open('Steel_industry_data.csv'),encoding='utf-8-sig')
    d['TimestampEnd']=pd.to_datetime(d.date,format='%d/%m/%Y %H:%M',errors='raise')
    d['TimestampStart']=d.TimestampEnd-pd.Timedelta(minutes=15)
    d=d.rename(columns={'Usage_kWh':'EnergyKWh','Lagging_Current_Power_Factor':'LaggingPFPercent','Load_Type':'LoadType'})
    d['AverageDemandKW']=d.EnergyKWh*4; d['Date']=d.TimestampStart.dt.normalize(); d['Hour']=d.TimestampStart.dt.hour
    d['IntervalID']=range(1,len(d)+1)
    d['DayType']=d.TimestampStart.dt.dayofweek.map(lambda x:'Weekend' if x>=5 else 'Weekday')
    if d.TimestampStart.duplicated().any() or d.EnergyKWh.lt(0).any() or d.TimestampStart.sort_values().diff().dropna().ne(pd.Timedelta(minutes=15)).any(): raise ValueError('Invalid interval series')
    d=dim(p,'DimLoad',d[['IntervalID','Date','TimestampStart','Hour','DayType','LoadType','EnergyKWh','AverageDemandKW','LaggingPFPercent']],['LoadType'],'LoadKey')
    date_dim(p,d.Date); save(p,'FactEnergy',d,'IntervalID')
    return stats(p,[f],{'Energy kWh':d.EnergyKWh.sum(),'Peak interval-average demand kW':d.AverageDemandKW.max(),'Mean interval-average demand kW':d.AverageDemandKW.mean(),'Intervals with lagging PF below 90%':d.LaggingPFPercent.lt(90).sum()},len(d),{'duplicate_intervals':0,'missing_15_min_intervals':0,'end_timestamp_shifted_to_interval_start':True})
def bank():
    p=PROJECTS[4]; f=acquire('bank.zip')
    with zipfile.ZipFile(f) as z, zipfile.ZipFile(io.BytesIO(z.read('bank-additional.zip'))) as inner:
        d=pd.read_csv(inner.open('bank-additional/bank-additional-full.csv'),sep=';')
    if not set(d.y.unique())=={'yes','no'}: raise ValueError('Unexpected label')
    d=d.rename(columns={'contact':'Channel','month':'Month','day_of_week':'Weekday','poutcome':'PriorOutcome','campaign':'CampaignContacts','duration':'LastCallSeconds','previous':'PreviousContacts'})
    d['Outcome']=d.y.eq('yes').astype(int); d['ContactRecordID']=range(1,len(d)+1)
    d['MonthNo']=d.Month.map(dict(zip(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'],range(1,13))))
    d['ContactBand']=pd.cut(d.CampaignContacts,[0,1,3,6,999],labels=['1','2–3','4–6','7+']).astype(str)
    d=d[['ContactRecordID','Channel','Month','MonthNo','Weekday','PriorOutcome','CampaignContacts','LastCallSeconds','PreviousContacts','ContactBand','Outcome']]
    d=dim(p,'DimChannel',d,['Channel'],'ChannelKey'); d=dim(p,'DimPriorOutcome',d,['PriorOutcome'],'PriorOutcomeKey')
    save(p,'FactCampaign',d,'ContactRecordID')
    return stats(p,[f],{'Contact records':len(d),'Term deposit subscriptions':d.Outcome.sum(),'Record conversion rate':d.Outcome.mean(),'Avg reported campaign contacts':d.CampaignContacts.mean(),'Avg last call seconds':d.LastCallSeconds.mean()},len(d),{'raw_rows':len(d),'personal_demographic_fields_excluded':True,'no_unique_customer_id_or_exact_calendar_date':True})
def service():
    p=PROJECTS[5]; f=acquire('boston.csv')
    cols=['case_enquiry_id','open_dt','sla_target_dt','closed_dt','case_status','subject','department','reason','neighborhood','source']
    d=pd.read_csv(f,usecols=cols,dtype={'case_enquiry_id':str},low_memory=False)
    raw=len(d); d=d.drop_duplicates().copy()
    d['OpenedAt']=pd.to_datetime(d.open_dt,format='mixed',errors='coerce')
    d['ClosedAt']=pd.to_datetime(d.closed_dt,format='mixed',errors='coerce')
    d['TargetAt']=pd.to_datetime(d.sla_target_dt,format='mixed',errors='coerce')
    d=d[d.OpenedAt.dt.year.eq(2025)&d.case_enquiry_id.notna()].copy()
    duplicates=int(d.case_enquiry_id.duplicated().sum())
    if duplicates: raise ValueError('Non-unique Boston case identifiers require review')
    # Evaluate at the calendar-year cutoff, not current live status. Ignore closures earlier than opening.
    invalid_close=d.ClosedAt.lt(d.OpenedAt)
    invalid_target=d.TargetAt.lt(d.OpenedAt)
    d.loc[invalid_close,'ClosedAt']=pd.NaT
    d.loc[invalid_target,'TargetAt']=pd.NaT
    d['Date']=d.OpenedAt.dt.normalize(); cutoff=pd.Timestamp('2026-01-01')
    d['ClosedByCutoff']=(d.ClosedAt.notna()&d.ClosedAt.lt(cutoff)).astype(int)
    d['HasTarget']=d.TargetAt.notna().astype(int)
    d['MetTargetByCutoff']=(d.ClosedByCutoff.eq(1)&d.TargetAt.notna()&d.ClosedAt.le(d.TargetAt)).astype(int)
    d['ResolutionHours']=((d.ClosedAt-d.OpenedAt).dt.total_seconds()/3600).where(d.ClosedByCutoff.eq(1))
    d['OverdueOpenAtCutoff']=(d.ClosedByCutoff.eq(0)&d.TargetAt.notna()&d.TargetAt.lt(cutoff)).astype(int)
    d=d.rename(columns={'case_enquiry_id':'CaseID','subject':'Subject','department':'Department','reason':'Reason','neighborhood':'Neighborhood','source':'Channel'})
    d=d[['CaseID','Date','OpenedAt','ClosedAt','TargetAt','ClosedByCutoff','HasTarget','MetTargetByCutoff','ResolutionHours','OverdueOpenAtCutoff','Subject','Department','Reason','Neighborhood','Channel']]
    d=dim(p,'DimDepartment',d,['Department','Subject'],'DepartmentKey')
    d=dim(p,'DimReason',d,['Reason'],'ReasonKey')
    d=dim(p,'DimNeighborhood',d,['Neighborhood'],'NeighborhoodKey')
    date_dim(p,d.Date); save(p,'FactRequests',d,'CaseID')
    elig=d.ClosedByCutoff.eq(1)&d.HasTarget.eq(1)
    return stats(p,[f],{'Requests opened in 2025':len(d),'Closed by 2025 year end':d.ClosedByCutoff.sum(),'Backlog at 2025 year end':len(d)-d.ClosedByCutoff.sum(),
        'Closed cases with target':elig.sum(),'On-time closure rate (closed with target)':d.MetTargetByCutoff.sum()/elig.sum(),'Elapsed median resolution hours':d.ResolutionHours.median(),'Overdue open at year end':d.OverdueOpenAtCutoff.sum()},
        len(d),{'raw_rows':raw,'excluded_rows':raw-len(d),'invalid_close_timestamps_nulled':int(invalid_close.sum()),'invalid_target_timestamps_nulled':int(invalid_target.sum()),'precise_addresses_photos_and_free_text_excluded':True})
FUNCS=[retail,procurement,finance,steel,bank,service]
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--project',choices=['all',*PROJECTS],default='all'); args=a.parse_args()
    summary={}
    for p,fn in zip(PROJECTS,FUNCS):
        if args.project not in ('all',p): continue
        print('Processing',p,flush=True)
        result=fn(); summary[p]=result
        (ROOT/p/'qa.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
        (ROOT/p/'schema.json').write_text(json.dumps(SPECS[p],indent=2)+'\n')
        print(p, result['fact_rows'],result['reference_kpis'],flush=True)
    if args.project=='all':
        (ROOT/'qa-summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
