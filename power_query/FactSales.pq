let
    Folder = SharePoint.Contents("https://YOUR-TENANT-my.sharepoint.com/personal/YOUR_ONEDRIVE_USER", [ApiVersion = 15]){[Name = "Documents"]}[Content]{[Name = "PowerBI-OnlineRetail"]}[Content],
    LoadPart = (n as number) as table =>
        Table.PromoteHeaders(
            Csv.Document(Folder{[Name = "FactSales_part" & Number.ToText(n) & ".csv"]}[Content],
                [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
            [PromoteAllScalars = true]),
    Combined = Table.Combine(List.Transform({1..6}, LoadPart)),
    Typed = Table.TransformColumnTypes(Combined, {{"Invoice", type text}, {"Date", type date}, {"Hour", Int64.Type}, {"ProductKey", Int64.Type}, {"CustomerKey", Int64.Type}, {"CountryKey", Int64.Type}, {"IsReturn", Int64.Type}, {"MonthsSinceFirst", Int64.Type}, {"Quantity", Int64.Type}, {"UnitPrice", type number}, {"Revenue", type number}}, "en-GB")
in
    Typed
