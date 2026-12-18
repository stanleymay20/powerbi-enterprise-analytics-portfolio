"""Generate deterministic, fictitious portfolio datasets; no company or personal data."""
import csv, random, datetime as dt, json
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
SEED=202701; rng=random.Random(SEED)
START=dt.date(2024,1,1); END=dt.date(2026,12,31)
DATES=[START+dt.timedelta(days=i) for i in range((END-START).days+1)]
def choose(v): return rng.choice(v)
def day(): return choose(DATES)
def money(v): return round(v,2)
def out(project,name,rows):
    p=ROOT/project/'data'/f'{name}.csv'; p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def date_rows(): return [dict(Date=str(d),Year=d.year,Month=d.month,MonthName=d.strftime('%b'),YearMonth=d.strftime('%Y-%m'),Quarter=f'Q{(d.month-1)//3+1}',Weekday=d.strftime('%A')) for d in DATES]
def basic(project): out(project,'DimDate',date_rows())
def dim(project,name,key,entries):
    rows=[{key:i, **x} for i,x in enumerate(entries,1)];out(project,name,rows);return rows
# 01 retail: transaction-line grain, discounts and returns explicitly separated.
p='01-retail-performance'; basic(p)
stores=dim(p,'DimStore','StoreKey',[dict(Store=f'Store {i:02}',Region=choose(['North','East','South','West']),Format=choose(['Urban','Suburban','Superstore'])) for i in range(1,31)])
products=dim(p,'DimProduct','ProductKey',[dict(Product=f'SKU-{i:03}',Category=choose(['Fresh','Grocery','Beverages','Household','Frozen']),UnitCost=money(rng.uniform(.8,35))) for i in range(1,121)])
rows=[]
for i in range(1,40001):
    d=day(); s=choose(stores); product=choose(products); q=rng.randint(1,12); price=money(product['UnitCost']*rng.uniform(1.15,1.8)); disc=choose([0,0,0,.05,.1,.2]); returned=int(rng.random()<.028); sign=-1 if returned else 1
    rows.append(dict(LineKey=i,Date=d,StoreKey=s['StoreKey'],ProductKey=product['ProductKey'],Units=sign*q,UnitPrice=price,DiscountRate=disc,NetSales=money(sign*q*price*(1-disc)),COGS=money(sign*q*product['UnitCost']),Returned=returned))
out(p,'FactSales',rows)
# 02 supplier: one purchase order line; receipt date (blank for open), ordered and received quantity.
p='02-supplier-risk'; basic(p)
sup=dim(p,'DimSupplier','SupplierKey',[dict(Supplier=f'Supplier {i:02}',Region=choose(['EU','UK','Other']),Criticality=choose(['High','Medium','Low'])) for i in range(1,61)])
items=dim(p,'DimItem','ItemKey',[dict(Item=f'Part {i:03}',Category=choose(['Packaging','Components','Materials','Consumables'])) for i in range(1,101)])
rows=[]
for i in range(1,22001):
    d=day(); s=choose(sup); item=choose(items); due=d+dt.timedelta(days=rng.randint(3,28)); delay=rng.choices([-4,-2,0,1,3,7,14,30],[10,14,27,10,12,10,5,2])[0]; received=due+dt.timedelta(days=delay); q=rng.randint(10,500); actual=received if received<=END and rng.random()>.025 else None; received_qty=0 if not actual else (q if rng.random()>.08 else rng.randint(1,q-1)); price=money(rng.uniform(2,80))
    rows.append(dict(POKey=i,Date=d,SupplierKey=s['SupplierKey'],ItemKey=item['ItemKey'],DueDate=due,ReceiptDate=actual or '',OrderedQty=q,ReceivedQty=received_qty,UnitPrice=price,OrderedValue=money(q*price),IsReceived=int(actual is not None),OnTimeInFull=int(actual is not None and actual<=due and received_qty==q)))
out(p,'FactPurchaseOrders',rows)
# 03 CFO: one cost-center x account x month; positive magnitudes, revenue/expense class.
p='03-financial-planning'; basic(p)
cc=dim(p,'DimCostCenter','CostCenterKey',[dict(CostCenter=f'Division {i:02}',BusinessUnit=choose(['Retail','Services','Distribution','Digital'])) for i in range(1,21)])
acc=dim(p,'DimAccount','AccountKey',[dict(Account=a,Class=c) for a,c in [('Product revenue','Revenue'),('Service revenue','Revenue'),('Direct materials','COGS'),('Direct labor','COGS'),('Marketing','Opex'),('Facilities','Opex'),('Technology','Opex'),('Administration','Opex')]])
rows=[]; i=0
for d in [x for x in DATES if x.day==1]:
 for c in cc:
  # A shared revenue base keeps the fictional P&L internally plausible.
  scale=(1+0.055*(d.year-2024))*(1.12 if d.month in [11,12] else 1)
  base=(150000+c['CostCenterKey']*6500)*scale
  shares={1:.70,2:.30,3:.34,4:.20,5:.065,6:.075,7:.055,8:.075}
  for a in acc:
   i+=1; plan=money(base*shares[a['AccountKey']]*rng.uniform(.92,1.08)); actual=money(plan*rng.uniform(.89,1.14));rows.append(dict(EntryKey=i,Date=d,CostCenterKey=c['CostCenterKey'],AccountKey=a['AccountKey'],ActualEUR=actual,BudgetEUR=plan))
