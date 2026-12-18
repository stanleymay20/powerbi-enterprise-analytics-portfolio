let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactFinancials.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"YearEnd", Int64.Type}, {"RevenueUSD", Int64.Type}, {"OperatingIncomeUSD", Int64.Type}, {"NetIncomeUSD", Int64.Type}, {"OperatingCashFlowUSD", Int64.Type}, {"AssetsUSD", Int64.Type}, {"CompanyYearID", Int64.Type}, {"CompanyKey", Int64.Type}}, "en-US"),
    ISOAndBoolean = Table.TransformColumns(Typed, {{"Date", each if _ = null then null else Date.From(DateTime.FromText(_, [Format="yyyy-MM-ddTHH:mm:ss", Culture="en-US"])), type date}})
in
    ISOAndBoolean
