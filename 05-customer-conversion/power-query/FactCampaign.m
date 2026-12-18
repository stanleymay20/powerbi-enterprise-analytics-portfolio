let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactCampaign.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"ContactRecordID", Int64.Type}, {"Month", type text}, {"MonthNo", Int64.Type}, {"Weekday", type text}, {"CampaignContacts", Int64.Type}, {"LastCallSeconds", Int64.Type}, {"PreviousContacts", Int64.Type}, {"ContactBand", type text}, {"Outcome", Int64.Type}, {"ChannelKey", Int64.Type}, {"PriorOutcomeKey", Int64.Type}}, "en-US"),
    ISOAndBoolean = Typed
in
    ISOAndBoolean
