"""Reconcile DAX measure definitions against an independent SQLite implementation.
Run locally against real normalized CSVs; writes expected outputs and DAX Query View tests.
No results presented as executed DAX until Desktop runs the emitted queries.
"""
from pathlib import Path
import argparse, math, json, sqlite3, statistics, csv
import pandas as pd
from build_reports import CONFIG
ROOT=Path(__file__).resolve().parents[1]
class Median:
    def __init__(self):self.values=[]
    def step(self,x):
        if x is not None:self.values.append(x)
    def finalize(self):return statistics.median(self.values) if self.values else None
def sqlnum(v): return float(v) if v is not None else None
# Each scenario uses a visible report field, exercising data relationships and filter propagation.
# The SQL implementation only reads normalized outputs, never uses the original KPI generation code.
SCENARIOS={
 '01-retail-performance':[('All records',None),('UK customers',('DimCountry','Country','United Kingdom')),('Jan 2011',('DimDate','YearMonth','2011-01'))],
 '02-supplier-risk':[('All records',None),('Consulting',('DimCommodity','Commodity','CONSULTING')),('2024 awards',('DimDate','Year',2024))],
 '03-financial-benchmarking':[('All records',None),('Walmart',('DimCompany','Company','Walmart Inc.')),('Target',('DimCompany','Company','TARGET CORPORATION'))],
 '04-manufacturing-energy':[('All records',None),('Light load',('DimLoad','LoadType','Light_Load')),('Weekend',('FactEnergy','DayType','Weekend'))],
 '05-customer-conversion':[('All records',None),('Cellular',('DimChannel','Channel','cellular')),('Previously successful',('DimPriorOutcome','PriorOutcome','success'))],
 '06-service-reporting':[('All records',None),('2025 June openings',('DimDate','YearMonth','2025-06')),('PWD',('DimDepartment','Department','PWDx'))],
}
EXP={
 '01-retail-performance':{
 'Net invoiced value GBP':'SUM(LineValueGBP)',
 'Positive sales GBP':'SUM(CASE WHEN IsCreditOrNegative=0 AND Quantity>0 THEN LineValueGBP END)',
 'Negative line value GBP':'-SUM(CASE WHEN LineValueGBP<0 THEN LineValueGBP END)',
 'Sales invoices':'COUNT(DISTINCT CASE WHEN IsCreditOrNegative=0 AND Quantity>0 THEN InvoiceID END)',
 'Net units':'SUM(Quantity)','Credit or negative lines':'SUM(IsCreditOrNegative)',
 'Negative value rate':'-SUM(CASE WHEN LineValueGBP<0 THEN LineValueGBP END)/SUM(CASE WHEN IsCreditOrNegative=0 AND Quantity>0 THEN LineValueGBP END)',
 'Average positive invoice GBP':'SUM(CASE WHEN IsCreditOrNegative=0 AND Quantity>0 THEN LineValueGBP END)/COUNT(DISTINCT CASE WHEN IsCreditOrNegative=0 AND Quantity>0 THEN InvoiceID END)',
 'Positive credit line value GBP':'SUM(CASE WHEN IsCreditOrNegative=1 AND LineValueGBP>0 THEN LineValueGBP END)',
 'Top 10 SKU negative value GBP':'NULL'},
 '02-supplier-risk':{
 'Reported award value USD':'SUM(AwardAmountUSD)','Award records':'COUNT(*)','Value disclosed records':'COUNT(AwardAmountUSD)',
 'Suppliers (name-country combinations)':'COUNT(DISTINCT f.SupplierKey)','Disclosure rate':'1.0*COUNT(AwardAmountUSD)/COUNT(*)',
 'Undisclosed award records':'COUNT(*)-COUNT(AwardAmountUSD)','Undisclosed award share':'1.0*(COUNT(*)-COUNT(AwardAmountUSD))/COUNT(*)',
 'Mean disclosed award USD':'AVG(AwardAmountUSD)'},
 '03-financial-benchmarking':{
 'Revenue USD':'SUM(RevenueUSD)','Operating income USD':'SUM(OperatingIncomeUSD)','Net income USD':'SUM(NetIncomeUSD)','Operating cash flow USD':'SUM(OperatingCashFlowUSD)',
 'Operating margin':'1.0*SUM(OperatingIncomeUSD)/SUM(RevenueUSD)','Net margin':'1.0*SUM(NetIncomeUSD)/SUM(RevenueUSD)',
 'FY ending 2026 revenue USD':'SUM(CASE WHEN YearEnd=2026 THEN RevenueUSD END)',
 'FY ending 2026 operating income USD':'SUM(CASE WHEN YearEnd=2026 THEN OperatingIncomeUSD END)',
 'FY ending 2026 operating margin':'1.0*SUM(CASE WHEN YearEnd=2026 THEN OperatingIncomeUSD END)/SUM(CASE WHEN YearEnd=2026 THEN RevenueUSD END)',
 'FY ending 2026 operating cash flow USD':'SUM(CASE WHEN YearEnd=2026 THEN OperatingCashFlowUSD END)',
 'Operating cash flow margin':'1.0*SUM(OperatingCashFlowUSD)/SUM(RevenueUSD)',
 'FY ending 2026 OCF margin':'1.0*SUM(CASE WHEN YearEnd=2026 THEN OperatingCashFlowUSD END)/SUM(CASE WHEN YearEnd=2026 THEN RevenueUSD END)',
 'FY ending 2026 vs 2025 margin delta pp':'100*(1.0*SUM(CASE WHEN YearEnd=2026 THEN OperatingIncomeUSD END)/SUM(CASE WHEN YearEnd=2026 THEN RevenueUSD END)-1.0*SUM(CASE WHEN YearEnd=2025 THEN OperatingIncomeUSD END)/SUM(CASE WHEN YearEnd=2025 THEN RevenueUSD END))'},
 '04-manufacturing-energy':{
 'Energy kWh':'SUM(EnergyKWh)','Peak interval-average demand kW':'MAX(AverageDemandKW)','Mean interval-average demand kW':'AVG(AverageDemandKW)',
 'Intervals with lagging PF below 90%':'SUM(CASE WHEN LaggingPFPercent<90 THEN 1 ELSE 0 END)','Interval count':'COUNT(*)',
 'Low PF interval share':'AVG(CASE WHEN LaggingPFPercent<90 THEN 1.0 ELSE 0.0 END)','Interval load factor':'AVG(AverageDemandKW)/MAX(AverageDemandKW)',
 'Off-hours energy kWh':'SUM(CASE WHEN Hour<6 OR Hour>=22 THEN EnergyKWh END)','Off-hours energy share':'SUM(CASE WHEN Hour<6 OR Hour>=22 THEN EnergyKWh END)/SUM(EnergyKWh)'},
 '05-customer-conversion':{
 'Contact records':'COUNT(*)','Term deposit subscriptions':'SUM(Outcome)','Record conversion rate':'AVG(Outcome)',
 'Avg reported campaign contacts':'AVG(CampaignContacts)','Avg last call seconds':'AVG(LastCallSeconds)',
 'Unconverted records':'COUNT(*)-SUM(Outcome)','Contact records per subscription':'1.0*COUNT(*)/SUM(Outcome)'},
 '06-service-reporting':{
 'Requests opened in 2025':'COUNT(*)','Closed by 2025 year end':'SUM(ClosedByCutoff)',
 'Backlog at 2025 year end':'COUNT(*)-SUM(ClosedByCutoff)','Closed cases with target':'SUM(CASE WHEN ClosedByCutoff=1 AND HasTarget=1 THEN 1 ELSE 0 END)',
 'On-time closure rate (closed with target)':'1.0*SUM(MetTargetByCutoff)/SUM(CASE WHEN ClosedByCutoff=1 AND HasTarget=1 THEN 1 ELSE 0 END)',
 'Elapsed median resolution hours':'median(ResolutionHours)','Overdue open at year end':'SUM(OverdueOpenAtCutoff)',
 'Cohort closure rate':'1.0*SUM(ClosedByCutoff)/COUNT(*)','Target coverage rate':'AVG(HasTarget)',
 'Overdue backlog share':'1.0*SUM(OverdueOpenAtCutoff)/(COUNT(*)-SUM(ClosedByCutoff))'}
}
def table_refs(cfg):
    fact=cfg['fact']; joins=' '.join(f'JOIN "{dim}" ON f."{key}"="{dim}"."{key}"' for dim,key in cfg['links'].items())
    return f'FROM "{fact}" f '+joins
