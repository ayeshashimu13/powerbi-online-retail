# Online Retail Performance: a Power BI report on 1 million real sales lines

A five-page Power BI report for a UK online gift wholesaler. It covers sales, products, customer retention and what-if pricing.
It uses two full trading years of real transactions (UCI Online Retail II, Dec 2009 to Nov 2011).

![Executive overview](screenshots/1_executive_overview.png)

## The problem

The shop sells about £9 million a year to thousands of mostly business customers, but it cannot answer simple questions:

- Is the business growing, and why?
- Which products carry the business, and which ones come back as returns?
- Do new customers come back? Who are the best customers, and who is slipping away?
- Would a discount pay for itself?

## The solution

The project turns the raw invoice file into a clean star schema and builds a Power BI report on top of it.
Each page answers one of the questions above, and each chart title states the finding instead of just naming the metric.

| Page | Question it answers | Headline finding (TY2011) |
|---|---|---|
| Executive overview | Are we growing, and why? | Net sales grew 1.9% to £9.33M, only because the average order value rose 6.8%; the number of orders fell 4.0% |
| Products | What sells and what comes back? | The top 20% of the 3,789 products made 77.9% of net sales; one storage jar caused £77K of returns |
| Customers & retention | Do customers come back? | 64% of buying customers ordered more than once, but only about 21% of new customers buy again in any later month |
| What-if scenarios | Would a discount pay off? | A 10% discount needs 11.1% more units just to break even; 5% growth in returning-customer sales adds £326K |
| Product detail (drill-through) | Tell me about one product | Right-click any product and choose Drill through to see its own trend, rank and markets |

"TY2011" is the trading year from December 2010 to November 2011. Every page has a trading-year slicer.

## Key insights

1. **Growth came from bigger baskets, not more orders.** Orders fell from 19,743 to 18,957 (-4.0%) and units fell 6.7%, but the average order value rose from £475.91 to £508.11 (+6.8%). Net sales still grew 1.9%.
2. **Sales are very seasonal.** November alone is 15.3% of the year's net sales, and September to November is 37.5%.
3. **A short list of products carries the business.** The best-selling 20% of products make 77.9% of net sales. The No. 1 product, the Regency Cakestand 3 Tier, made £158.6K.
4. **Returns are concentrated.** Kitchen & Dining has the highest return rate (5.7%), mostly because of one £77K return of a Medium Ceramic Top Storage Jar. The overall return rate rose from 2.6% to 3.1%.
5. **The UK is 84.5% of sales.** The Netherlands (£272K) and EIRE (£252K) are the largest markets abroad.
6. **Retention is the weak spot.** Of new customers (cohorts from January 2010), 21% buy again in month 1, 21% in month 3 and 18% in month 12.
7. **A few customers matter most.** Champions (high recency and frequency) are 1,434 customers, 25% of the 5,824 known customers, but 69% of known-customer sales. 364 at-risk big spenders, who used to buy often but have gone quiet, hold £1.04M of lifetime sales.
8. **Orders follow office hours.** 78% of orders arrive between 10:00 and 16:00; the busiest hour is Wednesday at noon; there are no Saturday orders.

All numbers come from the DAX measures. The main ones were checked again in pandas ([model/key_findings.md](model/key_findings.md)).

## How it was built

```
UCI zip (1,067,371 lines)
  -> data_prep.ipynb                    download, clean, build the star schema, split for upload
  -> OneDrive folder                    the CSVs Power BI reads
  -> power_query/*.pq                   Power Query (M) loads and types each table
  -> model/*.tmdl + dax/*.dax           tables, relationships and 68 DAX measures as code
  -> Power BI report (5 pages)          built in the Power BI web editor
```

**Built without Power BI Desktop.** Desktop only runs on Windows and I use a Mac, so everything was done in the Power BI service in the browser:
Power Query Online for the data, the web modelling editor's **TMDL view** for the model and measures, the **DAX query view** to test measures, and the web report editor for the pages.
The whole semantic model is kept as code: [model/model.tmdl](model/model.tmdl) (tables, relationships, measures) can be pasted into the TMDL view to rebuild the model, and every measure is also in readable [`dax/`](dax/) files, one per display folder.

### Cleaning rules (logged in data/model/cleaning_log.txt)

| Step | Lines left |
|---|---|
| Raw lines, both sheets | 1,067,371 |
| Drop exact duplicates | 1,033,036 |
| Keep 1 Dec 2009 to 30 Nov 2011 (the file stops on 9 Dec 2011, so the last 9 days are dropped to keep year-on-year fair) | 1,007,789 |
| Keep real products only (drop postage, bank charges, manual fixes, vouchers) | 1,001,903 |
| Keep price above zero | 996,028 |
| Fact table: one row per invoice and product | 985,038 |

Lines with no customer ID (14.6% of TY2011 sales) are kept for revenue under a "Guest" customer, and left out of customer measures.

### Star schema

![Model](screenshots/0_star_schema_model.png)

- **FactSales**: one row per invoice and product: date, hour, quantity, unit price, revenue, a return flag, and months since the customer's first purchase.
- **DimDate**: calendar plus a December-to-November trading year, marked as the date table.
- **DimProduct**: 4,720 products with a keyword-based category and a price band.
- **DimCustomer**: 5,824 customers with first purchase, cohort month and an RFM segment.
- **DimCountry**: 43 countries grouped into regions.
- **WhatIf tables**: disconnected slider tables for discount, volume lift and retention growth.

