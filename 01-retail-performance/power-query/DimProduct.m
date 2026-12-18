let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimProduct.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"ProductKey", Int64.Type}, {"SKU", type text}, {"Description", type text}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
