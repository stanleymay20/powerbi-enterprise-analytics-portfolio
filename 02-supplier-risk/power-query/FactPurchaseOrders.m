let
    Source = Csv.Document(File.Contents(DataRoot & "/" & "FactPurchaseOrders.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    EmptyAsNull = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(EmptyAsNull, {{"POKey", Int64.Type}, {"Date", type date}, {"SupplierKey", Int64.Type}, {"ItemKey", Int64.Type}, {"DueDate", type date}, {"ReceiptDate", type date}, {"OrderedQty", Int64.Type}, {"ReceivedQty", Int64.Type}, {"UnitPrice", type number}, {"OrderedValue", type number}, {"IsReceived", Int64.Type}, {"OnTimeInFull", Int64.Type}}, "en-US")
in
    Typed
