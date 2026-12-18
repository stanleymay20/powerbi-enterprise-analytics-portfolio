"""Generate reviewable PBIP drafts, semantic models, and M/DAX source from real-data schemas.
The generated files are desktop acceptance candidates, not verified Power BI renderings.
"""
import json, hashlib, re, shutil
from report_enhancements import ADVANCED, THEME
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S='https://developer.microsoft.com/json-schemas/fabric/item/report/'
CONFIG={
'01-retail-performance':{'title':'Retail Trading Intelligence','fact':'FactSales','links':{'DimDate':'Date','DimProduct':'ProductKey','DimCountry':'CountryKey'},
'measures':{
'Net invoiced value GBP':('SUM(FactSales[LineValueGBP])','£#,0.00'),
'Positive sales GBP':('CALCULATE(SUM(FactSales[LineValueGBP]),FactSales[IsCreditOrNegative]=FALSE(),FactSales[Quantity]>0)','£#,0.00'),
'Negative line value GBP':('-CALCULATE(SUM(FactSales[LineValueGBP]),FactSales[LineValueGBP]<0)','£#,0.00'),
'Sales invoices':('CALCULATE(DISTINCTCOUNT(FactSales[InvoiceID]),FactSales[IsCreditOrNegative]=FALSE(),FactSales[Quantity]>0)','#,0'),
'Net units':('SUM(FactSales[Quantity])','#,0'),
'Credit or negative lines':('CALCULATE(COUNTROWS(FactSales),FactSales[IsCreditOrNegative]=TRUE())','#,0'),
'Negative value rate':('DIVIDE([Negative line value GBP],[Positive sales GBP])','0.0%')},
'cards':['Net invoiced value GBP','Sales invoices','Negative value rate'],
'charts':[('lineChart','DimDate','YearMonth','Net invoiced value GBP','Monthly net invoiced value'),('clusteredBarChart','DimCountry','Country','Positive sales GBP','Sales by customer country'),('clusteredBarChart','DimProduct','SKU','Negative line value GBP','Negative line value by SKU'),('clusteredColumnChart','DimDate','YearMonth','Sales invoices','Monthly invoice count')]},
'02-supplier-risk':{'title':'Procurement Concentration Intelligence','fact':'FactAwards','links':{'DimDate':'Date','DimSupplier':'SupplierKey','DimCommodity':'CommodityKey','DimInstitution':'InstitutionKey'},
'measures':{
'Reported award value USD':('SUM(FactAwards[AwardAmountUSD])','$#,0'),
'Award records':('COUNTROWS(FactAwards)','#,0'),
'Value disclosed records':('COUNT(FactAwards[AwardAmountUSD])','#,0'),
'Suppliers (name-country combinations)':('DISTINCTCOUNT(FactAwards[SupplierKey])','#,0'),
'Disclosure rate':('DIVIDE([Value disclosed records],[Award records])','0.0%'),
'Top 10 supplier value share':('VAR Suppliers = ADDCOLUMNS(VALUES(DimSupplier[SupplierKey]),"Amt",[Reported award value USD]) RETURN DIVIDE(SUMX(TOPN(10,Suppliers,[Amt],DESC,DimSupplier[SupplierKey],ASC),[Amt]),[Reported award value USD])','0.0%'),
'Supplier HHI (0-10000)':('VAR TotalValue=[Reported award value USD] RETURN 10000*SUMX(VALUES(DimSupplier[SupplierKey]),POWER(DIVIDE([Reported award value USD],TotalValue),2))','0.0')},
'cards':['Reported award value USD','Award records','Top 10 supplier value share'],
'charts':[('lineChart','DimDate','Year','Reported award value USD','Award value by calendar year'),('clusteredBarChart','DimCommodity','Commodity','Reported award value USD','Reported value by commodity'),('clusteredBarChart','DimSupplier','RegistrationCountry','Reported award value USD','Supplier registration geography'),('clusteredBarChart','DimInstitution','Institution','Award records','Award records by institution')]},
'03-financial-benchmarking':{'title':'Public Retailer Financial Benchmarking','fact':'FactFinancials','links':{'DimDate':'Date','DimCompany':'CompanyKey'},
'measures':{
'Revenue USD':('SUM(FactFinancials[RevenueUSD])','$#,0'),
'Operating income USD':('SUM(FactFinancials[OperatingIncomeUSD])','$#,0'),
'Net income USD':('SUM(FactFinancials[NetIncomeUSD])','$#,0'),
'Operating cash flow USD':('SUM(FactFinancials[OperatingCashFlowUSD])','$#,0'),
'Operating margin':('DIVIDE([Operating income USD],[Revenue USD])','0.0%'),
'Net margin':('DIVIDE([Net income USD],[Revenue USD])','0.0%'),
'Assets at latest FY USD':('VAR Y=MAX(FactFinancials[YearEnd]) RETURN CALCULATE(SUM(FactFinancials[AssetsUSD]),FactFinancials[YearEnd]=Y)','$#,0'),
'FY ending 2026 revenue USD':('CALCULATE([Revenue USD],FactFinancials[YearEnd]=2026)','$#,0'),
'FY ending 2026 operating income USD':('CALCULATE([Operating income USD],FactFinancials[YearEnd]=2026)','$#,0'),
'FY ending 2026 operating margin':('CALCULATE([Operating margin],FactFinancials[YearEnd]=2026)','0.0%'),
'FY ending 2026 operating cash flow USD':('CALCULATE([Operating cash flow USD],FactFinancials[YearEnd]=2026)','$#,0')},
'cards':['FY ending 2026 revenue USD','FY ending 2026 operating margin','FY ending 2026 operating cash flow USD'],
'charts':[('lineChart','FactFinancials','YearEnd','Revenue USD','Revenue by fiscal year ending'),('clusteredBarChart','DimCompany','Company','FY ending 2026 operating margin','FY ending 2026 operating margin'),('clusteredBarChart','DimCompany','Company','FY ending 2026 operating cash flow USD','FY ending 2026 operating cash flow'),('lineChart','FactFinancials','YearEnd','Net margin','Net margin by fiscal year ending')]},
'04-manufacturing-energy':{'title':'Industrial Energy Intelligence','fact':'FactEnergy','links':{'DimDate':'Date','DimLoad':'LoadKey'},
'measures':{
'Energy kWh':('SUM(FactEnergy[EnergyKWh])','#,0.0'),
'Peak interval-average demand kW':('MAX(FactEnergy[AverageDemandKW])','#,0.0'),
'Mean interval-average demand kW':('AVERAGE(FactEnergy[AverageDemandKW])','#,0.0'),
'Intervals with lagging PF below 90%':('CALCULATE(COUNTROWS(FactEnergy),FactEnergy[LaggingPFPercent]<90)','#,0'),
'Interval count':('COUNTROWS(FactEnergy)','#,0'),
'Low PF interval share':('DIVIDE([Intervals with lagging PF below 90%],[Interval count])','0.0%')},
'cards':['Energy kWh','Peak interval-average demand kW','Low PF interval share'],
'charts':[('lineChart','DimDate','YearMonth','Energy kWh','Monthly measured energy'),('clusteredColumnChart','FactEnergy','Hour','Mean interval-average demand kW','Average demand by hour'),('clusteredBarChart','DimLoad','LoadType','Energy kWh','Energy by recorded load type'),('clusteredColumnChart','FactEnergy','DayType','Low PF interval share','Low power-factor share by day type')]},
'05-customer-conversion':{'title':'Customer Campaign Conversion Intelligence','fact':'FactCampaign','links':{'DimChannel':'ChannelKey','DimPriorOutcome':'PriorOutcomeKey'},
'measures':{
'Contact records':('COUNTROWS(FactCampaign)','#,0'),
'Term deposit subscriptions':('SUM(FactCampaign[Outcome])','#,0'),
'Record conversion rate':('DIVIDE([Term deposit subscriptions],[Contact records])','0.0%'),
'Avg reported campaign contacts':('AVERAGE(FactCampaign[CampaignContacts])','0.00'),
'Avg last call seconds':('AVERAGE(FactCampaign[LastCallSeconds])','0.0')},
'cards':['Contact records','Term deposit subscriptions','Record conversion rate'],
'charts':[('clusteredBarChart','DimChannel','Channel','Record conversion rate','Conversion by contact channel'),('clusteredColumnChart','FactCampaign','Month','Record conversion rate','Pooled conversion by month-of-year'),('clusteredBarChart','DimPriorOutcome','PriorOutcome','Record conversion rate','Conversion by prior campaign outcome'),('clusteredColumnChart','FactCampaign','ContactBand','Contact records','Record volume by contact frequency band')]},
'06-service-reporting':{'title':'Public Service SLA and Backlog Intelligence','fact':'FactRequests','links':{'DimDate':'Date','DimDepartment':'DepartmentKey','DimReason':'ReasonKey','DimNeighborhood':'NeighborhoodKey'},
'measures':{
'Requests opened in 2025':('COUNTROWS(FactRequests)','#,0'),
'Closed by 2025 year end':('SUM(FactRequests[ClosedByCutoff])','#,0'),
'Backlog at 2025 year end':('[Requests opened in 2025]-[Closed by 2025 year end]','#,0'),
'Closed cases with target':('CALCULATE(COUNTROWS(FactRequests),FactRequests[ClosedByCutoff]=1,FactRequests[HasTarget]=1)','#,0'),
'On-time closure rate (closed with target)':('DIVIDE(SUM(FactRequests[MetTargetByCutoff]),[Closed cases with target])','0.0%'),
'Elapsed median resolution hours':('MEDIAN(FactRequests[ResolutionHours])','0.0'),
'Overdue open at year end':('SUM(FactRequests[OverdueOpenAtCutoff])','#,0'),
'Backlog as of selected date':('VAR Cut=MAX(DimDate[Date])+1 RETURN COUNTROWS(FILTER(CALCULATETABLE(FactRequests,REMOVEFILTERS(DimDate)),FactRequests[OpenedAt]<Cut && (ISBLANK(FactRequests[ClosedAt]) || FactRequests[ClosedAt]>=Cut)))','#,0')},
'cards':['Requests opened in 2025','Backlog at 2025 year end','On-time closure rate (closed with target)'],
'charts':[('lineChart','DimDate','YearMonth','Backlog as of selected date','2025 request cohort backlog'),('clusteredBarChart','DimDepartment','Department','Requests opened in 2025','Opened requests by department'),('clusteredBarChart','DimReason','Reason','Overdue open at year end','Overdue open cases by reason'),('clusteredBarChart','DimNeighborhood','Neighborhood','Elapsed median resolution hours','Median hours by neighborhood')]}}
# High-cardinality SKU visual displays only ranked positive credit/negative exposure.
CONFIG['01-retail-performance']['charts'][2]=('clusteredBarChart','DimProduct','SKU','Top 10 SKU negative value GBP','Top ranked negative-value SKUs (ties included)')
# Explicit FY 2026 measures respect any contradictory selected FY filter.
for name,(expr,fmt) in list(CONFIG['03-financial-benchmarking']['measures'].items()):
    if name.startswith('FY ending 2026 '):
        CONFIG['03-financial-benchmarking']['measures'][name]=(expr.replace('FactFinancials[YearEnd]=2026)','KEEPFILTERS(FactFinancials[YearEnd]=2026))'),fmt)