def where(cfg,flt):
    if not flt:return '',()
    dim,col,value=flt;alias='f' if dim==cfg['fact'] else f'"{dim}"'
    return f' WHERE {alias}."{col}"=?',(value,)
def selected(conn,p,c,flt):
    parts=EXP[p]; from_clause=table_refs(c); w,args=where(c,flt)
    # All rows are scalar aggregations; empty populations are prohibited for test scenarios.
    sql='SELECT '+','.join(f'{v} AS "{k}"' for k,v in parts.items())+' '+from_clause+w
    row=conn.execute(sql,args).fetchone()
    out=dict(zip(parts,row))
    count=conn.execute('SELECT COUNT(*) '+from_clause+w,args).fetchone()[0]
    assert count>0,(p,flt,'empty scenario')
    if p=='02-supplier-risk':
        supply=conn.execute('SELECT SUM(AwardAmountUSD) amt '+from_clause+w+' GROUP BY f.SupplierKey ORDER BY amt DESC',args).fetchall()
        amounts=[x[0] or 0 for x in supply];t=sum(amounts)
        out['Top 10 supplier value share']=sum(amounts[:10])/t
        out['Supplier HHI (0-10000)']=sum((a/t)**2 for a in amounts)*10000
    elif p=='03-financial-benchmarking':
        latest=conn.execute('SELECT MAX(f.YearEnd) '+from_clause+w,args).fetchone()[0]
        out['Assets at latest FY USD']=conn.execute('SELECT SUM(f.AssetsUSD) '+from_clause+(w+' AND ' if w else ' WHERE ')+'f.YearEnd=?',(*args,latest)).fetchone()[0]
    elif p=='05-customer-conversion':
        w2,a2=where(c,None if flt and flt[0]=='DimChannel' else flt)
        out['Contact volume share']=count/conn.execute('SELECT COUNT(*) '+from_clause+w2,a2).fetchone()[0]
    elif p=='06-service-reporting':
        dateflt=flt if flt and flt[0]=='DimDate' else None
        w2,a2=(' WHERE "'+dateflt[1]+'"=?',(dateflt[2],)) if dateflt else ('',())
        cut=conn.execute('SELECT date(MAX(Date),\'+1 day\') FROM DimDate'+w2,a2).fetchone()[0]+'T00:00:00'
        w3,a3=where(c,None if dateflt else flt)
        sql='SELECT COUNT(*) '+from_clause+(w3+' AND ' if w3 else ' WHERE ')+'OpenedAt<? AND (ClosedAt IS NULL OR ClosedAt>=?)'
        out['Backlog as of selected date']=conn.execute(sql,(*a3,cut,cut)).fetchone()[0]
    assert set(out)==set(c['measures']),(p,set(c['measures'])-set(out),set(out)-set(c['measures']))
    return out,count
