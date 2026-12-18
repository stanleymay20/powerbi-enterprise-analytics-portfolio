let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimDepartment.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"DepartmentKey", Int64.Type}, {"Department", type text}, {"Subject", type text}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