for project,enh in ADVANCED.items():
    CONFIG[project]['measures'].update(enh['measures'])
def write(path,o):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
def id(s):return hashlib.sha1(s.encode()).hexdigest()[:20]
MT={'text':'type text','date':'type date','datetime':'type datetime','int':'Int64.Type','number':'type number','logical':'type logical'}
DT={'text':'string','date':'dateTime','datetime':'dateTime','int':'int64','number':'double','logical':'boolean'}
def query(table,columns):
    pairs=', '.join('{"'+c+'", '+MT[t]+'}' for c,t in columns.items() if t not in ('date','logical'))
    custom=', '.join('{"'+c+'", each if _ = null then null else '+('Date.From(DateTime.FromText(_, [Format="yyyy-MM-ddTHH:mm:ss", Culture="en-US"]))' if t=='date' else 'Text.Lower(Text.From(_)) = "true"')+', '+MT[t]+'}' for c,t in columns.items() if t in ('date','logical'))
    # CSV date/time is ISO. Convert dates via DateTime.From to tolerate ISO midnight.
    return ['let',f'    Source = Csv.Document(File.Contents(DataRoot & "/" & "{table}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
        '    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),',
        '    Typed = Table.TransformColumnTypes(EmptyAsNull, {'+pairs+'}, "en-US"),',
        '    ISOAndBoolean = Table.TransformColumns(Typed, {'+custom+'})' if custom else '    ISOAndBoolean = Typed','in','    ISOAndBoolean']
