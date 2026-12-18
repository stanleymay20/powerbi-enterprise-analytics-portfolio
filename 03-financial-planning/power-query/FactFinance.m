let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactFinance.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"EntryKey", Int64.Type}, {"Date", type date}, {"CostCenterKey", Int64.Type}, {"AccountKey", Int64.Type}, {"ActualEUR", type number}, {"BudgetEUR", type number}}, "en-US")
in
    Typed
