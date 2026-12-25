"""Clean UCI Online Retail II and build a star schema for Power BI.

Output: data/model/<Table>.csv, one CSV per table of the star schema.
Also writes data/model/cleaning_log.txt with every row count.

Rules (each one is logged):
1. Combine both sheets (2009-10 and 2010-11) and drop exact duplicate lines.
2. Keep two complete trading years: 1 Dec 2009 to 30 Nov 2011.
   The source stops on 9 Dec 2011, so the last 9 days are dropped to keep YoY fair.
3. Keep real products only: stock codes of 5 digits (+ optional letters).
   Postage, bank charges, manual fixes, samples and vouchers are removed.
4. Keep lines with a price above zero.
5. Sale = normal invoice with quantity > 0. Return = invoice starting with "C" and quantity < 0.
6. Fact grain = one row per invoice x product (repeated lines on one invoice are summed).
7. Lines with no customer ID are kept for revenue, under CustomerKey 0 ("Guest").
"""
from pathlib import Path
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "online_retail_II.xlsx"
OUT = ROOT / "data" / "model"
SNAPSHOT = pd.Timestamp("2011-12-01")  # day after the last kept date, for recency
log_lines = []


def log(msg):
    print(msg)
    log_lines.append(str(msg))


CATEGORY_RULES = [  # first match wins; keyword rules on the product name
    ("Seasonal", r"CHRISTMAS|XMAS|EASTER|ADVENT|HALLOWEEN|SANTA|REINDEER|SNOWFLAKE"),
    ("Jewellery & Accessories", r"NECKLACE|BRACELET|EARRING|\bRING\b|CHARM|DIAMANTE|BEAD|HAIR|PURSE|BROOCH"),
    ("Candles & Lighting", r"CANDLE|LIGHT|LANTERN|INCENSE|LAMP|T-LIGHT"),
    ("Kitchen & Dining", r"MUG|\bCUP|TEA|PLATE|BOWL|CAKE|CUTLERY|\bJAR|BOTTLE|TRAY|COFFEE|DINNER|LUNCH|NAPKIN|BAKING|SPOON|\bTINS?\b|KITCHEN|JUG|RECIPE|CASES|GLASS"),
    ("Bags & Storage", r"\bBAG|BOX|BASKET|STORAGE|DRAWER|\bCASE\b|HAMPER"),
    ("Stationery & Cards", r"\bCARDS?\b|PAPER|WRAP|NOTEBOOK|PENCIL|\bPEN\b|STICKER|ENVELOPE|CALENDAR|TAPE|RIBBON|NOTE"),
    ("Toys & Party", r"\bTOY|GAME|PARTY|DOLLY|DOLL|PUZZLE|BALLOON|\bKIT\b|SPACEBOY|JIGSAW|BIRTHDAY|BUNTING"),
    ("Garden", r"GARDEN|PLANT|WATERING|BIRD|\bPOT\b|FLOWER POT"),
    ("Home Decor", r"SIGN|FRAME|MIRROR|CLOCK|CUSHION|WALL|DOOR|HOOK|DECORATION|GARLAND|HANGING|ORNAMENT|VASE|PHOTO|TILE|\bART\b|HEART"),
]

REGION = {
    "United Kingdom": "United Kingdom",
    "EIRE": "Europe (EU)", "Germany": "Europe (EU)", "France": "Europe (EU)",
    "Netherlands": "Europe (EU)", "Spain": "Europe (EU)", "Belgium": "Europe (EU)",
    "Portugal": "Europe (EU)", "Italy": "Europe (EU)", "Sweden": "Europe (EU)",
    "Denmark": "Europe (EU)", "Finland": "Europe (EU)", "Austria": "Europe (EU)",
    "Poland": "Europe (EU)", "Greece": "Europe (EU)", "Cyprus": "Europe (EU)",
    "Malta": "Europe (EU)", "Lithuania": "Europe (EU)", "Czech Republic": "Europe (EU)",
    "European Community": "Europe (EU)",
    "Switzerland": "Europe (non-EU)", "Norway": "Europe (non-EU)",
    "Channel Islands": "Europe (non-EU)", "Iceland": "Europe (non-EU)",
}


