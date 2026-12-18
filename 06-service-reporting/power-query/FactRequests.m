let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactRequests.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"CaseID", type text}, {"OpenedAt", type datetime}, {"ClosedAt", type datetime}, {"TargetAt", type datetime}, {"ClosedByCutoff", Int64.Type}, {"HasTarget", Int64.Type}, {"MetTargetByCutoff", Int64.Type}, {"ResolutionHours", type number}, {"OverdueOpenAtCutoff", Int64.Type}, {"Channel", type text}, {"DepartmentKey", Int64.Type}, {"ReasonKey", Int64.Type}, {"NeighborhoodKey", Int64.Type}}, "en-US"),
    ISOAndBoolean = Table.TransformColumns(Typed, {{"Date", each if _ = null then null else Date.From(DateTime.FromText(_, [Format="yyyy-MM-ddTHH:mm:ss", Culture="en-US"])), type date}})
in
    ISOAndBoolean
