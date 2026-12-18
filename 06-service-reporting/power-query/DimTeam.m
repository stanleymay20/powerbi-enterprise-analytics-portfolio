let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimTeam.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"TeamKey", Int64.Type}, {"Team", type text}, {"Function", type text}}, "en-US")
in
    Typed
