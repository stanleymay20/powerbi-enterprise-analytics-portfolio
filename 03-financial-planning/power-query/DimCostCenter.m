let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimCostCenter.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"CostCenterKey", Int64.Type}, {"CostCenter", type text}, {"BusinessUnit", type text}}, "en-US")
in
    Typed
