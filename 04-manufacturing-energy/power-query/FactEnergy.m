let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactEnergy.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"IntervalID", Int64.Type}, {"TimestampStart", type datetime}, {"Hour", Int64.Type}, {"DayType", type text}, {"EnergyKWh", type number}, {"AverageDemandKW", type number}, {"LaggingPFPercent", type number}, {"LoadKey", Int64.Type}}, "en-US"),
    ISOAndBoolean = Table.TransformColumns(Typed, {{"Date", each if _ = null then null else Date.From(DateTime.FromText(_, [Format="yyyy-MM-ddTHH:mm:ss", Culture="en-US"])), type date}})
in
    ISOAndBoolean