def dax_lit(v):
    if isinstance(v,str):return '"'+v.replace('"','""')+'"'
    return str(v)
def tol(v):
    return max(1e-6,abs(v)*1e-11) if v is not None else 0
def dax_query(c,cases):
    exprs=[]
    for label,flt,metrics in cases:
        for name,value in metrics.items():
            a=f'[{name}]'
            if flt:
                t,k,v=flt;a=f'CALCULATE({a}, TREATAS({{{dax_lit(v)}}}, \'{t}\'[{k}]))'
            expected='BLANK()' if value is None else format(value,'.15g')
            tolerance=format(tol(value),'.15g')
            status='IF(ISBLANK(A), "PASS", "FAIL")' if value is None else f'IF(NOT ISBLANK(A) && ABS(A - {expected}) <= {tolerance}, "PASS", "FAIL")'
            exprs.append(f'    (VAR A = {a} RETURN ROW("Scenario", {dax_lit(label)}, "Measure", {dax_lit(name)}, "Expected", {expected}, "Actual", A, "Tolerance", {tolerance}, "Status", {status}))')
    return '// Initial real-data snapshot reconciliation. Run in Power BI Desktop DAX Query View after refresh.\n// Re-run scripts/reconcile.py after any source update; do not claim PASS until DAX executes.\nEVALUATE\nUNION(\n'+',\n'.join(exprs)+'\n)\nORDER BY [Scenario], [Measure]\n'
