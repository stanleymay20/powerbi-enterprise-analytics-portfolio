"""Portfolio-specific decision pages and advanced measures.
Definitions are independent of the snapshot's observed values.
"""
ADVANCED={
 '01-retail-performance': {
  'measures': {
   'Average positive invoice GBP':('DIVIDE([Positive sales GBP],[Sales invoices])','£#,0.00'),
   'Positive credit line value GBP':('CALCULATE(SUM(FactSales[LineValueGBP]),FactSales[IsCreditOrNegative]=TRUE(),FactSales[LineValueGBP]>0)','£#,0.00'),
   'Top 10 SKU negative value GBP':('VAR V=[Negative line value GBP] VAR R=RANKX(ALLSELECTED(DimProduct[SKU]),[Negative line value GBP],V,DESC,Dense) RETURN IF(ISINSCOPE(DimProduct[SKU]) && V>0 && R<=10,V,BLANK())','£#,0.00')},
  'slicers':[('DimCountry','Country'),('DimDate','Year')],
  'cards':['Average positive invoice GBP','Negative line value GBP','Credit or negative lines'],
  'charts':[('clusteredBarChart','DimCountry','Country','Negative value rate','Negative line value / positive sales by country'),('lineChart','DimDate','YearMonth','Average positive invoice GBP','Monthly positive sales per invoice')],
  'page':'Commercial quality','source':'UCI Online Retail II | 2009–2011 | GBP; Dec 2011 partial'},
 '02-supplier-risk': {
  'measures': {
   'Undisclosed award records':('[Award records]-[Value disclosed records]','#,0'),
   'Undisclosed award share':('DIVIDE([Undisclosed award records],[Award records])','0.0%'),
   'Mean disclosed award USD':('DIVIDE([Reported award value USD],[Value disclosed records])','$#,0')},
  'slicers':[('DimCommodity','Commodity'),('DimInstitution','Institution')],
  'cards':['Supplier HHI (0-10000)','Undisclosed award records','Disclosure rate'],
  'charts':[('clusteredBarChart','DimCommodity','Commodity','Top 10 supplier value share','Top-ten supplier share within each commodity'),('clusteredColumnChart','DimDate','Year','Disclosure rate','Award amount disclosure by year')],
  'page':'Supplier exposure and disclosure','source':'World Bank Group | major corporate contract awards | disclosed USD'},
 '03-financial-benchmarking': {
  'measures': {
   'Operating cash flow margin':('DIVIDE([Operating cash flow USD],[Revenue USD])','0.0%'),
   'FY ending 2026 OCF margin':('CALCULATE([Operating cash flow margin],KEEPFILTERS(FactFinancials[YearEnd]=2026))','0.0%'),
   'FY ending 2026 vs 2025 margin delta pp':('VAR M26=CALCULATE([Operating margin],REMOVEFILTERS(DimDate),FactFinancials[YearEnd]=2026) VAR M25=CALCULATE([Operating margin],REMOVEFILTERS(DimDate),FactFinancials[YearEnd]=2025) RETURN (M26-M25)*100','0.00 "pp"')},
  'slicers':[('DimCompany','Company'),('FactFinancials','YearEnd')],
  'cards':['FY ending 2026 OCF margin','FY ending 2026 vs 2025 margin delta pp','Assets at latest FY USD'],
  'charts':[('clusteredBarChart','DimCompany','Company','FY ending 2026 vs 2025 margin delta pp','Operating margin change from FY ending 2025 to 2026'),('lineChart','FactFinancials','YearEnd','Operating cash flow margin','Cash generation relative to revenue')],
  'page':'Profit and cash generation','source':'SEC EDGAR | Walmart, Target, Kroger | fiscal-year-end USD'},
 '04-manufacturing-energy': {
  'measures': {
   'Interval load factor':('DIVIDE([Mean interval-average demand kW],[Peak interval-average demand kW])','0.0%'),
   'Off-hours energy kWh':('CALCULATE([Energy kWh],KEEPFILTERS(FILTER(ALL(FactEnergy[Hour]),FactEnergy[Hour]<6 || FactEnergy[Hour]>=22)))','#,0.0'),
   'Off-hours energy share':('DIVIDE([Off-hours energy kWh],[Energy kWh])','0.0%')},
  'slicers':[('DimLoad','LoadType'),('FactEnergy','DayType')],
  'cards':['Interval load factor','Off-hours energy share','Intervals with lagging PF below 90%'],
  'charts':[('clusteredColumnChart','FactEnergy','Hour','Low PF interval share','Low lagging PF intervals by hour'),('clusteredBarChart','DimLoad','LoadType','Interval load factor','Mean / peak interval demand by load type')],
  'page':'Energy demand and power factor','source':'DAEWOO Steel | observed 2018 15-minute intervals | kWh / kW'},
 '05-customer-conversion': {
  'measures': {
   'Unconverted records':('[Contact records]-[Term deposit subscriptions]','#,0'),
   'Contact records per subscription':('DIVIDE([Contact records],[Term deposit subscriptions])','0.00'),
   'Contact volume share':('DIVIDE([Contact records],CALCULATE([Contact records],REMOVEFILTERS(DimChannel)))','0.0%')},
  'slicers':[('DimChannel','Channel'),('DimPriorOutcome','PriorOutcome')],
  'cards':['Unconverted records','Avg reported campaign contacts','Contact records per subscription'],
  'charts':[('clusteredColumnChart','FactCampaign','ContactBand','Record conversion rate','Conversion by contact frequency band'),('clusteredBarChart','DimChannel','Channel','Contact volume share','Observed contact mix by channel')],
  'page':'Contact economics and conversion','source':'UCI Bank Marketing | 2008–2010 | historical association, not causation'},
 '06-service-reporting': {
  'measures': {
   'Cohort closure rate':('DIVIDE([Closed by 2025 year end],[Requests opened in 2025])','0.0%'),
   'Target coverage rate':('DIVIDE(SUM(FactRequests[HasTarget]),[Requests opened in 2025])','0.0%'),
   'Overdue backlog share':('DIVIDE([Overdue open at year end],[Backlog at 2025 year end])','0.0%')},
  'slicers':[('DimDepartment','Department'),('DimDate','YearMonth')],
  'cards':['Cohort closure rate','Overdue backlog share','Target coverage rate'],
  'charts':[('clusteredBarChart','DimDepartment','Department','Overdue open at year end','Open and overdue at 2025 year end'),('clusteredColumnChart','DimDate','YearMonth','On-time closure rate (closed with target)','On-time closure by opening month')],
  'page':'Backlog and target coverage','source':'City of Boston 311 | cases opened in 2025 | cutoff Dec 31'},
}
THEME={
 'name':'Stanley | Enterprise Analytics',
 'dataColors':['#087E8B','#185ABD','#E6A23C','#678095','#6E56CF','#BE4E54','#2B8C6A','#7795AD'],
 'background':'#FFFFFF','foreground':'#142C43','tableAccent':'#087E8B',
 'good':'#2B8C6A','neutral':'#E6A23C','bad':'#BE4E54',
 'textClasses':{
  'title':{'fontFace':'Segoe UI Semibold','fontSize':13,'color':'#142C43'},
  'header':{'fontFace':'Segoe UI Semibold','fontSize':12,'color':'#142C43'},
  'label':{'fontFace':'Segoe UI','fontSize':10,'color':'#536B7D'},
  'callout':{'fontFace':'Segoe UI Semibold','fontSize':26,'color':'#142C43'},
 }
}
