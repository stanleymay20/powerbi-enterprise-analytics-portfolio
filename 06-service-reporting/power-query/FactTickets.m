let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactTickets.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"TicketKey", Int64.Type}, {"Date", type date}, {"TeamKey", Int64.Type}, {"PriorityKey", Int64.Type}, {"OpenedAt", type datetime}, {"RespondedAt", type datetime}, {"ClosedAt", type datetime}, {"ResponseHours", type number}, {"ResolutionHours", type number}, {"IsResponded", Int64.Type}, {"IsClosed", Int64.Type}, {"ResponseMet", Int64.Type}, {"ResolutionMet", Int64.Type}, {"CSAT", Int64.Type}, {"Reopened", Int64.Type}}, "en-US")
in
    Typed