def projection(entity,field,kind):
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':entity}},'Property':field}},'queryRef':entity+'.'+field,'nativeQueryRef':field}
def visual(root,page,p,name,x,y,w,h,typ,roles,title):
    key=id(p+page+name+typ+str(x)+str(y))
    o={'$schema':S+'definition/visualContainer/2.5.0/schema.json','name':key,
       'position':{'x':x,'y':y,'width':w,'height':h,'z':1000+int(x+y),'tabOrder':1000+int(x+y)},
       'visual':{'visualType':typ,'query':{'queryState':{role:{'projections':[proj]} for role,proj in roles.items()}},
       'visualContainerObjects':{'title':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'text':{'expr':{'Literal':{'Value':"'"+title.replace("'","''")+"'"}}}}}]}}}
    if 'Category' in roles and 'Y' in roles:
        chronological=roles['Category']['nativeQueryRef'] in ('Year','YearEnd','YearMonth','Month','MonthNo','Hour','ContactBand')
        sort_by_category=typ=='lineChart' or chronological
        sort_role='Category' if sort_by_category else 'Y'
        o['visual']['query']['sortDefinition']={'sort':[{'field':roles[sort_role]['field'],'direction':'Ascending' if sort_by_category else 'Descending'}],'isDefaultSort':False}
    write(root/'definition'/'pages'/page/'visuals'/key/'visual.json',o)
