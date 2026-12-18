let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimProduct.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"ProductKey", Int64.Type}, {"Product", type text}, {"Category", type text}, {"UnitCost", type number}}, "en-US")
in
    Typed
