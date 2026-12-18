let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimItem.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"ItemKey", Int64.Type}, {"Item", type text}, {"Category", type text}}, "en-US")
in
    Typed