def textbox(root,page,p,name,x,y,w,h,subtitle):
    k=id(p+page+name)
    o={'$schema':S+'definition/visualContainer/2.5.0/schema.json','name':k,
       'position':{'x':x,'y':y,'width':w,'height':h,'z':1000,'tabOrder':0},
       'visual':{'visualType':'textbox','objects':{'general':[{'properties':{'paragraphs':[
         {'textRuns':[{'value':name,'textStyle':{'fontSize':'23pt','fontWeight':'bold','color':'#142C43'}}]},
         {'textRuns':[{'value':subtitle,'textStyle':{'fontSize':'10pt','color':'#536B7D'}}]}]}}]},
        'visualContainerObjects':{'title':[{'properties':{'show':{'expr':{'Literal':{'Value':'false'}}}}}],
         'background':[{'properties':{'show':{'expr':{'Literal':{'Value':'false'}}}}}]}}}
    write(root/'definition'/'pages'/page/'visuals'/k/'visual.json',o)
def build(p,c):
    folder=ROOT/p; schema=json.loads((folder/'schema.json').read_text()); rpt=folder/'report'; fact=c['fact']
    modelname='Enterprise'; model=rpt/(modelname+'.SemanticModel'); report=rpt/(modelname+'.Report')
    (folder/'power-query').mkdir(exist_ok=True); (folder/'dax').mkdir(exist_ok=True)
    tables=[]
    for table,cols in schema.items():
        m=query(table,cols); (folder/'power-query'/f'{table}.m').write_text('\n'.join(m)+'\n')
        table_cols=[]
        for k,t in cols.items():
            col={'name':k,'dataType':DT[t],'sourceColumn':k,'summarizeBy':'none'}
            if t=='date': col['formatString']='yyyy-MM-dd'
            if t=='datetime': col['formatString']='yyyy-MM-dd HH:mm:ss'
            if k.endswith('Key') or k in ('LineID','AwardRowID','CompanyYearID','IntervalID','ContactRecordID','CaseID'): col['isHidden']=True
            if (table=='DimDate' and k=='Month'): col['sortByColumn']='MonthNo'
            if (table=='FactCampaign' and k=='Month'): col['sortByColumn']='MonthNo'
            table_cols.append(col)
        t={'name':table,'columns':table_cols,'partitions':[{'name':table,'mode':'import','source':{'type':'m','expression':m}}]}
        if table=='DimDate':
            t['dataCategory']='Time'
            next(col for col in table_cols if col['name']=='Date')['isKey']=True
        if table==fact:t['measures']=[{'name':k,'expression':v[0],'formatString':v[1]} for k,v in c['measures'].items()]
        tables.append(t)
    relationships=[{'name':id(p+dim),'fromTable':fact,'fromColumn':key,'toTable':dim,'toColumn':key,'fromCardinality':'many','toCardinality':'one','crossFilteringBehavior':'oneDirection','isActive':True} for dim,key in c['links'].items()]
    mdl={'name':'Enterprise','compatibilityLevel':1601,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':tables,'relationships':relationships,
          'expressions':[{'name':'DataRoot','kind':'m','expression':['"C:/PowerBI/CHANGE-ME" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]']}]}}
    write(model/'model.bim',mdl); write(model/'definition.pbism',{'version':'4.0','settings':{}})
    (folder/'dax'/'measures.dax').write_text('// Separate measures. Compare against qa.json after refresh.\n'+'\n'.join(k+' = '+v[0] for k,v in c['measures'].items())+'\n')
    write(rpt/'Enterprise.pbip',{'version':'1.0','artifacts':[{'report':{'path':'Enterprise.Report'}}],'settings':{'enableAutoRecovery':True}})
    write(report/'definition.pbir',{'$schema':S+'definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../Enterprise.SemanticModel'}}})
    write(report/'definition'/'version.json',{'$schema':S+'definition/versionMetadata/1.0.0/schema.json','version':'2.0.0'})
    theme_version={'visual':'1.8.72','report':'2.0.72','page':'1.3.72'}
    themefile='PortfolioTheme.json'
    write(folder/'theme.json',THEME)
    write(report/'StaticResources'/'RegisteredResources'/themefile,THEME)
    write(report/'definition'/'report.json',{'$schema':S+'definition/report/3.0.0/schema.json',
       'themeCollection':{'baseTheme':{'name':'CY24SU08','reportVersionAtImport':theme_version,'type':'SharedResources'},
       'customTheme':{'name':'PortfolioTheme','reportVersionAtImport':theme_version,'type':'RegisteredResources'}},
       'resourcePackages':[{'name':'RegisteredResources','type':'RegisteredResources','items':[{'name':'PortfolioTheme','path':themefile,'type':'CustomTheme'}]}]})
    # These are generated pages only; rebuild deterministically without obsolete visuals.
    shutil.rmtree(report/'definition'/'pages',ignore_errors=True)
    pages=[id(p+'executive'),id(p+'analysis'),id(p+'decision')]
    write(report/'definition'/'pages'/'pages.json',{'$schema':S+'definition/pagesMetadata/1.0.0/schema.json','pageOrder':pages,'activePageName':pages[0]})
    enh=ADVANCED[p]
    for i,pg in enumerate(pages):
        title=[c['title'],'Drivers and exceptions',enh['page']][i]
        write(report/'definition'/'pages'/pg/'page.json',{'$schema':S+'definition/page/2.0.0/schema.json','name':pg,'displayName':title,'displayOption':'FitToPage','height':720,'width':1280})
        textbox(report,pg,p,title,20,10,1240,76,enh['source'])
        if i!=1:
            for j,k in enumerate(c['cards'] if i==0 else enh['cards']):
                visual(report,pg,p,k,20+j*415,95,400,120,'card',{'Values':projection(fact,k,'Measure')},k)
        else:
            for j,(dim,label) in enumerate(enh['slicers']):
                visual(report,pg,p,'Slicer '+label,20+j*630,95,610,115,'slicer',{'Values':projection(dim,label,'Column')},'Filter by '+label)
        charts=c['charts'][i*2:i*2+2] if i<2 else enh['charts']
        for j,(typ,entity,col,measure,title) in enumerate(charts):
            visual(report,pg,p,title,20+630*j,230,610,465,typ,{'Category':projection(entity,col,'Column'),'Y':projection(fact,measure,'Measure')},title)
    print(p, 'native project draft generated',flush=True)
if __name__=='__main__':
    for p,c in CONFIG.items():build(p,c)
