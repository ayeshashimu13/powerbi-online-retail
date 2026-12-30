let
    Folder = SharePoint.Contents("https://YOUR-TENANT-my.sharepoint.com/personal/YOUR_ONEDRIVE_USER", [ApiVersion = 15]){[Name = "Documents"]}[Content]{[Name = "PowerBI-OnlineRetail"]}[Content],
    Source = Csv.Document(Folder{[Name = "DimCustomer.csv"]}[Content], [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"CustomerKey", Int64.Type}, {"CustomerID", type text}, {"HomeCountry", type text}, {"FirstPurchaseDate", type date}, {"CohortMonth", type date}, {"LastPurchase", type date}, {"Orders", Int64.Type}, {"GrossSales", type number}, {"RecencyDays", Int64.Type}, {"R", Int64.Type}, {"F", Int64.Type}, {"M", Int64.Type}, {"RFMSegment", type text}}, "en-GB")
in
    Typed