def validate_rows(conn,p,c):
    # Independent descriptive invariants at normalized fact grain.
    fact=c['fact']; idcol={'FactSales':'LineID','FactAwards':'AwardRowID','FactFinancials':'CompanyYearID','FactEnergy':'IntervalID','FactCampaign':'ContactRecordID','FactRequests':'CaseID'}[fact]
    n,unique=conn.execute(f'SELECT COUNT(*),COUNT(DISTINCT "{idcol}") FROM "{fact}"').fetchone()
    assert n==unique
    checks={
      'FactSales':['ABS(LineValueGBP - ROUND(UnitPriceGBP*Quantity,2)) > 0.011','UnitPriceGBP<=0 OR Quantity=0','IsCreditOrNegative NOT IN (0,1)'],
      'FactAwards':['AwardAmountUSD<0'],
      'FactFinancials':['RevenueUSD<=0 OR AssetsUSD<=0'],
      'FactEnergy':['EnergyKWh<0 OR ABS(AverageDemandKW-EnergyKWh*4)>0.00001','LaggingPFPercent<0 OR LaggingPFPercent>100'],
      'FactCampaign':['Outcome NOT IN (0,1)','CampaignContacts<1'],
      'FactRequests':['ClosedByCutoff NOT IN (0,1) OR HasTarget NOT IN (0,1) OR MetTargetByCutoff NOT IN (0,1) OR OverdueOpenAtCutoff NOT IN (0,1)','MetTargetByCutoff>ClosedByCutoff OR MetTargetByCutoff>HasTarget','OverdueOpenAtCutoff=1 AND ClosedByCutoff=1','ResolutionHours<0']
    }[fact]
    for condition in checks:
        assert conn.execute(f'SELECT COUNT(*) FROM "{fact}" WHERE '+condition).fetchone()[0]==0,(p,condition)
    return 1+len(checks)
def run():
    ap=argparse.ArgumentParser();ap.add_argument("--project",choices=["all",*CONFIG],default="all");args=ap.parse_args()
    report={}
    for p,c in CONFIG.items():
        if args.project not in ("all",p):continue
        d=ROOT/p; schema=json.loads((d/'schema.json').read_text())
        qa=json.loads((d/'qa.json').read_text())
        conn=sqlite3.connect(':memory:'); conn.create_aggregate('median',1,Median)
        for t,cols in schema.items():
            # Explicit text for code/identifier columns to preserve leading zeros.
            f=pd.read_csv(d/'data'/f'{t}.csv',dtype={col:str for col,typ in cols.items() if typ=='text'},low_memory=False)
            f.to_sql(t,conn,index=False)
            del f
        invariants=validate_rows(conn,p,c)
        cases=[]; checks=0
        for label,flt in SCENARIOS[p]:
            vals,count=selected(conn,p,c,flt)
            if label=='All records':
                assert count==qa['fact_rows']
                for k,v in qa['reference_kpis'].items():
                    assert math.isclose(vals[k],v,rel_tol=1e-10,abs_tol=1e-6),(p,k,vals[k],v)
                    checks+=1
            cases.append((label,flt,vals))
        conn.close()
        dest=d/'acceptance';dest.mkdir(exist_ok=True)
        (dest/'reconcile.dax').write_text(dax_query(c,cases))
        querydir=d/'report'/'Enterprise.SemanticModel'/'DAXQueries';querydir.mkdir(exist_ok=True)
        (querydir/'reconcile.dax').write_text(dax_query(c,cases))
        with (dest/'expected.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f,lineterminator="\n");w.writerow(['Scenario','Measure','Expected','Tolerance','DesktopStatus'])
            for label,_,vals in cases:
                for k,v in vals.items():w.writerow([label,k,'' if v is None else format(v,'.15g'),format(tol(v),'.15g'),'PENDING'])
        out={'source_snapshot_retrieved':qa['source_snapshot_retrieved'],'SQL_vs_initial_python_KPIs':checks,'SQL_fact_grain_and_value_invariants':invariants,
             'DAX_test_cases_prepared':sum(len(v) for _,_,v in cases),'scenarios':[x[0] for x in cases],
             'status':'SQL RECONCILED; DAX EXECUTION PENDING'}
        (dest/'reconciliation.json').write_text(json.dumps(out,indent=2)+'\n');report[p]=out
        print(p,out,flush=True)
    if args.project=='all':(ROOT/'reconciliation-summary.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':run()