out(p,'FactFinance',rows)
# 04 manufacturing: shift-machine grain with ideal cycle, planned time, run time, output.
p='04-manufacturing-oee'; basic(p)
machines=dim(p,'DimMachine','MachineKey',[dict(Machine=f'Machine {i:02}',Plant=choose(['Plant A','Plant B','Plant C']),Line=choose(['Assembly','Packing','Machining'])) for i in range(1,21)])
shifts=dim(p,'DimShift','ShiftKey',[dict(Shift='Early'),dict(Shift='Late'),dict(Shift='Night')])
rows=[]; i=0
for d in DATES:
 for m in machines:
  if rng.random()<.65:
   sh=choose(shifts); i+=1; planned=480; stop=rng.randint(0,125); run=planned-stop; cyc=choose([.5,.75,1,1.25,1.5]); total=int(run/cyc*rng.uniform(.65,.99)); good=int(total*rng.uniform(.92,1))
   rows.append(dict(ShiftLogKey=i,Date=d,MachineKey=m['MachineKey'],ShiftKey=sh['ShiftKey'],PlannedMinutes=planned,RunMinutes=run,TotalUnits=total,GoodUnits=good,IdealCycleMinutes=cyc,IdealTotalMinutes=money(total*cyc),IdealGoodMinutes=money(good*cyc)))
out(p,'FactProduction',rows)
# 05 SaaS: one customer-month; subscriptions with start, end, upgrade, churn.
p='05-customer-revenue'; basic(p)
months=[x for x in DATES if x.day==1]
customers=dim(p,'DimCustomer','CustomerKey',[dict(Customer=f'Account {i:04}',Segment=choose(['SMB','Mid-market','Enterprise']),AcquisitionChannel=choose(['Organic','Referral','Paid','Partner']),CohortDate=str(choose(months[:-2]))) for i in range(1,2001)])
plans=dim(p,'DimPlan','PlanKey',[dict(Plan='Starter',BaseMRR=49),dict(Plan='Growth',BaseMRR=149),dict(Plan='Business',BaseMRR=399)])
rows=[]; i=0
for c in customers:
 start=dt.date.fromisoformat(c['CohortDate']); plan=choose(plans); previous=0; cancelled=False
 for d in months:
  if d<start or cancelled: continue
  i+=1; churn=previous>0 and rng.random()<.04; current=0 if churn else plan['BaseMRR']; rows.append(dict(CustomerMonthKey=i,Date=d,CustomerKey=c['CustomerKey'],PlanKey=plan['PlanKey'],StartingMRR=previous,EndingMRR=current,NewMRR=current if not previous else 0,ChurnedMRR=previous if churn else 0,ExpansionMRR=max(0,current-previous) if previous and not churn else 0,ContractionMRR=max(0,previous-current) if not churn else 0,Churned=int(churn),StartingCustomer=int(previous>0),EndingCustomer=int(current>0)));previous=current;cancelled=churn
  if not churn and rng.random()<.06: plan=choose(plans)
out(p,'FactSubscriptions',rows)
# 06 service: one ticket; elapsed-hour metrics (not business-hour SLA); time cut-off is explicit.
p='06-service-reporting'; basic(p)
teams=dim(p,'DimTeam','TeamKey',[dict(Team=x,Function=y) for x,y in [('Retail IT','IT'),('Data Reporting','Analytics'),('POS Support','IT'),('Customer Operations','Service'),('Logistics Support','Operations'),('Finance Systems','Finance')]])
priority=dim(p,'DimPriority','PriorityKey',[dict(Priority=x,ResponseSLAHours=a,ResolutionSLAHours=b) for x,a,b in [('P1',1,8),('P2',4,24),('P3',12,72),('P4',24,120)]])
cutoff=dt.datetime.combine(END,dt.time(23,59,59))
rows=[]
for i in range(1,30001):
 d=day(); opened=dt.datetime.combine(d,dt.time(rng.randint(0,23),rng.randint(0,59))); team=choose(teams); pr=rng.choices(priority,[5,20,45,30])[0]; response=round(rng.lognormvariate(-.1,.9)*pr['ResponseSLAHours']*.65,2); resolution=round(max(response,rng.lognormvariate(.1,.85)*pr['ResolutionSLAHours']*.6),2); responded=opened+dt.timedelta(hours=response); closed=opened+dt.timedelta(hours=resolution); responded=responded if responded<=cutoff else None; closed=closed if closed<=cutoff else None; csat=choose([2,3,4,4,5,5,5]) if closed and rng.random()<.40 else ''
 rows.append(dict(TicketKey=i,Date=d,TeamKey=team['TeamKey'],PriorityKey=pr['PriorityKey'],OpenedAt=opened.isoformat(sep=' '),RespondedAt=responded.isoformat(sep=' ') if responded else '',ClosedAt=closed.isoformat(sep=' ') if closed else '',ResponseHours=response if responded else '',ResolutionHours=resolution if closed else '',IsResponded=int(responded is not None),IsClosed=int(closed is not None),ResponseMet=int(responded is not None and response<=pr['ResponseSLAHours']),ResolutionMet=int(closed is not None and resolution<=pr['ResolutionSLAHours']),CSAT=csat,Reopened=int(closed is not None and rng.random()<.065)))
out(p,'FactTickets',rows)
print('All six fictional datasets generated (seed='+str(SEED)+').')
