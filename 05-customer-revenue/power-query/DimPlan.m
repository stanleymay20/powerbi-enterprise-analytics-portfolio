let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimPlan.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"PlanKey", Int64.Type}, {"Plan", type text}, {"BaseMRR", type number}}, "en-US")
in
    Typed
