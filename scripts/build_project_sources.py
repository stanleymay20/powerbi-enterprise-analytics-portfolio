"""Write project build guides and typed Power Query sources from the data contract."""
import csv, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P={
'01-retail-performance':dict(title='Retail Performance Intelligence',fact='FactSales',key='LineKey',dims=['DimStore','DimProduct'],keys=['StoreKey','ProductKey'],question='Which stores and categories drive margin, and where do discounts or returns erode performance?',audience='Retail director, category manager',grain='One signed transaction line; returns are negative sales and COGS.',pages=['Executive overview: net sales, gross profit, margin, year-on-year trend','Store performance: region/store ranking and drill-through','Category and promotion diagnostics: discount bands, returns and margin scatter'],measures='''Net Sales = SUM(FactSales[NetSales])
COGS = SUM(FactSales[COGS])
Gross Profit = [Net Sales] - [COGS]
Gross Margin % = DIVIDE([Gross Profit], [Net Sales])
Net Units = SUM(FactSales[Units])
Return Lines % = DIVIDE(CALCULATE(COUNTROWS(FactSales), FactSales[Returned] = 1), COUNTROWS(FactSales))
Sales LY = CALCULATE([Net Sales], SAMEPERIODLASTYEAR(DimDate[Date]))
Sales YoY % = DIVIDE([Net Sales] - [Sales LY], [Sales LY])
''',limits='No physical inventory or promotion causal attribution. Return Lines % is a line-count ratio, not a customer return rate.'),
'02-supplier-risk':dict(title='Supply Chain & Supplier Risk Intelligence',fact='FactPurchaseOrders',key='POKey',dims=['DimSupplier','DimItem'],keys=['SupplierKey','ItemKey'],question='Which critical suppliers need intervention because they are late, incomplete or costly?',audience='Procurement director, supply-chain manager',grain='One purchase order line; receipt is a single recorded receipt, not a delivery-event history.',pages=['Procurement overview: spend commitments and OTIF by month','Supplier scorecard: criticality, spend and OTIF scatter','Exception queue: overdue unreceived orders at reporting cut-off, supplier detail'],measures='''Committed Spend = SUM(FactPurchaseOrders[OrderedValue])
PO Lines = COUNTROWS(FactPurchaseOrders)
Received Lines = SUM(FactPurchaseOrders[IsReceived])
OTIF % (Received) = DIVIDE(SUM(FactPurchaseOrders[OnTimeInFull]), [Received Lines])
Open Lines = [PO Lines] - [Received Lines]
Fill Rate % = DIVIDE(SUM(FactPurchaseOrders[ReceivedQty]), SUM(FactPurchaseOrders[OrderedQty]))
Overdue Open Lines = CALCULATE(COUNTROWS(FactPurchaseOrders), FactPurchaseOrders[IsReceived] = 0, FactPurchaseOrders[DueDate] <= DATE(2026,12,31))
''',limits='OTIF denominator is received lines; open or overdue obligations reported separately. Open and fill metrics are snapshot-to-cutoff for order cohorts, not historical backlog. No external risk intelligence.'),
'03-financial-planning':dict(title='CFO Financial Planning & Analysis',fact='FactFinance',key='EntryKey',dims=['DimCostCenter','DimAccount'],keys=['CostCenterKey','AccountKey'],question='Which divisions explain monthly budget variance and operating profit?',audience='Finance director, controller',grain='One cost center × account × month; revenue and expense magnitudes are positive.',pages=['CFO overview: actual vs budget, gross profit and operating margin','P&L matrix: account groups by month, variance and conditional formatting','Budget variance decomposition: division/account waterfall and drill-through'],measures='''Revenue = CALCULATE(SUM(FactFinance[ActualEUR]), DimAccount[Class] = "Revenue")
Cost of Sales = CALCULATE(SUM(FactFinance[ActualEUR]), DimAccount[Class] = "COGS")
Operating Expenses = CALCULATE(SUM(FactFinance[ActualEUR]), DimAccount[Class] = "Opex")
Gross Profit = [Revenue] - [Cost of Sales]
Operating Profit = [Gross Profit] - [Operating Expenses]
Operating Margin % = DIVIDE([Operating Profit], [Revenue])
Budget Operating Profit = SUMX(FactFinance, IF(RELATED(DimAccount[Class]) = "Revenue", FactFinance[BudgetEUR], -FactFinance[BudgetEUR]))
Favorable Variance = SUMX(FactFinance, IF(RELATED(DimAccount[Class]) = "Revenue", FactFinance[ActualEUR] - FactFinance[BudgetEUR], FactFinance[BudgetEUR] - FactFinance[ActualEUR]))
''',limits='P&L only; cash flow and balance-sheet analysis require additional accounting tables. Budget variance is positive when favorable.'),
'04-manufacturing-oee':dict(title='Manufacturing & Operational Excellence',fact='FactProduction',key='ShiftLogKey',dims=['DimMachine','DimShift'],keys=['MachineKey','ShiftKey'],question='Where are production capacity and quality losses concentrated?',audience='Plant manager, continuous improvement lead',grain='One observed machine-shift record; missing shifts are not represented as downtime.',pages=['Operations overview: OEE, throughput and loss trends','Plant and machine bottlenecks: availability, performance and quality','Shift diagnostics: downtime heatmap and drill-through'],measures='''Planned Minutes = SUM(FactProduction[PlannedMinutes])
Run Minutes = SUM(FactProduction[RunMinutes])
Downtime Minutes = [Planned Minutes] - [Run Minutes]
Availability % = DIVIDE([Run Minutes], [Planned Minutes])
Performance % = DIVIDE(SUM(FactProduction[IdealTotalMinutes]), [Run Minutes])
Weighted Quality % = DIVIDE(SUM(FactProduction[IdealGoodMinutes]), SUM(FactProduction[IdealTotalMinutes]))
OEE % = DIVIDE(SUM(FactProduction[IdealGoodMinutes]), [Planned Minutes])
Defect Units = SUM(FactProduction[TotalUnits]) - SUM(FactProduction[GoodUnits])
''',limits='Time-weighted quality is used to aggregate machines with different ideal cycle times; direct OEE equals ideal good minutes / planned minutes. No predictive maintenance claim.'),
'05-customer-revenue':dict(title='Customer & Revenue Intelligence',fact='FactSubscriptions',key='CustomerMonthKey',dims=['DimCustomer','DimPlan'],keys=['CustomerKey','PlanKey'],question='Where is recurring revenue leaking, and which acquisition cohorts retain subscribers?',audience='SaaS revenue operations director',grain='One customer per active or churn month; rows end after cancellation.',pages=['Revenue overview: ending MRR, new MRR and churn','MRR movement: new, expansion, contraction and churn waterfall','Cohort retention: acquisition month, reporting month and segment'],measures='''Ending MRR = VAR PeriodMonth = DATE(YEAR(MAX(DimDate[Date])), MONTH(MAX(DimDate[Date])), 1) RETURN CALCULATE(SUM(FactSubscriptions[EndingMRR]), REMOVEFILTERS(DimDate), DimDate[Date] = PeriodMonth)
Active Customers = VAR PeriodMonth = DATE(YEAR(MAX(DimDate[Date])), MONTH(MAX(DimDate[Date])), 1) RETURN CALCULATE(SUM(FactSubscriptions[EndingCustomer]), REMOVEFILTERS(DimDate), DimDate[Date] = PeriodMonth)
New MRR = SUM(FactSubscriptions[NewMRR])
Expansion MRR = SUM(FactSubscriptions[ExpansionMRR])
Contraction MRR = SUM(FactSubscriptions[ContractionMRR])
Churned MRR = SUM(FactSubscriptions[ChurnedMRR])
Monthly NRR % = IF(HASONEVALUE(DimDate[YearMonth]), DIVIDE(SUM(FactSubscriptions[StartingMRR]) + [Expansion MRR] - [Contraction MRR] - [Churned MRR], SUM(FactSubscriptions[StartingMRR])))
Monthly Logo Churn % = IF(HASONEVALUE(DimDate[YearMonth]), DIVIDE(SUM(FactSubscriptions[Churned]), SUM(FactSubscriptions[StartingCustomer])))
Cohort Retention % = VAR Period = DATE(YEAR(MAX(DimDate[Date])),MONTH(MAX(DimDate[Date])),1) VAR Cohort = SELECTEDVALUE(DimCustomer[CohortDate]) RETURN IF(NOT ISBLANK(Cohort) && Period >= Cohort, DIVIDE([Active Customers], CALCULATE(COUNTROWS(DimCustomer),REMOVEFILTERS(DimPlan))))
''',limits='Flow measures sum across months; MRR and customers are end-of-period snapshots. NRR and logo churn valid at single-month grain only. Cohort ratio requires cohort row, month column and no plan slicer on this visual. LTV is deliberately not claimed without margin and retention assumptions.'),
'06-service-reporting':dict(title='Enterprise Service & Reporting Automation',fact='FactTickets',key='TicketKey',dims=['DimTeam','DimPriority'],keys=['TeamKey','PriorityKey'],question='Which service teams and priorities miss service-level targets, and where is backlog increasing?',audience='Service reporting lead, operations manager, EDEKA-style BI team',grain='One ticket attributed to its opening date. SLA hours are elapsed, not business hours.',pages=['Service executive view: tickets, SLA attainment, trend, CSAT and backlog','Team and priority scorecard: response vs resolution, volume and reopen rate','Backlog and exceptions: aging, overdue unresolved tickets, ticket drill-through','Operational reporting: refresh timestamp, definitions, source-to-report reconciliation'],measures='''Opened Tickets = COUNTROWS(FactTickets)
Responded Tickets = SUM(FactTickets[IsResponded])
Closed Tickets = SUM(FactTickets[IsClosed])
Response SLA % (Responded) = DIVIDE(SUM(FactTickets[ResponseMet]), [Responded Tickets])
Resolution SLA % (Closed) = DIVIDE(SUM(FactTickets[ResolutionMet]), [Closed Tickets])
Avg Resolution Hours = AVERAGE(FactTickets[ResolutionHours])
Median Resolution Hours = MEDIAN(FactTickets[ResolutionHours])
CSAT Average = AVERAGE(FactTickets[CSAT])
CSAT Responses = COUNT(FactTickets[CSAT])
Reopen Rate % = DIVIDE(SUM(FactTickets[Reopened]), [Closed Tickets])
Backlog EOD = VAR Cut = MAX(DimDate[Date]) + 1 RETURN COUNTROWS(FILTER(CALCULATETABLE(FactTickets, REMOVEFILTERS(DimDate)), FactTickets[OpenedAt] < Cut && (ISBLANK(FactTickets[ClosedAt]) || FactTickets[ClosedAt] >= Cut)))
Closed Actual Period = VAR StartDate = MIN(DimDate[Date]) VAR EndDate = MAX(DimDate[Date]) + 1 RETURN COUNTROWS(FILTER(CALCULATETABLE(FactTickets, REMOVEFILTERS(DimDate)), NOT ISBLANK(FactTickets[ClosedAt]) && FactTickets[ClosedAt] >= StartDate && FactTickets[ClosedAt] < EndDate))
''',limits='SLA rates explicitly exclude unanswered/unclosed tickets; overdue open cases must be visible separately. Closed Tickets is closed by cutoff among tickets opened in the selected period, not closed-volume by close date. Closed Actual Period assumes a contiguous range. No actual EDEKA data.')
}
def infer(col,values):
 if col in ['Date','DueDate','ReceiptDate','CohortDate']:return 'type date'
 if col.endswith('At'):return 'type datetime'
 if col.endswith('Key') or col in ['Year','Month','Units','Returned','OrderedQty','ReceivedQty','IsReceived','OnTimeInFull','PlannedMinutes','RunMinutes','TotalUnits','GoodUnits','IsResponded','IsClosed','ResponseMet','ResolutionMet','CSAT','Reopened','Churned','StartingCustomer','EndingCustomer']:return 'Int64.Type'
 if all(v=='' or v.lstrip('-').replace('.','',1).isdigit() for v in values):return 'type number'
 return 'type text'
