let
    Folder = SharePoint.Contents("https://YOUR-TENANT-my.sharepoint.com/personal/YOUR_ONEDRIVE_USER", [ApiVersion = 15]){[Name = "Documents"]}[Content]{[Name = "PowerBI-OnlineRetail"]}[Content],
    Source = Csv.Document(Folder{[Name = "DimDate.csv"]}[Content], [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"Date", type date}, {"Year", Int64.Type}, {"Quarter", type text}, {"MonthNum", Int64.Type}, {"Month", type text}, {"YearMonth", type text}, {"MonthStart", type date}, {"TradingYear", type text}, {"TradingMonthNum", Int64.Type}, {"Weekday", type text}, {"WeekdayNum", Int64.Type}, {"IsWeekend", Int64.Type}}, "en-GB")
in
    Typed
