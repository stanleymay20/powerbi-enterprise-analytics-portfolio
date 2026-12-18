let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactAwards.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"WBGFiscalPeriod", type text}, {"SelectionNumber", type text}, {"AwardAmountUSD", type number}, {"AwardRowID", Int64.Type}, {"SupplierKey", Int64.Type}, {"CommodityKey", Int64.Type}, {"InstitutionKey", Int64.Type}}, "en-US"),
    ISOAndBoolean = Table.TransformColumns(Typed, {{"Date", each if _ = null then null else Date.From(DateTime.FromText(_, [Format="yyyy-MM-ddTHH:mm:ss", Culture="en-US"])), type date}})
in
    ISOAndBoolean
