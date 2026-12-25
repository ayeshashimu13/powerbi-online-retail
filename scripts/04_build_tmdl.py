"""Write the whole Power BI semantic model as one TMDL script.

Paste the output (model/model.tmdl) into Power BI online > semantic model >
TMDL view > Apply. It defines tables, Power Query sources, relationships,
hierarchies, sort orders and every DAX measure. Also writes model/measures.md.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PQ = ROOT / "power_query"
OUT = ROOT / "model"
T = "\t"

# column: (name, dataType, extra properties)
TABLES = {
    "DimDate": [
        ("Date", "dateTime", {"formatString": "dd mmm yyyy", "isKey": None}),
        ("Year", "int64", {"formatString": "0"}),
        ("Quarter", "string", {}),
        ("MonthNum", "int64", {"formatString": "0", "isHidden": None}),
        ("Month", "string", {"sortByColumn": "MonthNum"}),
        ("YearMonth", "string", {}),
        ("MonthStart", "dateTime", {"formatString": "mmm yyyy"}),
        ("TradingYear", "string", {}),
        ("TradingMonthNum", "int64", {"formatString": "0", "isHidden": None}),
        ("Weekday", "string", {"sortByColumn": "WeekdayNum"}),
        ("WeekdayNum", "int64", {"formatString": "0", "isHidden": None}),
        ("IsWeekend", "int64", {"formatString": "0"}),
    ],
    "DimProduct": [
        ("ProductKey", "int64", {"formatString": "0", "isHidden": None}),
        ("StockCode", "string", {}),
        ("Description", "string", {}),
        ("Category", "string", {}),
        ("MedianUnitPrice", "double", {"formatString": "£#,0.00"}),
        ("PriceBand", "string", {}),
    ],
    "DimCustomer": [
        ("CustomerKey", "int64", {"formatString": "0", "isHidden": None}),
        ("CustomerID", "string", {}),
        ("HomeCountry", "string", {"dataCategory": "Country"}),
        ("FirstPurchaseDate", "dateTime", {"formatString": "dd mmm yyyy"}),
        ("CohortMonth", "dateTime", {"formatString": "mmm yyyy"}),
        ("LastPurchase", "dateTime", {"formatString": "dd mmm yyyy"}),
        ("Orders", "int64", {"formatString": "#,0"}),
        ("GrossSales", "double", {"formatString": "£#,0"}),
        ("RecencyDays", "int64", {"formatString": "#,0"}),
        ("R", "int64", {"formatString": "0"}),
        ("F", "int64", {"formatString": "0"}),
        ("M", "int64", {"formatString": "0"}),
        ("RFMSegment", "string", {}),
    ],
    "DimCountry": [
        ("CountryKey", "int64", {"formatString": "0", "isHidden": None}),
        ("Country", "string", {"dataCategory": "Country"}),
        ("Region", "string", {}),
    ],
    "WhatIfDiscount": [("DiscountPct", "double", {"formatString": "0%"})],
    "WhatIfRetention": [("RetentionUpliftPct", "double", {"formatString": "0%"})],
    "WhatIfVolumeLift": [("VolumeLiftPerDiscountPoint", "double", {"formatString": "0.00"})],
    "FactSales": [
        ("Invoice", "string", {}),
        ("Date", "dateTime", {"formatString": "dd mmm yyyy", "isHidden": None}),
        ("Hour", "int64", {"formatString": "0"}),
        ("ProductKey", "int64", {"formatString": "0", "isHidden": None}),
        ("CustomerKey", "int64", {"formatString": "0", "isHidden": None}),
        ("CountryKey", "int64", {"formatString": "0", "isHidden": None}),
        ("IsReturn", "int64", {"formatString": "0", "isHidden": None}),
        ("MonthsSinceFirst", "int64", {"formatString": "0"}),
        ("Quantity", "int64", {"formatString": "#,0", "isHidden": None}),
        ("UnitPrice", "double", {"formatString": "£#,0.00", "isHidden": None}),
        ("Revenue", "double", {"formatString": "£#,0.00", "isHidden": None}),
    ],
}

HIERARCHIES = {
    "DimDate": [("Calendar", ["Year", "Quarter", "Month", "Date"])],
    "DimProduct": [("Product", ["Category", "Description"])],
    "DimCountry": [("Geography", ["Region", "Country"])],
}

RELATIONSHIPS = [
    ("Sales_Date", "FactSales.Date", "DimDate.Date"),
    ("Sales_Product", "FactSales.ProductKey", "DimProduct.ProductKey"),
    ("Sales_Customer", "FactSales.CustomerKey", "DimCustomer.CustomerKey"),
    ("Sales_Country", "FactSales.CountryKey", "DimCountry.CountryKey"),
]

GBP, GBP2, PCT, INT = "£#,0", "£#,0.00", "0.0%", "#,0"

def kpi(value_fmt, yoy):
    return ("VAR y = " + yoy + "\n"
            "VAR arrow = IF ( ISBLANK ( y ), \"\", IF ( y >= 0, \"  ▲ \", \"  ▼ \" ) & FORMAT ( ABS ( y ), \"0.0%\" ) & \" YoY\" )\n"
            "RETURN " + value_fmt + " & arrow")

# (folder, name, DAX, format, plain-words meaning)
MEASURES = [
    ("0 KPI cards", "Selected Product", 'SELECTEDVALUE ( DimProduct[Description], "Several products" )', "General", "Card text: the product picked on the drill-through page."),
    ("0 KPI cards", "Product Rank · of all",
     'VAR r = RANKX ( ALL ( DimProduct[Description] ), ROUND ( [Net Sales], 0 ), ROUND ( [Net Sales], 0 ), DESC, DENSE )\nVAR n = CALCULATE ( [Products Sold], ALL ( DimProduct ) )\nRETURN IF ( HASONEVALUE ( DimProduct[Description] ), "No. " & r & " of " & FORMAT ( n, "#,0" ) )',
     "General", "Card text: where the selected product ranks among all products sold."),
    ("0 KPI cards", "Scenario Net Sales (£)", 'FORMAT ( [Scenario Net Sales], "£#,0" )', "General", "Card text: net sales under the chosen discount scenario."),
    ("0 KPI cards", "Discount Impact (£)", 'FORMAT ( [Discount Revenue Impact], "+£#,0;-£#,0;£0" )', "General", "Card text: gain or loss from the discount scenario."),
    ("0 KPI cards", "Retention Upside (£)", 'FORMAT ( [Retention Upside], "+£#,0" )', "General", "Card text: extra sales from the retention scenario."),
    ("0 KPI cards", "New Customers (count)", 'FORMAT ( [New Customers], "#,0" )', "General", "Card text: new customers as an exact number."),
    ("0 KPI cards", "At-Risk Lifetime Sales (£)", 'FORMAT ( [At-Risk Lifetime Sales] / 1000000, "£0.00" ) & "M"', "General", "Card text: at-risk lifetime sales in £ millions."),
    ("0 KPI cards", "Products Sold (count)", 'FORMAT ( [Products Sold], "#,0" )', "General", "Card text: products sold as an exact number."),
    ("0 KPI cards", "Units Sold (count)", 'FORMAT ( [Units Sold], "#,0" )', "General", "Card text: units sold as an exact number."),
    ("0 KPI cards", "Returns Value (£)", 'FORMAT ( [Returns Value], "£#,0" )', "General", "Card text: returns value in pounds."),
    ("0 KPI cards", "Net Sales · YoY", kpi('FORMAT ( [Net Sales] / 1000000, "£0.00" ) & "M"', "[Net Sales YoY %]"), "General",
     "Card text: net sales with the change against last year."),
    ("0 KPI cards", "Orders · YoY", kpi('FORMAT ( [Orders], "#,0" )', "[Orders YoY %]"), "General",
     "Card text: orders with the change against last year."),
    ("0 KPI cards", "Avg Order Value · YoY", kpi('FORMAT ( [Average Order Value], "£#,0.00" )', "[AOV YoY %]"), "General",
     "Card text: average order value with the change against last year."),
    ("0 KPI cards", "Customers · YoY", kpi('FORMAT ( [Active Customers], "#,0" )', "[Active Customers YoY %]"), "General",
     "Card text: buying customers with the change against last year."),
    ("0 KPI cards", "Return Rate · vs PY",
     'VAR py = CALCULATE ( [Return Rate %], SAMEPERIODLASTYEAR ( DimDate[Date] ) )\nRETURN FORMAT ( [Return Rate %], "0.0%" ) & IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( py ), "  (last year " & FORMAT ( py, "0.0%" ) & ")" )',
     "General", "Card text: return rate next to last year's rate."),
    ("1 Sales", "Gross Sales", "CALCULATE ( SUM ( FactSales[Revenue] ), FactSales[IsReturn] = 0 )", GBP,
     "Money from all sales lines, before returns."),
    ("1 Sales", "Returns Value", "- CALCULATE ( SUM ( FactSales[Revenue] ), FactSales[IsReturn] = 1 )", GBP,
     "Money given back for returned items (shown as a positive number)."),
    ("1 Sales", "Net Sales", "[Gross Sales] - [Returns Value]", GBP, "Sales after returns: what the shop keeps."),
    ("1 Sales", "Return Rate %", "DIVIDE ( [Returns Value], [Gross Sales] )", PCT, "Share of sales money that came back as returns."),
    ("1 Sales", "Orders", "CALCULATE ( DISTINCTCOUNT ( FactSales[Invoice] ), FactSales[IsReturn] = 0 )", INT, "Number of sales invoices."),
    ("1 Sales", "Units Sold", "CALCULATE ( SUM ( FactSales[Quantity] ), FactSales[IsReturn] = 0 )", INT, "Number of items sold."),
    ("1 Sales", "Average Order Value", "DIVIDE ( [Gross Sales], [Orders] )", GBP2, "Average money per order."),
    ("1 Sales", "Guest Sales %", "DIVIDE ( CALCULATE ( [Gross Sales], FactSales[CustomerKey] = 0 ), [Gross Sales] )", PCT,
     "Share of sales with no customer ID on the invoice."),

    ("2 Time intelligence", "Net Sales PY", "CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( DimDate[Date] ) )", GBP,
     "Net sales for the same dates one year earlier."),
    ("2 Time intelligence", "Net Sales YoY %", "IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( [Net Sales PY] ), DIVIDE ( [Net Sales] - [Net Sales PY], [Net Sales PY] ) )", PCT,
     "Growth against the same period last year."),
    ("2 Time intelligence", "Orders YoY %",
     "VAR py = CALCULATE ( [Orders], SAMEPERIODLASTYEAR ( DimDate[Date] ) )\nRETURN IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( py ), DIVIDE ( [Orders] - py, py ) )", PCT,
     "Growth in orders against last year."),
    ("2 Time intelligence", "Active Customers YoY %",
     "VAR py = CALCULATE ( [Active Customers], SAMEPERIODLASTYEAR ( DimDate[Date] ) )\nRETURN IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( py ), DIVIDE ( [Active Customers] - py, py ) )", PCT,
     "Growth in buying customers against last year."),
    ("2 Time intelligence", "AOV YoY %",
     "VAR py = CALCULATE ( [Average Order Value], SAMEPERIODLASTYEAR ( DimDate[Date] ) )\nRETURN IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( py ), DIVIDE ( [Average Order Value] - py, py ) )", PCT,
     "Change in average order value against last year."),
    ("2 Time intelligence", "Net Sales Change", "IF ( NOT ISBLANK ( [Net Sales PY] ), [Net Sales] - [Net Sales PY] )", GBP,
     "Net sales this period minus the same period last year (used in the waterfall bridge)."),
    ("2 Time intelligence", "Orders PY", "CALCULATE ( [Orders], SAMEPERIODLASTYEAR ( DimDate[Date] ) )", INT, "Orders for the same dates last year."),
    ("2 Time intelligence", "AOV PY", "CALCULATE ( [Average Order Value], SAMEPERIODLASTYEAR ( DimDate[Date] ) )", GBP2, "Average order value for the same dates last year."),
    ("2 Time intelligence", "Active Customers PY", "CALCULATE ( [Active Customers], SAMEPERIODLASTYEAR ( DimDate[Date] ) )", INT, "Buying customers for the same dates last year."),
    ("2 Time intelligence", "Return Rate PY", "CALCULATE ( [Return Rate %], SAMEPERIODLASTYEAR ( DimDate[Date] ) )", PCT, "Return rate for the same dates last year."),
    ("2 Time intelligence", "Net Sales TYTD", 'TOTALYTD ( [Net Sales], DimDate[Date], "11-30" )', GBP,
     "Running total inside the trading year (December to November)."),
    ("2 Time intelligence", "Net Sales Running Total",
     "CALCULATE ( [Net Sales], FILTER ( ALLSELECTED ( DimDate[Date] ), DimDate[Date] <= MAX ( DimDate[Date] ) ) )", GBP,
     "Running total across all selected dates."),
    ("2 Time intelligence", "Net Sales Rolling 3M",
     "CALCULATE ( [Net Sales], DATESINPERIOD ( DimDate[Date], MAX ( DimDate[Date] ), -3, MONTH ) )", GBP,
     "Net sales of the last three months up to this point."),
    ("2 Time intelligence", "Net Sales MoM %",
     "VAR pm = CALCULATE ( [Net Sales], DATEADD ( DimDate[Date], -1, MONTH ) )\nRETURN DIVIDE ( [Net Sales] - pm, pm )", PCT,
     "Change against the month before."),

    ("3 Products", "% of Net Sales", "DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], ALLSELECTED ( DimProduct ) ) )", PCT,
     "This item's share of all net sales in view."),
    ("3 Products", "Product Rank",
     "IF ( HASONEVALUE ( DimProduct[Description] ), RANKX ( ALLSELECTED ( DimProduct[Description] ), ROUND ( [Net Sales], 0 ), ROUND ( [Net Sales], 0 ), DESC, DENSE ) )", "0",
     "Rank of a product by net sales (1 = best)."),
    ("3 Products", "Products Sold", "CALCULATE ( DISTINCTCOUNT ( FactSales[ProductKey] ), FactSales[IsReturn] = 0 )", INT,
     "How many different products sold."),
    ("3 Products", "Top 20% Products Share %",
     "VAR prods = ADDCOLUMNS ( FILTER ( VALUES ( DimProduct[ProductKey] ), [Net Sales] > 0 ), \"@s\", [Net Sales] )\n"
     "VAR topProds = TOPN ( ROUNDUP ( COUNTROWS ( prods ) * 0.2, 0 ), prods, [@s], DESC )\n"
     "RETURN DIVIDE ( SUMX ( topProds, [@s] ), SUMX ( prods, [@s] ) )", PCT,
     "Share of net sales made by the best-selling 20% of products (Pareto check)."),

    ("4 Customers", "Active Customers",
     "CALCULATE ( DISTINCTCOUNT ( FactSales[CustomerKey] ), FactSales[IsReturn] = 0, FactSales[CustomerKey] <> 0 )", INT,
     "Customers with an ID who bought in the period."),
    ("4 Customers", "Sales per Customer",
     "DIVIDE ( CALCULATE ( [Gross Sales], FactSales[CustomerKey] <> 0 ), [Active Customers] )", GBP,
     "Average gross sales per known customer."),
    ("4 Customers", "New Customers",
     "VAR minD = MIN ( DimDate[Date] )\nVAR maxD = MAX ( DimDate[Date] )\n"
     "RETURN CALCULATE ( COUNTROWS ( DimCustomer ), DimCustomer[FirstPurchaseDate] >= minD, DimCustomer[FirstPurchaseDate] <= maxD )", INT,
     "Customers whose first purchase falls in the period."),
    ("4 Customers", "Returning Customers",
     "VAR minD = MIN ( DimDate[Date] )\nRETURN CALCULATE ( [Active Customers], KEEPFILTERS ( DimCustomer[FirstPurchaseDate] < minD && NOT ISBLANK ( DimCustomer[FirstPurchaseDate] ) ) )", INT,
     "Buying customers who had bought before the period started."),
    ("4 Customers", "Returning Customer Sales",
     "VAR minD = MIN ( DimDate[Date] )\nRETURN CALCULATE ( [Net Sales], KEEPFILTERS ( DimCustomer[FirstPurchaseDate] < minD && NOT ISBLANK ( DimCustomer[FirstPurchaseDate] ) ) )", GBP,
     "Net sales from returning customers."),
    ("4 Customers", "Repeat Purchase Rate %",
     "VAR active = FILTER ( VALUES ( FactSales[CustomerKey] ), FactSales[CustomerKey] <> 0 && CALCULATE ( [Orders] ) >= 1 )\n"
     "RETURN DIVIDE ( COUNTROWS ( FILTER ( active, CALCULATE ( [Orders] ) >= 2 ) ), COUNTROWS ( active ) )", PCT,
     "Share of buying customers who ordered two or more times in the period."),
    ("4 Customers", "Customers in Segment",
     'CALCULATE ( COUNTROWS ( DimCustomer ), KEEPFILTERS ( DimCustomer[CustomerKey] <> 0 ), KEEPFILTERS ( DimCustomer[RFMSegment] <> "Returns only" ) )', INT,
     "Number of known customers (used with the RFM segment)."),
    ("4 Customers", "At-Risk Customers",
     'CALCULATE ( [Customers in Segment], DimCustomer[RFMSegment] = "At Risk (big spenders)" )', INT,
     "Frequent buyers who have not bought for a long time."),
    ("4 Customers", "At-Risk Lifetime Sales",
     'CALCULATE ( [Gross Sales], DimCustomer[RFMSegment] = "At Risk (big spenders)", REMOVEFILTERS ( DimDate ) )', GBP,
     "All-time sales of the at-risk group: what is at stake."),
    ("4 Customers", "Avg Recency Days", "AVERAGE ( DimCustomer[RecencyDays] )", "#,0",
     "Average days since a customer last bought (at 1 Dec 2011)."),

    ("4 Customers", "Lifetime Gross Sales", "CALCULATE ( [Gross Sales], REMOVEFILTERS ( DimDate ) )", GBP,
     "All-time gross sales, ignoring the date filter (used with RFM segments)."),
    ("4 Customers", "Lifetime Sales Share %",
     "DIVIDE ( CALCULATE ( [Lifetime Gross Sales], KEEPFILTERS ( DimCustomer[CustomerKey] <> 0 ) ), CALCULATE ( [Lifetime Gross Sales], REMOVEFILTERS ( DimCustomer ), DimCustomer[CustomerKey] <> 0 ) )", PCT,
     "Share of all known-customer sales that this group made."),
    ("5 Cohorts", "Cohort Size",
     "CALCULATE ( [Active Customers], FactSales[MonthsSinceFirst] = 0, REMOVEFILTERS ( DimDate ) )", INT,
     "Customers who made their first purchase in the cohort month."),
    ("5 Cohorts", "Retained Customers", "CALCULATE ( [Active Customers], REMOVEFILTERS ( DimDate ) )", INT,
     "Cohort customers who bought again N months later."),
    ("5 Cohorts", "Retention %", "DIVIDE ( [Retained Customers], [Cohort Size] )", PCT,
     "Share of a cohort still buying N months after the first purchase."),
    ("5 Cohorts", "Month-3 Retention %",
     "CALCULATE ( [Retention %], FactSales[MonthsSinceFirst] = 3, DimCustomer[CohortMonth] >= DATE ( 2010, 1, 1 ), DimCustomer[CohortMonth] <= DATE ( 2011, 8, 1 ) )", PCT,
     "Share of new customers (Jan 2010 - Aug 2011 cohorts) who bought again in month 3."),

    ("6 What-if", "Discount % Selected", "COALESCE ( MAX ( WhatIfDiscount[DiscountPct] ), 0.1 )", "0%",
     "The discount chosen on the slider (the slider's upper value; 10% if empty)."),
    ("6 What-if", "Volume Lift Selected", "COALESCE ( MAX ( WhatIfVolumeLift[VolumeLiftPerDiscountPoint] ), 1 )", "0.00",
     "Extra % units sold for each 1 point of discount (chosen on the slider)."),
    ("6 What-if", "Scenario Unit Change %", "[Discount % Selected] * [Volume Lift Selected]", PCT,
     "How many more units the scenario assumes."),
    ("6 What-if", "Scenario Net Sales",
     "[Net Sales] * ( 1 - [Discount % Selected] ) * ( 1 + [Scenario Unit Change %] )", GBP,
     "Net sales if prices drop by the discount and volume rises by the lift."),
    ("6 What-if", "Discount Revenue Impact", "[Scenario Net Sales] - [Net Sales]", GBP,
     "Gain or loss in sales money from the discount scenario."),
    ("6 What-if", "Break-even Volume Increase %", "DIVIDE ( 1, 1 - [Discount % Selected] ) - 1", PCT,
     "How much more must be sold just to keep revenue the same."),
    ("6 What-if", "Retention Uplift Selected", "COALESCE ( MAX ( WhatIfRetention[RetentionUpliftPct] ), 0.05 )", "0%",
     "The retention improvement chosen on the slider (default 5%)."),
    ("6 What-if", "Retention Upside", "[Returning Customer Sales] * [Retention Uplift Selected]", GBP,
     "Extra sales if returning-customer sales grew by the chosen %."),
]


def esc(name):
    return f"'{name}'" if any(c in name for c in " %-().") or name[0].isdigit() else name


def column_lines(name, dtype, props):
    out = [f"{T*2}column {esc(name)}", f"{T*3}dataType: {dtype}"]
    for k, v in props.items():
        out.append(f"{T*3}{k}" if v is None else f"{T*3}{k}: {v}")
    if "summarizeBy" not in props:
        out.append(f"{T*3}summarizeBy: none")
    out += [f"{T*3}sourceColumn: {name}", ""]
    return out


def partition_lines(table):
    m = (PQ / f"{table}.m").read_text().rstrip("\n").split("\n")
    out = [f"{T*2}partition {table} = m", f"{T*3}mode: import", f"{T*3}source ="]
    out += [f"{T*5}{line}" for line in m]
    return out + [""]


def measure_lines(folder, name, dax, fmt):
    out = []
    if "\n" in dax:
        out.append(f"{T*2}measure {esc(name)} = ```")
        out += [f"{T*4}{line}" for line in dax.split("\n")]
        out.append(f"{T*4}```")
    else:
        out.append(f"{T*2}measure {esc(name)} = {dax}")
    out += [f"{T*3}formatString: {fmt}", f"{T*3}displayFolder: {folder}", ""]
    return out


def build():
    L = ["createOrReplace", "", f"{T}model Model", f"{T*2}culture: en-US",
         f"{T*2}defaultPowerBIDataSourceVersion: powerBI_V3", f"{T*2}sourceQueryCulture: en-US",
         f"{T*2}dataAccessOptions", f"{T*3}legacyRedirects", f"{T*3}returnErrorValuesAsNull", "",
         f"{T*2}annotation __PBI_TimeIntelligenceEnabled = 0", "",
         f'{T*2}annotation PBI_QueryOrder = {list(TABLES)}'.replace("'", '"'), ""]
    body = []
    for table, cols in TABLES.items():
        body.append(f"{T}table {table}")
        if table == "DimDate":
            body.append(f"{T*2}dataCategory: Time")
        body.append("")
        if table == "FactSales":
            for m in MEASURES:
                body += [ln.replace(T * 2, T * 2, 1) for ln in measure_lines(*m[:4])]
        for c in cols:
            body += column_lines(*c)
        for hname, levels in HIERARCHIES.get(table, []):
            body.append(f"{T*2}hierarchy {hname}")
            body.append("")
            for lv in levels:
                body += [f"{T*3}level {lv}", f"{T*4}column: {lv}", ""]
        body += partition_lines(table)
    for name, frm, to in RELATIONSHIPS:
        body += [f"{T}relationship {name}", f"{T*2}fromColumn: {frm}", f"{T*2}toColumn: {to}", ""]
    # nest everything under the model's indentation level
    L += [(T + ln) if ln else ln for ln in body]
    OUT.mkdir(exist_ok=True)
    (OUT / "model.tmdl").write_text("\n".join(L) + "\n")
    P = ["createOrReplace", "", f"{T}ref table FactSales", ""]
    for m in MEASURES:
        P += measure_lines(*m[:4])
    (OUT / "measures_patch.tmdl").write_text("\n".join(P) + "\n")

    md = ["# DAX measures", "", "All measures live in the FactSales table, grouped in display folders.", ""]
    folder = None
    for f, name, dax, fmt, meaning in MEASURES:
        if f != folder:
            md += [f"## {f[2:]}", ""]
            folder = f
        md += [f"### {name}", "", meaning, "", "```dax", f"{name} =", dax, "```", ""]
    (OUT / "measures.md").write_text("\n".join(md))
    print("measures:", len(MEASURES), "->", OUT / "model.tmdl")


if __name__ == "__main__":
    build()
