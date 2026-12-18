"""Independent data contract assertions and whole-dataset KPI reference outputs."""
import csv, json, math, statistics
from pathlib import Path
from decimal import Decimal
from collections import defaultdict
R=Path(__file__).resolve().parents[1]
C=json.loads((R/'scripts'/'contract.json').read_text())
def load(p,t):
 with (p/'data'/f'{t}.csv').open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
def total(rows,k):return sum(float(r[k]) for r in rows if r[k]!='')
def rat(n,d):return n/d if d else None
def close(a,b,tol=.021):assert abs(a-b)<tol,(a,b)
results={}
for name,c in C.items():
 p=R/name; fact=load(p,c['fact']); assert len(fact)==len({r[c['key']] for r in fact})
 for t,k in [('DimDate','Date'),*zip(c['dims'],c['keys'])]:
  dim=load(p,t); d={r[k] for r in dim}; assert len(d)==len(dim); assert {r[k] for r in fact}<=d
 if name.startswith('01'):
  for r in fact:
   close(float(r['NetSales']),float(r['Units'])*float(r['UnitPrice'])*(1-float(r['DiscountRate'])))
   assert (int(r['Units'])<0)==bool(int(r['Returned']))
  revenue=total(fact,'NetSales'); cogs=total(fact,'COGS');metrics={'Net Sales':round(revenue,2),'COGS':round(cogs,2),'Gross Profit':round(revenue-cogs,2),'Gross Margin %':rat(revenue-cogs,revenue),'Net Units':total(fact,'Units')}
 elif name.startswith('02'):
  for r in fact:
   assert 0<=int(r['ReceivedQty'])<=int(r['OrderedQty'])
   assert bool(r['ReceiptDate'])==bool(int(r['IsReceived']))
   assert bool(int(r['OnTimeInFull']))==bool(r['ReceiptDate'] and r['ReceiptDate']<=r['DueDate'] and r['OrderedQty']==r['ReceivedQty'])
   close(float(r['OrderedValue']),float(r['OrderedQty'])*float(r['UnitPrice']))
  received=total(fact,'IsReceived');metrics={'Committed Spend':round(total(fact,'OrderedValue'),2),'PO Lines':len(fact),'Received Lines':received,'OTIF % (Received)':rat(total(fact,'OnTimeInFull'),received),'Open Lines':len(fact)-received,'Overdue Open Lines':sum(not r['ReceiptDate'] and r['DueDate']<='2026-12-31' for r in fact)}
 elif name.startswith('03'):
  accounts={r['AccountKey']:r['Class'] for r in load(p,'DimAccount')}
  def signed(k):return sum(float(r[k])*(1 if accounts[r['AccountKey']]=='Revenue' else -1) for r in fact)
  revenue=sum(float(r['ActualEUR']) for r in fact if accounts[r['AccountKey']]=='Revenue')
  actual=signed('ActualEUR'); budget=signed('BudgetEUR');metrics={'Revenue':round(revenue,2),'Operating Profit':round(actual,2),'Budget Operating Profit':round(budget,2),'Favorable Variance':round(actual-budget,2),'Operating Margin %':rat(actual,revenue)}
  assert len({(r['Date'],r['AccountKey'],r['CostCenterKey']) for r in fact})==len(fact)
  assert all(float(r['ActualEUR'])>=0 and float(r['BudgetEUR'])>=0 for r in fact)
  assert 0<actual/revenue<.5  # sanity gate for this fictional profitable business
 elif name.startswith('04'):
  for r in fact:
   assert 0<=int(r['GoodUnits'])<=int(r['TotalUnits'])
   assert 0<=float(r['IdealGoodMinutes'])<=float(r['IdealTotalMinutes'])<=float(r['RunMinutes'])<=float(r['PlannedMinutes'])
   close(float(r['IdealGoodMinutes']),float(r['GoodUnits'])*float(r['IdealCycleMinutes']))
  planned=total(fact,'PlannedMinutes');run=total(fact,'RunMinutes');ideal=total(fact,'IdealTotalMinutes');good=total(fact,'IdealGoodMinutes');metrics={'Planned Minutes':planned,'Downtime Minutes':planned-run,'Availability %':rat(run,planned),'Performance %':rat(ideal,run),'Weighted Quality %':rat(good,ideal),'OEE %':rat(good,planned)}
  close(metrics['Availability %']*metrics['Performance %']*metrics['Weighted Quality %'],metrics['OEE %'],1e-8)
 elif name.startswith('05'):
  for r in fact:
   close(float(r['EndingMRR']),float(r['StartingMRR'])+float(r['NewMRR'])+float(r['ExpansionMRR'])-float(r['ContractionMRR'])-float(r['ChurnedMRR']))
  assert len({(r['CustomerKey'],r['Date']) for r in fact})==len(fact)
  m=[r for r in fact if r['Date']=='2026-12-01'];starting=total(m,'StartingMRR')
  metrics={'Ending MRR':total(m,'EndingMRR'),'Active Customers':total(m,'EndingCustomer'),'New MRR (all time)':total(fact,'NewMRR'),'Churned MRR (all time)':total(fact,'ChurnedMRR'),'Monthly NRR % (Dec 2026)':rat(starting+total(m,'ExpansionMRR')-total(m,'ContractionMRR')-total(m,'ChurnedMRR'),starting),'Monthly Logo Churn % (Dec 2026)':rat(total(m,'Churned'),total(m,'StartingCustomer'))}
 else:
  lookup={r['PriorityKey']:r for r in load(p,'DimPriority')}
  for r in fact:
   pr=lookup[r['PriorityKey']]
   assert bool(r['RespondedAt'])==bool(int(r['IsResponded']))
   assert bool(r['ClosedAt'])==bool(int(r['IsClosed']))
   if r['ClosedAt']:assert r['RespondedAt'] and r['OpenedAt']<=r['RespondedAt']<=r['ClosedAt']
   assert bool(int(r['ResponseMet']))==bool(r['ResponseHours'] and float(r['ResponseHours'])<=float(pr['ResponseSLAHours']))
   assert bool(int(r['ResolutionMet']))==bool(r['ResolutionHours'] and float(r['ResolutionHours'])<=float(pr['ResolutionSLAHours']))
  closed=total(fact,'IsClosed');responded=total(fact,'IsResponded'); durations=[float(r['ResolutionHours']) for r in fact if r['ResolutionHours']]; scores=[float(r['CSAT']) for r in fact if r['CSAT']]
  metrics={'Opened Tickets':len(fact),'Closed Tickets':closed,'Responded Tickets':responded,'Response SLA % (Responded)':rat(total(fact,'ResponseMet'),responded),'Resolution SLA % (Closed)':rat(total(fact,'ResolutionMet'),closed),'Avg Resolution Hours':statistics.mean(durations),'Median Resolution Hours':statistics.median(durations),'CSAT Average':statistics.mean(scores),'CSAT Responses':len(scores),'Reopen Rate %':rat(total(fact,'Reopened'),closed),'Backlog EOD':len(fact)-closed}
 result={'data_contract':'PASS','fact_rows':len(fact),'filter_scope':'All dates and dimensions (December 2026 for explicitly labeled subscription monthly KPIs). Ratios are fractions.','reference_metrics':metrics,'desktop_verification':'PENDING — no claim that DAX or report visuals have been executed'}
 (p/'qa.json').write_text(json.dumps(result,indent=2)+'\n');results[name]=result
 print(f"{name}: PASS — {len(fact):,} fact rows")
(R/'qa-summary.json').write_text(json.dumps(results,indent=2)+'\n')
