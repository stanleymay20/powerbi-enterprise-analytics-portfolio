let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactSubscriptions.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"CustomerMonthKey", Int64.Type}, {"Date", type date}, {"CustomerKey", Int64.Type}, {"PlanKey", Int64.Type}, {"StartingMRR", type number}, {"EndingMRR", type number}, {"NewMRR", type number}, {"ChurnedMRR", type number}, {"ExpansionMRR", type number}, {"ContractionMRR", type number}, {"Churned", Int64.Type}, {"StartingCustomer", Int64.Type}, {"EndingCustomer", Int64.Type}}, "en-US")
in
    Typed
