# Key numbers (checked in Power BI DAX query view and in pandas, 25 Dec 2026)

Trading year = December to November. TY2010 = Dec 2009 - Nov 2010; TY2011 = Dec 2010 - Nov 2011.

| Measure | TY2010 | TY2011 | Change |
|---|---|---|---|
| Gross sales | £9,395,855 | £9,632,333 | |
| Returns | £240,525 | £301,810 | |
| Net sales | £9,155,330 | £9,330,523 | +1.9% |
| Orders | 19,743 | 18,957 | -4.0% |
| Average order value | £475.91 | £508.11 | +6.8% |
| Active customers (with ID) | 4,239 | 4,293 | +1.3% |
| Return rate | 2.56% | 3.13% | |
| Guest (no ID) share of sales | 11.3% | 14.6% | |
| Repeat purchase rate (2+ orders in year) | 66.4% | 63.9% | |
| Units sold | 5,626,493 | 5,248,634 | -6.7% |

Other facts:
- Top 20% of products make 77.8% of net sales (both years together).
- UK = 84.5% of TY2011 net sales.
- November alone = 15.3% of TY2011 net sales; September-November = 37.5%.
- Retention of new customers (cohorts Jan 2010 onwards): 21.0% buy again in month 1, 21.1% in month 3, 18.4% in month 12.
- RFM at 1 Dec 2011: 5,824 known customers. Champions: 1,434 customers (24.6%) = 69.4% of known-customer gross sales.
  At Risk (big spenders): 364 customers with £1,036,044 lifetime gross sales.
- Returning customers made 82.3% of known-customer net sales in TY2011 (£6,525,285).

Caveats:
- The data starts on 1 Dec 2009, so customers who bought before then look "new" in Dec 2009.
  The Dec 2009 cohort is left out of the retention KPIs.
- No cost data: the discount what-if works on revenue, not profit.
- Categories come from keyword rules on product names (scripts/02_build_star_schema.py); 901 of 4,720 products fall in "Other".
