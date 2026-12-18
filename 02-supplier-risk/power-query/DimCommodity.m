let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimCommodity.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"CommodityKey", Int64.Type}, {"Commodity", type text}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
