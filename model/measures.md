# DAX measures

All measures live in the FactSales table, grouped in display folders.

## KPI cards

### Selected Product

Card text: the product picked on the drill-through page.

```dax
Selected Product =
SELECTEDVALUE ( DimProduct[Description], "Several products" )
```

### Product Rank · of all

Card text: where the selected product ranks among all products sold.

```dax
Product Rank · of all =
VAR r = RANKX ( ALL ( DimProduct[Description] ), ROUND ( [Net Sales], 0 ), ROUND ( [Net Sales], 0 ), DESC, DENSE )
VAR n = CALCULATE ( [Products Sold], ALL ( DimProduct ) )
RETURN IF ( HASONEVALUE ( DimProduct[Description] ), "No. " & r & " of " & FORMAT ( n, "#,0" ) )
```

### Scenario Net Sales (£)

Card text: net sales under the chosen discount scenario.

```dax
Scenario Net Sales (£) =
FORMAT ( [Scenario Net Sales], "£#,0" )
```

### Discount Impact (£)

Card text: gain or loss from the discount scenario.

```dax
Discount Impact (£) =
FORMAT ( [Discount Revenue Impact], "+£#,0;-£#,0;£0" )
```

### Retention Upside (£)

Card text: extra sales from the retention scenario.

```dax
Retention Upside (£) =
FORMAT ( [Retention Upside], "+£#,0" )
```

### New Customers (count)

Card text: new customers as an exact number.

```dax
New Customers (count) =
FORMAT ( [New Customers], "#,0" )
```

### At-Risk Lifetime Sales (£)

Card text: at-risk lifetime sales in £ millions.

```dax
At-Risk Lifetime Sales (£) =
FORMAT ( [At-Risk Lifetime Sales] / 1000000, "£0.00" ) & "M"
```

### Products Sold (count)

Card text: products sold as an exact number.

```dax
Products Sold (count) =
FORMAT ( [Products Sold], "#,0" )
```

### Units Sold (count)

Card text: units sold as an exact number.

```dax
Units Sold (count) =
FORMAT ( [Units Sold], "#,0" )
```

### Returns Value (£)

Card text: returns value in pounds.

```dax
Returns Value (£) =
FORMAT ( [Returns Value], "£#,0" )
```

### Net Sales · YoY

Card text: net sales with the change against last year.

```dax
Net Sales · YoY =
VAR y = [Net Sales YoY %]
VAR arrow = IF ( ISBLANK ( y ), "", IF ( y >= 0, "  ▲ ", "  ▼ " ) & FORMAT ( ABS ( y ), "0.0%" ) & " YoY" )
RETURN FORMAT ( [Net Sales] / 1000000, "£0.00" ) & "M" & arrow
```

### Orders · YoY

Card text: orders with the change against last year.

```dax
Orders · YoY =
VAR y = [Orders YoY %]
VAR arrow = IF ( ISBLANK ( y ), "", IF ( y >= 0, "  ▲ ", "  ▼ " ) & FORMAT ( ABS ( y ), "0.0%" ) & " YoY" )
RETURN FORMAT ( [Orders], "#,0" ) & arrow
```

### Avg Order Value · YoY

Card text: average order value with the change against last year.

```dax
Avg Order Value · YoY =
VAR y = [AOV YoY %]
VAR arrow = IF ( ISBLANK ( y ), "", IF ( y >= 0, "  ▲ ", "  ▼ " ) & FORMAT ( ABS ( y ), "0.0%" ) & " YoY" )
RETURN FORMAT ( [Average Order Value], "£#,0.00" ) & arrow
```

### Customers · YoY

Card text: buying customers with the change against last year.

```dax
Customers · YoY =
VAR y = [Active Customers YoY %]
VAR arrow = IF ( ISBLANK ( y ), "", IF ( y >= 0, "  ▲ ", "  ▼ " ) & FORMAT ( ABS ( y ), "0.0%" ) & " YoY" )
RETURN FORMAT ( [Active Customers], "#,0" ) & arrow
```

### Return Rate · vs PY

Card text: return rate next to last year's rate.

