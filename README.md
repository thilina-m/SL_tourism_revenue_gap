# Sri Lanka Tourism Revenue Gap & 2027 Scenario Outlook (2015–2026)

An end-to-end data analytics project combining **Python ETL pipelines** and an interactive 3-page **Power BI** dashboard to analyze Sri Lanka’s historical tourist arrivals, foreign exchange earnings, crisis-driven revenue gaps, and a dynamic **2027 What-If scenario forecast**.

---

## Project Overview
- **Objective:** Evaluate Sri Lanka’s tourism recovery against the pre-COVID 2019 benchmark, quantify crisis-period arrival and revenue gaps, and provide an interactive sensitivity model for 2027 outlook planning.
- **Data Sources:**
  - **SLTDA (Sri Lanka Tourism Development Authority):** Monthly tourist arrivals and top 10 source-market arrivals.
  - **CBSL (Central Bank of Sri Lanka):** Monthly tourism earnings (USD Mn).
- **Period Covered:** January 2015 – November 2026 *(2026 reflects 11 months of actuals)*.
- **Tools & Stack:** Python (`pandas`), Power BI Desktop, DAX, Power Query.

---


## Dashboard Preview

### 1. Overview
High-level historical view of tourist arrivals and tourism earnings from 2015 through November 2026, highlighting long-term trends and strong seasonal patterns (Dec–Feb peak, May–Jun off-peak).

![Overview Dashboard](Power%20BI_Analysis/Page_01.png)

### 2. Crises Impact
Visualizes the disruption from major shocks (2020–2023) using stacked bar charts comparing actual arrivals and revenue gaps against the 2019 pre-COVID baseline, including country-level breakdowns across the top source markets.

![Crises Impact Dashboard](Power%20BI_Analysis/Page_02.png)

### 3. Future Prediction (2027 Scenario Outlook)
Dynamic forecasting page powered by a **What-If Numeric Range Parameter (`Growth Scenario %`, -20% to +30%)** showing projected 2027 arrivals, earnings (USD Mn), and monthly revenue gap comparisons against the 2019 baseline.

![Future Prediction Dashboard](Power%20BI_Analysis/Page_03.png)

---

## Key Methodology & Core DAX Measures
- **Crisis-Year Exclusion (2020–2023):** Excluded from the 2027 seasonal baseline so abnormal COVID-19 and economic crisis shocks do not skew projections.
- **Partial 2026 Data Handling (11 Months):** Uses **normal-year monthly averages (2015–2019 & 2024–2026)** so December 2027 remains populated with historical seasonality instead of returning blank.
- **Normalized Spend per Tourist:** 2027 earnings are derived from normal-year spend-per-tourist ratios rather than single-year partial skew.

```DAX
Projected_Arrivals_2027 =
VAR _growth = 'Growth Scenario %'[Growth Scenario % Value]
VAR _avgNormal =
    AVERAGEX (
        FILTER (
            ALL ( 'Date'[Year] ),
            'Date'[Year] IN { 2015, 2016, 2017, 2018, 2019, 2024, 2025, 2026 }
        ),
        [Total_Arrivals]
    )
RETURN
    IF (
        NOT ISBLANK ( _avgNormal ),
        _avgNormal * ( 1 + _growth )
    )
  ```
  ```
  SL_tourism_revenue_gap/
├── Data/                              # Processed datasets & staging CSVs
├── Power BI_Analysis/
│   ├── Page_01.png                    # Overview dashboard screenshot
│   ├── Page_02.png                    # Crises Impact dashboard screenshot
│   ├── Page_03.png                    # Future Prediction dashboard screenshot
│   └── SL_tourism_revenue_gap.pbix    # Power BI Desktop dashboard file
├── cbsl_tourism_earning_pipeline.py   # CBSL earnings ETL & cleaning script
├── sltda_arrivals_pipeline.py         # SLTDA arrivals ETL & cleaning script
├── tourist_arrivals_by_country.py     # Top 10 source markets processing script
├── merge_pipeline.py                  # Dataset merging pipeline
├── venv.gitignore                     # Git ignore rules
└── README.md
```
```
How to Use
Clone or download this repository.

Open Power BI_Analysis/SL_tourism_revenue_gap.pbix in Power BI Desktop.

Use the navigation tabs (Overview, Crises Impact, Future Prediction) to explore each page.

On Future Prediction, adjust the Growth Scenario % slider (-20% to +30%) to simulate conservative, baseline, and optimistic 2027 outcomes.

Author
Thilina Madhuwantha — GitHub

    
