let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimCompany.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"CompanyKey", Int64.Type}, {"Company", type text}, {"CIK", type text}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
