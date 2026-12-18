let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimStore.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"StoreKey", Int64.Type}, {"Store", type text}, {"Region", type text}, {"Format", type text}}, "en-US")
in
    Typed