```dax
Return Rate · vs PY =
VAR py = CALCULATE ( [Return Rate %], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
RETURN FORMAT ( [Return Rate %], "0.0%" ) & IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( py ), "  (last year " & FORMAT ( py, "0.0%" ) & ")" )
```

## Sales

### Gross Sales

Money from all sales lines, before returns.

```dax
Gross Sales =
CALCULATE ( SUM ( FactSales[Revenue] ), FactSales[IsReturn] = 0 )
```

### Returns Value

Money given back for returned items (shown as a positive number).

```dax
Returns Value =
- CALCULATE ( SUM ( FactSales[Revenue] ), FactSales[IsReturn] = 1 )
```

### Net Sales

Sales after returns: what the shop keeps.

```dax
Net Sales =
[Gross Sales] - [Returns Value]
```

### Return Rate %

Share of sales money that came back as returns.

```dax
Return Rate % =
DIVIDE ( [Returns Value], [Gross Sales] )
```

### Orders

Number of sales invoices.

```dax
Orders =
CALCULATE ( DISTINCTCOUNT ( FactSales[Invoice] ), FactSales[IsReturn] = 0 )
```

### Units Sold

Number of items sold.

```dax
Units Sold =
CALCULATE ( SUM ( FactSales[Quantity] ), FactSales[IsReturn] = 0 )
```

### Average Order Value

Average money per order.

```dax
Average Order Value =
DIVIDE ( [Gross Sales], [Orders] )
```

### Guest Sales %

Share of sales with no customer ID on the invoice.

```dax
Guest Sales % =
DIVIDE ( CALCULATE ( [Gross Sales], FactSales[CustomerKey] = 0 ), [Gross Sales] )
```

## Time intelligence

### Net Sales PY

Net sales for the same dates one year earlier.

```dax
Net Sales PY =
CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
```

### Net Sales YoY %

Growth against the same period last year.

```dax
Net Sales YoY % =
IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( [Net Sales PY] ), DIVIDE ( [Net Sales] - [Net Sales PY], [Net Sales PY] ) )
```

### Orders YoY %

Growth in orders against last year.

```dax
Orders YoY % =
VAR py = CALCULATE ( [Orders], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
RETURN IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( py ), DIVIDE ( [Orders] - py, py ) )
```

### Active Customers YoY %

Growth in buying customers against last year.

```dax
Active Customers YoY % =
VAR py = CALCULATE ( [Active Customers], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
RETURN IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( py ), DIVIDE ( [Active Customers] - py, py ) )
```

### AOV YoY %

Change in average order value against last year.

```dax
AOV YoY % =
VAR py = CALCULATE ( [Average Order Value], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
RETURN IF ( HASONEVALUE ( DimDate[TradingYear] ) && NOT ISBLANK ( py ), DIVIDE ( [Average Order Value] - py, py ) )
```

### Net Sales Change

Net sales this period minus the same period last year (used in the waterfall bridge).

```dax
Net Sales Change =
IF ( NOT ISBLANK ( [Net Sales PY] ), [Net Sales] - [Net Sales PY] )
```

### Orders PY

Orders for the same dates last year.

```dax
Orders PY =
CALCULATE ( [Orders], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
```

### AOV PY

Average order value for the same dates last year.

```dax
AOV PY =
CALCULATE ( [Average Order Value], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
```

### Active Customers PY

Buying customers for the same dates last year.

```dax
Active Customers PY =
CALCULATE ( [Active Customers], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
```

### Return Rate PY

Return rate for the same dates last year.

```dax
Return Rate PY =
CALCULATE ( [Return Rate %], SAMEPERIODLASTYEAR ( DimDate[Date] ) )
```

### Net Sales TYTD

Running total inside the trading year (December to November).

```dax
Net Sales TYTD =
TOTALYTD ( [Net Sales], DimDate[Date], "11-30" )
```

### Net Sales Running Total

Running total across all selected dates.

```dax
Net Sales Running Total =
CALCULATE ( [Net Sales], FILTER ( ALLSELECTED ( DimDate[Date] ), DimDate[Date] <= MAX ( DimDate[Date] ) ) )
```

### Net Sales Rolling 3M

Net sales of the last three months up to this point.

