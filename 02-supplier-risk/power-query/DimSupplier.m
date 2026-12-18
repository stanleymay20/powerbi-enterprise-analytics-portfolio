let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimSupplier.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"SupplierKey", Int64.Type}, {"Supplier", type text}, {"RegistrationCountry", type text}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
