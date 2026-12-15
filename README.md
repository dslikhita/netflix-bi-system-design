# Netflix Business Intelligence System: Regional Growth Analysis and BI Design

**Where should a BI system point Netflix's subscriber growth?**
An analysis of Netflix's quarterly revenue and paid memberships across 4 regions (Q1 2018 to Q2 2020), with a recommendation and a BI system design: workflow, data mapping, requirements and correct Power BI measures.

`SQL` · `Python` · `pandas` · `Power BI` · `DAX` · `Data mapping` · `BI system design`

---

## Business problem

Content costs and competition are rising. Netflix needs to decide **where to invest to keep growing subscribers and revenue, region by region**.

**Stakeholders:** strategic, tactical and operational teams: executives, regional managers and analysts.

**Current process (assumed):** quarterly subscriber and revenue figures for 4 regions are read separately, with no shared dashboard.

## My role

University group assignment (team of 4), Business Intelligence Systems, University of Canberra, 2023. I contributed to the Power BI dashboard and the analysis. For this portfolio I **re-checked the analysis, corrected an aggregation error** in the original dashboard (see [what I fixed](original_2023/README.md)), and rebuilt the KPIs in SQL and Python.

## Data

| | |
|---|---|
| Source | Netflix quarterly revenue and paid memberships by region (public data via Kaggle) |
| Coverage | 4 regions × 10 quarters (Q1 2018 to Q2 2020) = 40 rows |
| Regions | US and Canada · Europe, Middle East and Africa (EMEA) · Latin America · Asia-Pacific |
| Checks | No blanks, all 4 regions in every quarter, no duplicate region-quarters |

## Key findings

All figures come from [`analysis/kpi_queries.sql`](analysis/kpi_queries.sql), run by [`analysis/netflix_analysis.py`](analysis/netflix_analysis.py).

| Region | Paid members Q1 2018 | Paid members Q2 2020 | Growth | Share of members (Q2 2020) | Revenue per member, Q1 2018 → Q2 2020 |
|---|---:|---:|---:|---:|---|
| Asia-Pacific | 7.4M | 22.5M | **+204%** | 12% | $26.93 → $25.30 |
| EMEA | 29.3M | 61.5M | **+110%** | 32% | $30.22 → $30.78 |
| Latin America | 21.3M | 36.1M | +70% | 19% | **$25.41 → $21.77** |
| US and Canada | 60.9M | 72.9M | +20% | 38% | **$32.44 → $38.95** |
| **Global** | **118.9M** | **192.9M** | **+62%** | | |

![Paid-membership growth by region](images/member_growth_by_region.png)

![Paid members by quarter](images/paid_members_by_quarter.png)

![Revenue per member](images/revenue_per_member.png)

## Recommendation

1. **Put growth effort into Asia-Pacific and EMEA.** Asia-Pacific tripled (+204%) but is still only 12% of members; EMEA more than doubled (+110%).
2. **Protect US and Canada revenue.** It grew slowest (+20%) but earns the most per member ($38.95 a quarter), and 47% of revenue.
3. **Focus Latin America on monetisation.** Members grew 70%, but revenue per member fell from $25.41 to $21.77.

**Limitation that matters:** revenue per member is approximate (quarterly revenue divided by quarter-end members), and revenue is in US dollars, so currency movements affect the non-US regions.

## BI system design

The full design is in [`docs/bi_system_design.md`](docs/bi_system_design.md): users and decisions, dashboard layers, buy vs build, planned reports and limitations.

```mermaid
flowchart LR
    A[Quarterly regional data<br/>CSV] --> B[Validate and<br/>standardise]
    B --> C[Data model:<br/>region by quarter]
    C --> D[BI dashboard:<br/>monitor, analyse, manage]
    D --> E[Decisions<br/>and reports]
```

**Data mapping (summary)**

| Source field | Target field | Rule |
|---|---|---|
| Area | Region | Standardise names |
| Years (`"Q1 - 2018"`) | Year, Quarter | Split the text into two fields |
| Revenue | Revenue_USD | Numeric, US dollars |
| Subscribers | Paid_Members | **Point-in-time count: never add across quarters** |
| *(derived)* | Revenue_per_Member | Revenue / Paid_Members |
| *(derived)* | Growth_vs_Q1_2018 | Percentage change in members |

**Implementation requirements**
1. Load each quarter's data with checks: no blanks, all 4 regions present
2. Label assumed or forecast figures separately from reported ones
3. Role-based views: strategic summary, operational detail, regional drill-down
4. Refresh within 5 working days of each quarterly report (target to agree)
5. Build in-house and modular so content and customer data can be added later; expected life 5 to 7 years

**Power BI:** [`powerbi/dax_measures.md`](powerbi/dax_measures.md) has the corrected DAX measures and a page layout for each user group.

## How to run it

```bash
pip install pandas matplotlib
python analysis/netflix_analysis.py
```

This cleans the raw file into `data/clean/`, runs the SQL KPIs in SQLite, prints the results and redraws the charts in `images/`.

## Repository structure

```
├── data/
│   ├── raw/netflix_revenue_subscribers_by_region_raw.csv   # Kaggle export
│   └── clean/netflix_regional_quarterly.csv                # 40 validated rows
├── analysis/
│   ├── netflix_analysis.py                                 # clean, validate, run SQL, draw charts
│   └── kpi_queries.sql                                     # growth, share, revenue per member, checks
├── docs/bi_system_design.md                                # workflow, data mapping, requirements
├── powerbi/dax_measures.md                                 # corrected Power BI measures
├── original_2023/                                          # submitted dashboard and what I fixed
└── images/                                                 # charts in this README
```

---

**Sai Likhita Damarla**: Business Analyst / Data Analyst, Canberra · [LinkedIn](https://www.linkedin.com/in/dslikhita)
