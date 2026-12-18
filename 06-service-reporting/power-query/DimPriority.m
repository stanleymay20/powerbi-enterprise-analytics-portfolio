let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimPriority.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"PriorityKey", Int64.Type}, {"Priority", type text}, {"ResponseSLAHours", type number}, {"ResolutionSLAHours", type number}}, "en-US")
in
    Typed
