let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "DimCustomer.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"CustomerKey", Int64.Type}, {"Customer", type text}, {"Segment", type text}, {"AcquisitionChannel", type text}, {"CohortDate", type date}}, "en-US")
in
    Typed
