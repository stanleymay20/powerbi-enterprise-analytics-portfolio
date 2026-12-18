let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimMachine.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"MachineKey", Int64.Type}, {"Machine", type text}, {"Plant", type text}, {"Line", type text}}, "en-US")
in
    Typed