for folder, c in P.items():
 p=ROOT/folder; (p/'power-query').mkdir(exist_ok=True); (p/'dax').mkdir(exist_ok=True); (p/'report').mkdir(exist_ok=True);(p/'report'/'.gitkeep').touch()
 (p/'dax'/'measures.dax').write_text('// Create each line as an individual measure in Power BI Desktop.\n'+c['measures'])
 for f in (p/'data').glob('*.csv'):
  with f.open(newline='') as stream:
   reader=csv.DictReader(stream); first=[]
   for _,row in zip(range(150),reader):first.append(row)
   types=', '.join('{"'+col+'", '+infer(col,[r[col] for r in first])+'}' for col in reader.fieldnames)
  (p/'power-query'/f'{f.stem}.m').write_text(f'''let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "{f.name}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{{types}}}, "en-US")
in
    Typed
''')
 rels=['DimDate[Date] (1) → '+c['fact']+'[Date] (*)']+[f"{d}[{k}] (1) → {c['fact']}[{k}] (*)" for d,k in zip(c['dims'],c['keys'])]
 pages='\n'.join(f'{i+1}. {v}' for i,v in enumerate(c['pages']))
 (p/'README.md').write_text(f'''# {c['title']}

**Status:** Source + reproducible data starter; native report not yet created or validated.

## Business brief
- Decision question: {c['question']}
- Audience: {c['audience']}
- Fact grain: {c['grain']}
- Source: wholly synthetic seeded CSVs for 2024–2026. No company or personal records.

## Semantic model
{chr(10).join('- '+x for x in rels)}

Use single-direction relationships from dimensions to fact; mark DimDate as the date table.
Do not connect duplicate lookup dimensions by bidirectional relationships.

## Report pages
{pages}

## Build and validate
1. Open a new Power BI Desktop report. Create a text parameter named DataRoot pointing to this project's absolute data directory. For each .m file in power-query/, create a blank query named after the file and replace the advanced editor contents.
2. Build the relationships above. Disable auto date/time if possible, sort MonthName by Month, and mark the date table.
3. Create each measure in dax/measures.dax separately; use currency, percentages and counts appropriately.
4. Build the specified pages, use slicers and relevant drill-through, accessible colours, titles, units and clear denominators.
5. Compare against this project's qa.json (generated by the independent Python validation script) with no filters and with selected date or team filters. Record discrepancies; do not claim passed DAX or visual tests until Desktop results match.
6. Save as a Power BI Project (.pbip) into report/ with the .Report and .SemanticModel folders. Capture actual PNG screenshots after refresh; document a performance-analyzer check.
7. Record a 2-minute demo and 3 measured insights. Include screenshots and test evidence in this README after validation.

## Assumptions and limitations
{c['limits']}
''')
(ROOT/'scripts'/'contract.json').write_text(json.dumps({k:{'fact':v['fact'],'key':v['key'],'dims':v['dims'],'keys':v['keys']} for k,v in P.items()},indent=2))
