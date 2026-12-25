let
    Folder = SharePoint.Contents("https://YOUR-TENANT-my.sharepoint.com/personal/YOUR_ONEDRIVE_USER", [ApiVersion = 15]){[Name = "Documents"]}[Content]{[Name = "PowerBI-OnlineRetail"]}[Content],
    Source = Csv.Document(Folder{[Name = "DimCountry.csv"]}[Content], [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"CountryKey", Int64.Type}, {"Country", type text}, {"Region", type text}}, "en-GB")
in
    Typed