def category(desc: str) -> str:
    d = (desc or "").upper()
    for name, pattern in CATEGORY_RULES:
        if re.search(pattern, d):
            return name
    return "Other"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sheets = pd.read_excel(RAW, sheet_name=None)
    df = pd.concat(sheets.values(), ignore_index=True)
    df.columns = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "CustomerID", "Country"]
    log(f"Raw lines (both sheets): {len(df):,}")

    df = df.drop_duplicates(); log(f"After dropping exact duplicates: {len(df):,}")
    df = df[(df.InvoiceDate >= "2009-12-01") & (df.InvoiceDate < "2011-12-01")]
    log(f"After keeping 1 Dec 2009 - 30 Nov 2011: {len(df):,}")
    df["StockCode"] = df.StockCode.astype(str).str.upper()
    df = df[df.StockCode.str.match(r"^\d{5}[A-Z]*$")]; log(f"After keeping real product codes: {len(df):,}")
    df = df[df.Price > 0]; log(f"After keeping price > 0: {len(df):,}")
    df["Invoice"] = df.Invoice.astype(str)
    is_ret = df.Invoice.str.startswith("C") & (df.Quantity < 0)
    is_sale = ~df.Invoice.str.startswith("C") & (df.Quantity > 0)
    df = df[is_ret | is_sale].copy()
    df["IsReturn"] = df.Invoice.str.startswith("C").astype(int)
    log(f"Sale lines: {(df.IsReturn == 0).sum():,}; return lines: {df.IsReturn.sum():,}")
    df["Revenue"] = df.Quantity * df.Price
    df["CustomerKey"] = df.CustomerID.fillna(0).astype(int)

    # ---- DimProduct
    prod = (df.dropna(subset=["Description"])
              .groupby(["StockCode", "Description"]).size().reset_index(name="n")
              .sort_values("n", ascending=False).drop_duplicates("StockCode"))
    prod["Description"] = prod.Description.str.strip().str.title()
    prod = prod[["StockCode", "Description"]].sort_values("StockCode").reset_index(drop=True)
    prod.insert(0, "ProductKey", range(1, len(prod) + 1))
    prod["Category"] = prod.Description.map(category)
    med_price = df[df.IsReturn == 0].groupby("StockCode").Price.median()
    prod["MedianUnitPrice"] = prod.StockCode.map(med_price).round(2)
    prod["PriceBand"] = pd.cut(prod.MedianUnitPrice, [0, 1, 3, 10, 1e9],
                               labels=["Under £1", "£1-£3", "£3-£10", "Over £10"]).astype(str)
    log(f"Products: {len(prod):,}; by category: {prod.Category.value_counts().to_dict()}")

    # ---- Fact at invoice x product grain
    df["Date"] = df.InvoiceDate.dt.normalize()
    df["Hour"] = df.InvoiceDate.dt.hour
    fact = (df.groupby(["Invoice", "StockCode"], as_index=False)
              .agg(Date=("Date", "first"), Hour=("Hour", "first"), CustomerKey=("CustomerKey", "first"),
                   Country=("Country", "first"), IsReturn=("IsReturn", "first"),
                   Quantity=("Quantity", "sum"), Revenue=("Revenue", "sum")))
    fact = fact[fact.Quantity != 0]
    fact["UnitPrice"] = (fact.Revenue / fact.Quantity).round(4)
    fact["Revenue"] = fact.Revenue.round(2)
    fact = fact.merge(prod[["StockCode", "ProductKey"]], on="StockCode", how="left")

    # ---- DimCountry
    countries = sorted(fact.Country.unique())
    country = pd.DataFrame({"Country": countries})
    country.insert(0, "CountryKey", range(1, len(country) + 1))
    country["Region"] = country.Country.map(REGION).fillna("Rest of World")
    country.loc[country.Country == "Unspecified", "Region"] = "Unknown"
    fact = fact.merge(country[["Country", "CountryKey"]], on="Country", how="left")

    # ---- DimCustomer (first purchase, cohort, RFM at 1 Dec 2011)
    sales = fact[(fact.IsReturn == 0) & (fact.CustomerKey != 0)]
    first = sales.groupby("CustomerKey").Date.min()
    home = fact[fact.CustomerKey != 0].groupby("CustomerKey").Country.agg(lambda s: s.mode().iat[0])
    rfm = sales.groupby("CustomerKey").agg(LastPurchase=("Date", "max"), Orders=("Invoice", "nunique"),
                                            GrossSales=("Revenue", "sum"))
    cust = pd.DataFrame({"CustomerKey": first.index, "FirstPurchaseDate": first.values})
    cust = cust.merge(rfm, on="CustomerKey")
    cust["HomeCountry"] = cust.CustomerKey.map(home)
    cust["CohortMonth"] = cust.FirstPurchaseDate.dt.to_period("M").dt.to_timestamp()
    cust["RecencyDays"] = (SNAPSHOT - cust.LastPurchase).dt.days
    cust["R"] = pd.qcut(cust.RecencyDays.rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    cust["F"] = pd.qcut(cust.Orders.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    cust["M"] = pd.qcut(cust.GrossSales.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

    def segment(r):
        if r.R >= 4 and r.F >= 4: return "Champions"
        if r.R >= 3 and r.F >= 3: return "Loyal"
        if r.R >= 4 and r.F <= 2: return "New / Promising"
        if r.R <= 2 and r.F >= 4: return "At Risk (big spenders)"
        if r.R <= 2 and r.F <= 2: return "Hibernating"
        return "Need Attention"
    cust["RFMSegment"] = cust.apply(segment, axis=1)
    cust["CustomerID"] = cust.CustomerKey.astype(str)
    guest = pd.DataFrame([{"CustomerKey": 0, "CustomerID": "Guest", "HomeCountry": "Unknown",
                           "RFMSegment": "Guest (no ID)"}])
    # customers who only ever returned (no sale in window) still need a row
    only_ret = sorted(set(fact.CustomerKey) - set(cust.CustomerKey) - {0})
    extra = pd.DataFrame({"CustomerKey": only_ret, "CustomerID": [str(k) for k in only_ret],
                          "RFMSegment": "Returns only"})
    extra["HomeCountry"] = extra.CustomerKey.map(home)
    cust = pd.concat([guest, cust, extra], ignore_index=True)
    cust = cust[["CustomerKey", "CustomerID", "HomeCountry", "FirstPurchaseDate", "CohortMonth",
                 "LastPurchase", "Orders", "GrossSales", "RecencyDays", "R", "F", "M", "RFMSegment"]]
    cust["GrossSales"] = cust.GrossSales.round(2)
    log(f"Customers with ID: {len(cust) - 1:,}; segments: {cust.RFMSegment.value_counts().to_dict()}")

    # months since the customer's first purchase (for the cohort matrix); -1 = guest / not applicable
    fm = fact.CustomerKey.map(first)
    months = (fact.Date.dt.year - fm.dt.year) * 12 + (fact.Date.dt.month - fm.dt.month)
    fact["MonthsSinceFirst"] = months.fillna(-1).astype(int)

    # ---- DimDate (trading year runs Dec-Nov, so TY2011 = Dec 2010 - Nov 2011)
    dates = pd.date_range("2009-12-01", "2011-11-30", freq="D")
    dim_date = pd.DataFrame({"Date": dates})
    dim_date["Year"] = dates.year
    dim_date["Quarter"] = "Q" + dates.quarter.astype(str)
    dim_date["MonthNum"] = dates.month
    dim_date["Month"] = dates.strftime("%b")
    dim_date["YearMonth"] = dates.strftime("%Y-%m")
    dim_date["MonthStart"] = dates.to_period("M").to_timestamp()
    dim_date["TradingYear"] = "TY" + (dates.year + (dates.month == 12)).astype(str)
    dim_date["TradingMonthNum"] = ((dates.month % 12) + 1)  # Dec = 1 ... Nov = 12
    dim_date["Weekday"] = dates.strftime("%a")
    dim_date["WeekdayNum"] = dates.day_of_week + 1
    dim_date["IsWeekend"] = (dates.day_of_week >= 5).astype(int)

    # ---- What-if parameter tables (disconnected)
    discount = pd.DataFrame({"DiscountPct": [i / 100 for i in range(0, 31)]})
    uplift = pd.DataFrame({"RetentionUpliftPct": [i / 100 for i in range(0, 21)]})
    elasticity = pd.DataFrame({"VolumeLiftPerDiscountPoint": [round(i * 0.25, 2) for i in range(0, 13)]})

    fact = fact[["Invoice", "Date", "Hour", "ProductKey", "CustomerKey", "CountryKey", "IsReturn",
                 "MonthsSinceFirst", "Quantity", "UnitPrice", "Revenue"]].sort_values(["Date", "Invoice"])
    log(f"FactSales rows (invoice x product): {len(fact):,}")
    log(f"Gross sales £{fact.loc[fact.IsReturn == 0, 'Revenue'].sum():,.2f}; "
        f"returns £{fact.loc[fact.IsReturn == 1, 'Revenue'].sum():,.2f}")

    tables = {"FactSales": fact, "DimDate": dim_date, "DimProduct": prod, "DimCustomer": cust,
              "DimCountry": country, "WhatIfDiscount": discount, "WhatIfRetention": uplift,
              "WhatIfVolumeLift": elasticity}
    for name, t in tables.items():
        t.to_csv(OUT / f"{name}.csv", index=False)
    log("Wrote one CSV per table")
    (OUT / "cleaning_log.txt").write_text("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
