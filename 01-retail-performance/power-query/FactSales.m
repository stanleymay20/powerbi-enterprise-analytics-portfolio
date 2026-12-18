let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactSales.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"InvoiceID", type text}, {"Quantity", Int64.Type}, {"Timestamp", type datetime}, {"UnitPriceGBP", type number}, {"LineValueGBP", type number}, {"LineID", Int64.Type}, {"ProductKey", Int64.Type}, {"CountryKey", Int64.Type}}, "en-US"),
    ISOAndBoolean = Table.TransformColumns(Typed, {{"Date", each if _ = null then null else Date.From(DateTime.FromText(_, [Format="yyyy-MM-ddTHH:mm:ss", Culture="en-US"])), type date}, {"IsCreditOrNegative", each if _ = null then null else Text.Lower(Text.From(_)) = "true", type logical}})
in
    ISOAndBoolean