All relationships are many-to-one, filtering one way from each dimension to the fact table.

## DAX measures

There are 68 measures in display folders: 50 analysis measures, 15 that format numbers as text for the KPI cards and 3 for the metric switch. All of them are in [`dax/`](dax/). Full list with plain-English meanings: [model/measures.md](model/measures.md). Some highlights:

```dax
Net Sales YoY % =
IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( [Net Sales PY] ),
     DIVIDE ( [Net Sales] - [Net Sales PY], [Net Sales PY] ) )

Net Sales Rolling 3M =
CALCULATE ( [Net Sales], DATESINPERIOD ( DimDate[Date], MAX ( DimDate[Date] ), -3, MONTH ) )

Top 20% Products Share % =
VAR prods = ADDCOLUMNS ( FILTER ( VALUES ( DimProduct[ProductKey] ), [Net Sales] > 0 ), "@s", [Net Sales] )
VAR topProds = TOPN ( ROUNDUP ( COUNTROWS ( prods ) * 0.2, 0 ), prods, [@s], DESC )
RETURN DIVIDE ( SUMX ( topProds, [@s] ), SUMX ( prods, [@s] ) )

Retention % =                     -- used in the cohort heatmap
DIVIDE ( [Retained Customers], [Cohort Size] )
Cohort Size =
CALCULATE ( [Active Customers], FactSales[MonthsSinceFirst] = 0, REMOVEFILTERS ( DimDate ) )

Returning Customer Sales =
VAR minD = MIN ( DimDate[Date] )
RETURN CALCULATE ( [Net Sales],
    KEEPFILTERS ( DimCustomer[FirstPurchaseDate] < minD && NOT ISBLANK ( DimCustomer[FirstPurchaseDate] ) ) )

Scenario Net Sales =              -- what-if
[Net Sales] * ( 1 - [Discount % Selected] ) * ( 1 + [Scenario Unit Change %] )
```

### Bugs found by checking the numbers

- **Segment counts ignored the segment.** A filter inside `Customers in Segment` replaced the chart's segment filter, so every bar showed all 5,824 customers. Fixed with `KEEPFILTERS`.
- **Guests counted as returning customers.** A blank first-purchase date is treated as "earlier than any date". Fixed by excluding blanks and the guest key.
- **A product ranked No. 2 behind itself.** The same sales total, added up in two different orders, differed in the last decimal place, so `RANKX` saw the product as smaller than itself. Fixed by rounding before ranking.

## Design and interactivity

- **Custom theme** ([model/theme_retail_teal_coral.json](model/theme_retail_teal_coral.json)): navy, teal and coral palette, rounded cards with soft shadows, light grey-blue canvas.
- **App-style sidebar on every page**: page-navigation buttons, plus synced slicers for trading year, region, category and a **metric picker**.
- **Metric switcher**: the trend chart on page 1 follows the picker (Net Sales, Orders, AOV, Customers, Units). It uses a field-parameter table, a `SWITCH` measure and a **dynamic format string**, so £ and plain numbers format correctly ([model/metric_picker.tmdl](model/metric_picker.tmdl), [model/metric_switch_patch.tmdl](model/metric_switch_patch.tmdl)).
- **Waterfall bridge** of the year-on-year change by category (Kitchen & Dining +£197K, Bags +£168K; Other −£167K, Candles −£135K).
- **Decomposition tree** on the Products page: click + to break net sales down by category, region and product.
- KPI cards with ▲/▼ year-on-year change, Category → Product drill-down matrix, a drill-through page with a back button, cohort and weekday × hour heatmaps, RFM segments, what-if sliders, and insight titles on every chart.

## Files

| Path | What it is |
|---|---|
| `exports/Online_Retail_Performance_Report.pdf` | All five pages as a PDF |
| `screenshots/` | One PNG per page, plus the model diagram |
| `data_prep.ipynb` | Download, cleaning and star-schema build, with the row count after every rule |
| `power_query/` | The Power Query (M) code for each table (`.pq`) |
| `dax/` | All 68 DAX measures plus the metric-picker table, one file per display folder |
| `model/` | `model.tmdl` (tables, relationships, measures), the metric-picker and metric-switch scripts, the theme JSON, `measures.md`, `key_findings.md` |
| `docs/explain_it.md` | Plain-English walk-through of every page and measure |

## Run it yourself

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/jupyter nbconvert --execute --to notebook --inplace data_prep.ipynb
```

Then upload the CSVs (the notebook's last step makes upload-sized parts) to a OneDrive folder called `PowerBI-OnlineRetail`, put your OneDrive address in place of `YOUR-TENANT` / `YOUR_ONEDRIVE_USER` in `power_query/*.pq`, and paste `model/model.tmdl` into a semantic model's TMDL view in Power BI. The .pbix file is available on request.

## Limits

- The data starts on 1 Dec 2009, so customers who bought before then look "new" in December 2009. That cohort is left out of the retention numbers.
- There is no cost data, so the discount what-if shows revenue, not profit.
- Product categories come from keyword rules on product names; 901 of 4,720 products are "Other".
- A public "Publish to web" link was not possible: the option is switched off on my university Power BI account.

## Data source

Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/502/online+retail+ii (CC BY 4.0).
