let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimChannel.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"ChannelKey", Int64.Type}, {"Channel", type text}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
