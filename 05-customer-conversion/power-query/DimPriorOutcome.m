let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimPriorOutcome.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"PriorOutcomeKey", Int64.Type}, {"PriorOutcome", type text}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