```dax
Net Sales Rolling 3M =
CALCULATE ( [Net Sales], DATESINPERIOD ( DimDate[Date], MAX ( DimDate[Date] ), -3, MONTH ) )
```

### Net Sales MoM %

Change against the month before.

```dax
Net Sales MoM % =
VAR pm = CALCULATE ( [Net Sales], DATEADD ( DimDate[Date], -1, MONTH ) )
RETURN DIVIDE ( [Net Sales] - pm, pm )
```

## Products

### % of Net Sales

This item's share of all net sales in view.

```dax
% of Net Sales =
DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], ALLSELECTED ( DimProduct ) ) )
```

### Product Rank

Rank of a product by net sales (1 = best).

```dax
Product Rank =
IF ( HASONEVALUE ( DimProduct[Description] ), RANKX ( ALLSELECTED ( DimProduct[Description] ), ROUND ( [Net Sales], 0 ), ROUND ( [Net Sales], 0 ), DESC, DENSE ) )
```

### Products Sold

How many different products sold.

```dax
Products Sold =
CALCULATE ( DISTINCTCOUNT ( FactSales[ProductKey] ), FactSales[IsReturn] = 0 )
```

### Top 20% Products Share %

Share of net sales made by the best-selling 20% of products (Pareto check).

```dax
Top 20% Products Share % =
VAR prods = ADDCOLUMNS ( FILTER ( VALUES ( DimProduct[ProductKey] ), [Net Sales] > 0 ), "@s", [Net Sales] )
VAR topProds = TOPN ( ROUNDUP ( COUNTROWS ( prods ) * 0.2, 0 ), prods, [@s], DESC )
RETURN DIVIDE ( SUMX ( topProds, [@s] ), SUMX ( prods, [@s] ) )
```

## Customers

### Active Customers

Customers with an ID who bought in the period.

```dax
Active Customers =
CALCULATE ( DISTINCTCOUNT ( FactSales[CustomerKey] ), FactSales[IsReturn] = 0, FactSales[CustomerKey] <> 0 )
```

### Sales per Customer

Average gross sales per known customer.

```dax
Sales per Customer =
DIVIDE ( CALCULATE ( [Gross Sales], FactSales[CustomerKey] <> 0 ), [Active Customers] )
```

### New Customers

Customers whose first purchase falls in the period.

```dax
New Customers =
VAR minD = MIN ( DimDate[Date] )
VAR maxD = MAX ( DimDate[Date] )
RETURN CALCULATE ( COUNTROWS ( DimCustomer ), DimCustomer[FirstPurchaseDate] >= minD, DimCustomer[FirstPurchaseDate] <= maxD )
```

### Returning Customers

Buying customers who had bought before the period started.

```dax
Returning Customers =
VAR minD = MIN ( DimDate[Date] )
RETURN CALCULATE ( [Active Customers], KEEPFILTERS ( DimCustomer[FirstPurchaseDate] < minD && NOT ISBLANK ( DimCustomer[FirstPurchaseDate] ) ) )
```

### Returning Customer Sales

Net sales from returning customers.

```dax
Returning Customer Sales =
VAR minD = MIN ( DimDate[Date] )
RETURN CALCULATE ( [Net Sales], KEEPFILTERS ( DimCustomer[FirstPurchaseDate] < minD && NOT ISBLANK ( DimCustomer[FirstPurchaseDate] ) ) )
```

### Repeat Purchase Rate %

Share of buying customers who ordered two or more times in the period.

```dax
Repeat Purchase Rate % =
VAR active = FILTER ( VALUES ( FactSales[CustomerKey] ), FactSales[CustomerKey] <> 0 && CALCULATE ( [Orders] ) >= 1 )
RETURN DIVIDE ( COUNTROWS ( FILTER ( active, CALCULATE ( [Orders] ) >= 2 ) ), COUNTROWS ( active ) )
```

### Customers in Segment

Number of known customers (used with the RFM segment).

```dax
Customers in Segment =
CALCULATE ( COUNTROWS ( DimCustomer ), KEEPFILTERS ( DimCustomer[CustomerKey] <> 0 ), KEEPFILTERS ( DimCustomer[RFMSegment] <> "Returns only" ) )
```

