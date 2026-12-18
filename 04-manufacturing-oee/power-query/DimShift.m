let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimShift.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"ShiftKey", Int64.Type}, {"Shift", type text}}, "en-US")
in
    Typed
