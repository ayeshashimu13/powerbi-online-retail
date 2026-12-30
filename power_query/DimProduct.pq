let
    Folder = SharePoint.Contents("https://YOUR-TENANT-my.sharepoint.com/personal/YOUR_ONEDRIVE_USER", [ApiVersion = 15]){[Name = "Documents"]}[Content]{[Name = "PowerBI-OnlineRetail"]}[Content],
    Source = Csv.Document(Folder{[Name = "DimProduct.csv"]}[Content], [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ProductKey", Int64.Type}, {"StockCode", type text}, {"Description", type text}, {"Category", type text}, {"MedianUnitPrice", type number}, {"PriceBand", type text}}, "en-GB")
in
    Typed
