# BI system design: workflow, data mapping and requirements

> **Practice design** based on the group assignment. Build-in-house, the modular design and the 5 to 7 year life come from the assignment. The 5-working-day refresh target and the module list are proposed values.

## 1. Business context

| | |
|---|---|
| **Organisation** | Netflix: subscription streaming (SVOD) |
| **Business problem** | Content costs and competition (Amazon Prime Video, Disney+, HBO Max, Apple TV+ and others) are rising. Netflix needs to decide where to invest to keep growing subscribers and revenue, region by region. |
| **Strategic objectives** | Stay a leading internet entertainment firm; personalise the experience; grow subscribers; expand global reach |
| **Corporate goals** | Explore revenue streams and manage costs; generate sustainable profits; increase original content |
| **Current process (assumed)** | Quarterly subscriber and revenue figures for 4 regions are read separately, with no shared dashboard |

## 2. Users and decisions

| Level | Users | Decisions the BI system supports |
|---|---|---|
| **Strategic** | Executives | Where to invest in growth and content by region |
| **Tactical** | Regional managers | Pricing and plans per region; regional content recommendations |
| **Operational** | Analysts | Track quarterly KPIs; flag regions that miss targets |

The dashboard is designed in three layers:

- **Monitoring:** headline KPIs (paid members, revenue, revenue per member) for the latest quarter.
- **Analysis:** trends by region and quarter, growth since the baseline.
- **Management:** regional drill-down to decide where to act.

## 3. Workflow

```mermaid
flowchart LR
    A[Quarterly regional data<br/>CSV] --> B[Validate and<br/>standardise]
    B --> C[Data model:<br/>region by quarter]
    C --> D[BI dashboard:<br/>monitor, analyse, manage]
    D --> E[Decisions<br/>and reports]
    B -. fails checks .-> F[Data issue log:<br/>fix at source]
```

## 4. Data mapping

| Source field | Target field | Rule |
|---|---|---|
| `Area` | `Region` | Standardise names: US and Canada, EMEA, Latin America, Asia-Pacific (the source has extra spaces, e.g. `"Europe,  Middle East and Africa"`) |
| `Years` (`"Q1 - 2018"`) | `Year`, `Quarter` | Split the text into two fields; add a `Quarter_Index` for sorting |
| `Revenue` | `Revenue_USD` | Numeric, US dollars, quarterly revenue |
| `Subscribers` | `Paid_Members` | **Point-in-time count: never add across quarters** |
| *(derived)* | `Revenue_per_Member` | `Revenue_USD / Paid_Members` (approximate, quarterly) |
| *(derived)* | `Growth_vs_Q1_2018_Pct` | Percentage change in paid members since the first quarter |

The clean output is [`data/clean/netflix_regional_quarterly.csv`](../data/clean/netflix_regional_quarterly.csv), produced by [`analysis/netflix_analysis.py`](../analysis/netflix_analysis.py).

## 5. Implementation requirements

| # | Requirement | How it is met in this repo |
|---|---|---|
| 1 | Load each quarter's data with checks: **no blanks, all 4 regions present** | Validation in `netflix_analysis.py` and query `data_quality_checks` in `kpi_queries.sql` |
| 2 | **Label assumed or forecast figures** separately from reported ones | Only reported data (Q1 2018 to Q2 2020) is used; the original dashboard's assumed Q3–Q4 2020 values are removed |
| 3 | **Role-based views:** strategic summary, operational detail, regional drill-down | Dashboard layers above; [Power BI rebuild guide](../powerbi/dax_measures.md) |
| 4 | **Refresh within 5 working days** of each quarterly report (target to agree) | Proposed service level |
| 5 | **Build in-house and modular** so content and customer data can be added later; expected life **5 to 7 years** | From the assignment's buy-vs-build and lifetime analysis |

## 6. Buy or build

The assignment recommended **building in-house**: Netflix needs analytics tailored to its own content and customer data, a modular design that can add new modules (content performance, customer retention, marketing), and no dependence on a third-party provider. A packaged tool would be quicker and cheaper to start, but harder to adapt.

## 7. Planned reports

| Report | Purpose |
|---|---|
| Subscriber analytics | Members, growth and share by region |
| Content performance | Which genres and titles drive sign-ups (needs viewing data: future module) |
| Subscriber management | Retention, churn and plan mix (needs customer data: future module) |

## 8. Limitations

- Only 4 regions and 10 quarters of public data; no viewing, churn or plan-level data.
- Revenue per member is approximate: quarterly revenue divided by quarter-end members.
- Revenue is in US dollars, so currency movements affect the non-US regions.
