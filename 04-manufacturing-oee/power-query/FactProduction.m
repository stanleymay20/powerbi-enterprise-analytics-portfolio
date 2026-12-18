let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactProduction.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"ShiftLogKey", Int64.Type}, {"Date", type date}, {"MachineKey", Int64.Type}, {"ShiftKey", Int64.Type}, {"PlannedMinutes", Int64.Type}, {"RunMinutes", Int64.Type}, {"TotalUnits", Int64.Type}, {"GoodUnits", Int64.Type}, {"IdealCycleMinutes", type number}, {"IdealTotalMinutes", type number}, {"IdealGoodMinutes", type number}}, "en-US")
in
    Typed
