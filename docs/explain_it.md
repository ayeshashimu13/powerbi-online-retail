# Explain it simply: the Online Retail Power BI project

Use this to practise for interviews. Each part goes: **the problem**, then **the solution**, then **how**.
Read a part, close the file, and say it out loud in your own words.

---

## 1. The whole project in 30 seconds

**The problem:** A gift shop has a huge list of every sale, one million lines, but the owner can't see what it means.
It's like a shoebox full of a year of till receipts.

**The solution:** I sorted the receipts into neat piles and built a dashboard with five pages. Each page answers one question.

**How:** a Jupyter notebook cleans the data. Power Query loads it into Power BI. DAX measures do the maths. Each chart title says what the chart shows.

> Say it like this: "I took one million real sales lines from a UK online gift shop and built a five-page Power BI report. It shows that sales only grew because customers spent more per order, that few new customers come back, and what a discount would really cost."

---

## 2. Cleaning the data

**The problem:** The receipts box is messy. Some receipts are photocopies (duplicates), some are for postage or bank fees (not products), some cost £0, and some are refunds.

**The solution:** Throw out the copies and the non-product lines, keep refunds but mark them as returns, and keep only two full years.

**How (the numbers you can quote):** 1,067,371 lines → 985,038 clean rows. I dropped the last 9 days (1 to 9 December 2011). Otherwise December 2011 would look tiny next to a full December 2010, and the year-on-year comparison would be unfair.

> Interview line: "I dropped the partial last month so year-on-year compares like with like."

---

## 3. The star schema (the data model)

**The problem:** If everything sits in one giant table, the same customer name and product name repeat thousands of times. It is slow and easy to get wrong.

**The solution:** One big table of *events* (sales) in the middle, and small *lookup* tables around it. Drawn out, it looks like a star.

**Picture it:** A school register. The middle table says "pupil 12 was in class 3 on Monday". Separate small lists tell you who pupil 12 is and what class 3 is.

| Table | Kid version | What it holds |
|---|---|---|
| FactSales | The diary of every sale | 985,038 rows: when, what, who, how many, how much |
| DimDate | The calendar | Every day, with month, quarter and trading year |
| DimProduct | The catalogue | 4,720 products, category, price band |
| DimCustomer | The address book | 5,824 customers, first purchase, segment |
| DimCountry | The map | 43 countries and their region |

**Relationships:** Each small table links to the big one with a key (like a pupil number). Filters flow from the small tables into the big one: pick "Germany" and the diary shows only German sales.

---

## 4. The measures (DAX), in kid words

A **measure** is a little calculator that re-does its sum every time you click a filter.

| Measure | Kid version |
|---|---|
| Gross Sales | All the money from sales, before refunds |
| Returns Value | Money given back for returns |
| Net Sales | Money kept = sales minus refunds |
| Orders | How many receipts (invoices) |
| Average Order Value | Money per receipt = how full the basket is |
| Net Sales PY | The same number for the same days last year |
| Net Sales YoY % | How much bigger or smaller than last year |
| Rolling 3M | The last three months added together, which smooths out bumps |
| % of Net Sales | This product's slice of the whole pizza |
| Top 20% Products Share % | Line products up from best to worst; how much of the pizza do the top fifth eat? (77.9%) |
| Active Customers | How many different customers bought (guests not counted) |
| Repeat Purchase Rate % | Of those, how many bought twice or more (63.9%) |
| Cohort Size / Retention % | Of the kids who joined the club in March, how many still come in May? |
| RFM segment | Customers sorted by how **R**ecently, how **F**requently and how much **M**oney they spend |
| Scenario Net Sales | "What if prices were 10% lower and we sold more?" |
| Break-even Volume Increase % | How many more you must sell after a price cut just to earn the same |

**Why `CALCULATE` matters:** It's the "change the question" button. `CALCULATE([Net Sales], SAMEPERIODLASTYEAR(DimDate[Date]))` means "same sum, but for last year's dates".

**Why `KEEPFILTERS` matters (a real bug I fixed):** My "customers in segment" measure had its own filter inside. That filter wiped out the chart's segment filter, so every bar showed all 5,824 customers. `KEEPFILTERS` says "add my filter, don't replace yours".

**The rounding bug (good interview story):** The top product showed "No. 2 of 3,789". Adding the same numbers in a different order gave £158,569.31999 one way and £158,569.32 the other. The product looked smaller than itself! Rounding before ranking fixed it.

---

## 5. Page by page

### Page 1: Executive overview
**Question:** Are we growing, and why?
**Answer:** Net sales +1.9% (£9.33M), but orders fell 4.0%. Growth only came from bigger baskets (average order value +6.8%).
**Kid picture:** Fewer shoppers came to the shop, but each one filled a bigger trolley.
**Visuals:** KPI cards with ▲/▼ arrows, a monthly line against last year (big November peak), sales by category, sales by country, and a weekday × hour heatmap (busiest: Wednesday at noon; no Saturday orders).

### Page 2: Products
**Question:** What sells, and what comes back?
**Answer:** The top 20% of products make 77.9% of sales. Toys & Party grew 30% and Jewellery fell 28%. One storage jar caused £77K of returns.
**Visuals:** A matrix you can expand (Category → Product), the top products bar, and return rate by category.
**Drill-through:** Right-click a product → Drill through → Product detail. That opens a page about just that product, like clicking a name in a register to open that pupil's file.

### Page 3: Customers & retention
**Question:** Do customers come back?
**Answer:** Only about 1 in 5 new customers buys again in any later month. Champions (25% of customers) make 69% of sales. 364 "at-risk" big spenders, worth £1.04M lifetime, have gone quiet.
**Cohort heatmap, kid version:** Each row is a "class" of customers who first bought in the same month. Each column is how many months later. The colour shows what share of the class came back. Darker means more came back.

### Page 4: What-if scenarios
**Question:** Would a discount pay off?
**Answer:** Cut prices 10% and you must sell 11.1% more units just to stand still. Growing returning-customer sales by 5% would add £326K.
**Kid picture:** If lemonade drops from £1.00 to 90p, you need to sell about 11 more cups for every 100 just to make the same money.
**Sliders:** Discount, extra units per 1 point of discount, and returning-customer growth. The cards and the line update straight away.

### Page 5: Product detail (drill-through)
One product's story: its rank among all products, sales against last year, units, return rate and where it sells.

---

## 6. Questions you might get

- **"Why a star schema?"** Smaller tables, fewer mistakes, faster DAX, and filters that behave as expected.
- **"How did you check your numbers?"** I recomputed the main measures in pandas, and they matched exactly (orders 19,743 / 18,957, customers 4,239 / 4,293, month-3 retention 21.1%).
- **"Why a trading year Dec–Nov?"** The data starts on 1 December 2009, so December to November gives two complete, comparable years.
- **"What would you do next?"** Add cost data to turn the what-if into profit, build a churn model for the at-risk group, and test a win-back campaign.
- **"You're on a Mac, so how?"** Everything was done in the Power BI web service: Power Query Online, TMDL view for the model as code, the DAX query view for testing, and the web report editor.
- **"Limits?"** No costs (so revenue, not profit); customers before December 2009 look new; categories come from keyword rules.
