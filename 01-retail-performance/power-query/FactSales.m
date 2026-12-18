let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactSales.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"LineKey", Int64.Type}, {"Date", type date}, {"StoreKey", Int64.Type}, {"ProductKey", Int64.Type}, {"Units", Int64.Type}, {"UnitPrice", type number}, {"DiscountRate", type number}, {"NetSales", type number}, {"COGS", type number}, {"Returned", Int64.Type}}, "en-US")
in
    Typed
