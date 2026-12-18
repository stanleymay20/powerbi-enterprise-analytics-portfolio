let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimAccount.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"AccountKey", Int64.Type}, {"Account", type text}, {"Class", type text}}, "en-US")
in
    Typed
