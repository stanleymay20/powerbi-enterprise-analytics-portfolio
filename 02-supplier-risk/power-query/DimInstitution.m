let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimInstitution.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"InstitutionKey", Int64.Type}, {"Institution", type text}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