### At-Risk Customers

Frequent buyers who have not bought for a long time.

```dax
At-Risk Customers =
CALCULATE ( [Customers in Segment], DimCustomer[RFMSegment] = "At Risk (big spenders)" )
```

### At-Risk Lifetime Sales

All-time sales of the at-risk group: what is at stake.

```dax
At-Risk Lifetime Sales =
CALCULATE ( [Gross Sales], DimCustomer[RFMSegment] = "At Risk (big spenders)", REMOVEFILTERS ( DimDate ) )
```

### Avg Recency Days

Average days since a customer last bought (at 1 Dec 2011).

```dax
Avg Recency Days =
AVERAGE ( DimCustomer[RecencyDays] )
```

### Lifetime Gross Sales

All-time gross sales, ignoring the date filter (used with RFM segments).

```dax
Lifetime Gross Sales =
CALCULATE ( [Gross Sales], REMOVEFILTERS ( DimDate ) )
```

### Lifetime Sales Share %

Share of all known-customer sales that this group made.

```dax
Lifetime Sales Share % =
DIVIDE ( CALCULATE ( [Lifetime Gross Sales], KEEPFILTERS ( DimCustomer[CustomerKey] <> 0 ) ), CALCULATE ( [Lifetime Gross Sales], REMOVEFILTERS ( DimCustomer ), DimCustomer[CustomerKey] <> 0 ) )
```

## Cohorts

### Cohort Size

Customers who made their first purchase in the cohort month.

```dax
Cohort Size =
CALCULATE ( [Active Customers], FactSales[MonthsSinceFirst] = 0, REMOVEFILTERS ( DimDate ) )
```

### Retained Customers

Cohort customers who bought again N months later.

```dax
Retained Customers =
CALCULATE ( [Active Customers], REMOVEFILTERS ( DimDate ) )
```

### Retention %

Share of a cohort still buying N months after the first purchase.

```dax
Retention % =
DIVIDE ( [Retained Customers], [Cohort Size] )
```

### Month-3 Retention %

Share of new customers (Jan 2010 - Aug 2011 cohorts) who bought again in month 3.

```dax
Month-3 Retention % =
CALCULATE ( [Retention %], FactSales[MonthsSinceFirst] = 3, DimCustomer[CohortMonth] >= DATE ( 2010, 1, 1 ), DimCustomer[CohortMonth] <= DATE ( 2011, 8, 1 ) )
```

## What-if

### Discount % Selected

The discount chosen on the slider (the slider's upper value; 10% if empty).

```dax
Discount % Selected =
COALESCE ( MAX ( WhatIfDiscount[DiscountPct] ), 0.1 )
```

### Volume Lift Selected

Extra % units sold for each 1 point of discount (chosen on the slider).

```dax
Volume Lift Selected =
COALESCE ( MAX ( WhatIfVolumeLift[VolumeLiftPerDiscountPoint] ), 1 )
```

### Scenario Unit Change %

How many more units the scenario assumes.

```dax
Scenario Unit Change % =
[Discount % Selected] * [Volume Lift Selected]
```

### Scenario Net Sales

Net sales if prices drop by the discount and volume rises by the lift.

```dax
Scenario Net Sales =
[Net Sales] * ( 1 - [Discount % Selected] ) * ( 1 + [Scenario Unit Change %] )
```

### Discount Revenue Impact

Gain or loss in sales money from the discount scenario.

```dax
Discount Revenue Impact =
[Scenario Net Sales] - [Net Sales]
```

### Break-even Volume Increase %

How much more must be sold just to keep revenue the same.

```dax
Break-even Volume Increase % =
DIVIDE ( 1, 1 - [Discount % Selected] ) - 1
```

### Retention Uplift Selected

The retention improvement chosen on the slider (default 5%).

```dax
Retention Uplift Selected =
COALESCE ( MAX ( WhatIfRetention[RetentionUpliftPct] ), 0.05 )
```

### Retention Upside

Extra sales if returning-customer sales grew by the chosen %.

```dax
Retention Upside =
[Returning Customer Sales] * [Retention Uplift Selected]
```
