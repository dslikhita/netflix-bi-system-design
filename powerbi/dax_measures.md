# Power BI rebuild guide: correct measures

The original 2023 dashboard summed subscribers across quarters (see [`original_2023`](../original_2023/README.md)). These measures fix that by always taking members **at the latest quarter in the current filter**.

## Setup

1. **Get data → Text/CSV** → `data/clean/netflix_regional_quarterly.csv` (table name: `Netflix`).
2. Sort `Period` by `Quarter_Index` (select `Period` → Column tools → Sort by column → `Quarter_Index`).
3. Format `Revenue_USD` as currency and `Paid_Members` as a whole number.

## Measures

```dax
Latest Quarter Index =
    MAX ( Netflix[Quarter_Index] )

Paid Members =
    -- Point-in-time: members at the latest quarter in the current filter, never a sum over time
    VAR LatestQ = [Latest Quarter Index]
    RETURN
        CALCULATE ( SUM ( Netflix[Paid_Members] ), Netflix[Quarter_Index] = LatestQ )

Revenue (Latest Quarter) =
    VAR LatestQ = [Latest Quarter Index]
    RETURN
        CALCULATE ( SUM ( Netflix[Revenue_USD] ), Netflix[Quarter_Index] = LatestQ )

Revenue (Period Total) =
    -- Revenue is a flow, so adding it across quarters is correct
    SUM ( Netflix[Revenue_USD] )

Revenue per Member =
    DIVIDE ( [Revenue (Latest Quarter)], [Paid Members] )

Paid Members Q1 2018 =
    CALCULATE ( SUM ( Netflix[Paid_Members] ), Netflix[Quarter_Index] = 1 )

Member Growth since Q1 2018 % =
    DIVIDE ( [Paid Members] - [Paid Members Q1 2018], [Paid Members Q1 2018] )

Member Share % =
    DIVIDE ( [Paid Members], CALCULATE ( [Paid Members], ALL ( Netflix[Region] ) ) )
```

## Suggested pages (role-based views)

| Page | For | Visuals |
|---|---|---|
| **Strategic summary** | Executives | KPI cards: Paid Members, Revenue (Latest Quarter), Revenue per Member; bar chart of Member Growth since Q1 2018 % by Region |
| **Regional trends** | Regional managers | Line chart of Paid Members by Period and Region; line chart of Revenue per Member by Period and Region |
| **Operational detail** | Analysts | Table of Region × Period with all measures; slicers for Region and Year |

**Check your numbers:** with no filters, Paid Members should show **192,947,000** (Q2 2020) and Asia-Pacific growth should show **204.2%**.
