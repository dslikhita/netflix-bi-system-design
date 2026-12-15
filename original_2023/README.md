# Original 2023 group dashboard, and what I fixed

This folder keeps the dashboard my group submitted for the Business Intelligence Systems unit (University of Canberra, April 2023) as a record.

![Original 2023 dashboard](original_dashboard_2023.jpg)

File: [`Dashboard_netflix_2023.pbix`](Dashboard_netflix_2023.pbix) (open with Power BI Desktop).

## What I found when I re-checked it

| Issue in the original | Why it matters | Fix in this repo |
|---|---|---|
| The **"Sum of Subscriber" gauge shows 2bn** because it adds subscriber counts across every quarter | Subscribers are a point-in-time count. Netflix had about **193 million** paid members in Q2 2020, not 2 billion | Members are always taken at a quarter end and never summed over time (see the [data mapping](../docs/bi_system_design.md#4-data-mapping) and [DAX measures](../powerbi/dax_measures.md)) |
| The yearly chart and "Total Subscriber by Area" donut also sum members across quarters | Regional shares and yearly totals are overstated | Shares use the latest quarter only |
| **Q3 and Q4 2020 were assumed** to complete the year | Assumed figures were mixed with reported ones | Only reported data (Q1 2018 to Q2 2020) is used, as requirement 2 asks |
| Region names were shortened inconsistently ("Unitedstate", "Europe") | Europe actually means Europe, Middle East and Africa | Standardised names in the data mapping |

**Lesson:** check whether a measure is a **flow** (revenue: can be added up over time) or a **stock** (members: a count at a date) before choosing how to aggregate it.
