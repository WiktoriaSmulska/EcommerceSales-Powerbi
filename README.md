# E-Commerce Sales & Product Analytics (Power BI)

A two-page Power BI analytics project examining 2024–2025 sales, profitability, customer segments, and product return rates for a mid-sized European electronics store (**EuroTech Store**). The project covers end-to-end data preparation in Power Query (M), Star Schema data modeling, custom DAX measures, and a 16:9 dashboard layout.

---

## Table of Contents

- [Dashboard Preview](#dashboard-preview)
- [Data Cleaning (Power Query)](#data-cleaning-power-query)
- [Data Model (Star Schema)](#data-model-star-schema)
- [DAX Measures](#dax-measures)
- [Key Findings](#key-findings)
- [Project Structure](#project-structure)
- [Opening in Power BI Desktop](#opening-in-power-bi-desktop)

---

## Dashboard Preview

### Page 1 — Executive Sales Overview
Tracks top-line revenue, YoY growth, order volume, average order value (AOV), monthly seasonality (2024 vs. 2025), category contribution, and country/channel split.

![Executive Sales Overview](assets/preview_page1_overview.png)

### Page 2 — Product & Customer Insights
Breaks down gross profit, profit margin, product rankings, customer segment value (Consumer, SMB, Corporate), and subcategory return rates.

![Product & Customer Insights](assets/preview_page2_insights.png)

---

## Data Cleaning (Power Query)

Raw source files in [`data/raw/`](data/raw/) intentionally contain common real-world formatting issues that are cleaned automatically by the Power Query M scripts in [`power_query/`](power_query/):

| Transformation | Applied To | Power Query Function / Step |
|---|---|---|
| Combine yearly extracts | `orders_2024.csv` + `orders_2025.csv` | `Table.Combine` (Append) |
| Fill missing channel headers | `FactSales[SalesChannel]` | `Table.ReplaceValue` + `Table.FillDown` |
| Remove duplicate order lines | `FactSales[OrderLineID]` | `Table.Distinct` |
| Parse mixed date formats | `YYYY-MM-DD` & `DD/MM/YYYY` | `Date.FromText` with culture |
| Normalize currency text | `"EUR 129.99"`, `"129,99 €"` | `Text.Replace` + `Number.FromText` |
| Split combined attributes | `Category \| Subcategory` | `Table.SplitColumn` |
| Standardize city names | `"  warsaw "`, `"KRAKOW"` | `Text.Trim` + `Text.Proper` |
| Enrich facts with lookups | `UnitCost` & `returns.csv` | `Table.NestedJoin` (`JoinKind.LeftOuter`) |

---

## Data Model (Star Schema)

Instead of a single flat table, the semantic model follows a Star Schema with one fact table (`FactSales`, 3,681 rows across 2,396 orders) and three dimension tables (`DimProducts`, `DimCustomers`, and a dedicated `DimDate` calendar table) connected via single-direction `1:*` relationships.

![Star Schema](assets/star_schema.png)

---

## DAX Measures

All business metrics are implemented as explicit DAX measures in [`dax/measures.dax`](dax/measures.dax) and inside `FactSales.tmdl`:

| Measure | DAX Pattern | Purpose |
|---|---|---|
| `Total Revenue` | `SUM(FactSales[NetSales])` | Net sales after discounts |
| `Total Profit` | `SUM(FactSales[Profit])` | Net sales minus product cost |
| `Profit Margin %` | `DIVIDE([Total Profit], [Total Revenue])` | Overall profitability ratio |
| `Total Orders` | `DISTINCTCOUNT(FactSales[OrderID])` | Unique order count across multi-line baskets |
| `Avg Order Value` | `DIVIDE([Total Revenue], [Total Orders])` | Average revenue per order |
| `Gross Revenue (SUMX)` | `SUMX(FactSales, Quantity * UnitPrice)` | Row-by-row revenue before discounts |
| `% of Total Revenue` | `DIVIDE([Total Revenue], CALCULATE(..., ALL(DimProducts)))` | Category/product share independent of product filter |
| `Return Rate %` | `CALCULATE(COUNTROWS(...), IsReturned = TRUE()) / COUNTROWS(...)` | Share of returned order lines |
| `Revenue YTD` | `TOTALYTD([Total Revenue], DimDate[Date])` | Year-to-date cumulative revenue |
| `Revenue PY` | `CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DimDate[Date]))` | Prior-year comparison baseline |
| `Revenue YoY %` | `DIVIDE([Total Revenue] - [Revenue PY], [Revenue PY])` | Year-over-year percentage change |

---

## Key Findings

- **Strong YoY Growth:** Net revenue grew **+26.2% YoY**, increasing from **€569,327** in 2024 to **€718,388** in 2025 (total **€1,287,714** across both years), with **38.5%** overall profit margin (**€495,997** profit).
- **Mobile Adoption:** Sales via the **Mobile App** grew from **32.3%** of revenue in 2024 to **39.5%** in 2025.
- **Volume vs. Margin Trade-off:** *Laptops & Tablets* generate **53.2%** of total revenue (€685K) at a **29.9%** margin, while *Audio* (**54.1%**) and *Peripherals* (**54.0%**) deliver much higher unit margins.
- **Customer Segments:** *Consumer* accounts for the largest revenue share (€505K), while *Corporate* customers have more than 3× higher Average Order Value (**€1,128** vs. **€355**).
- **Return Hotspots:** Overall return rate is **4.65%** (171 of 3,681 lines), concentrated mainly in *4K Monitors* (**6.7%**) and *Mechanical Keyboards* (**6.3%**).

---

## Project Structure

```text
ecommerce-sales-powerbi/
├── assets/
│   ├── bg_page1_overview.png      # Custom 16:9 canvas background (Page 1)
│   ├── bg_page2_insights.png      # Custom 16:9 canvas background (Page 2)
│   ├── preview_page1_overview.png # Dashboard Page 1 preview
│   ├── preview_page2_insights.png # Dashboard Page 2 preview
│   └── star_schema.png            # Star Schema relationship diagram
├── data/
│   ├── raw/                       # Messy source CSVs (2024/2025 orders, products, customers, returns)
│   └── clean/                     # Cleaned Star Schema CSV exports
├── dax/
│   └── measures.dax               # All 12 DAX business measures
├── pbip/
│   ├── EcommerceSales.pbip        # Power BI Project entry file
│   ├── EcommerceSales.Report/     # Report layout & CleanSlate theme
│   └── EcommerceSales.SemanticModel/ # TMDL tables, relationships & M partitions
├── power_query/
│   ├── DimCustomers.pq
│   ├── DimDate.pq
│   ├── DimProducts.pq
│   └── FactSales.pq
├── scripts/
│   ├── generate_data.py           # Reproducible dataset generator
│   └── render_assets.py           # Background, schema & preview renderer
└── README.md
```

---

## Opening in Power BI Desktop

1. Clone the repository and open `pbip/EcommerceSales.pbip` in **Power BI Desktop** (ensure *Power BI Project (.pbip) save option* is enabled in Preview features if using an older build).
2. Go to **Home → Transform data → Edit parameters** and set `DataFolderPath` to your local `data` directory path (for example `C:\Users\<you>\ecommerce-sales-powerbi\data`).
3. Click **Refresh** to run the Power Query transformations against `data/raw/`.
4. Optionally apply `assets/bg_page1_overview.png` and `assets/bg_page2_insights.png` as page canvas backgrounds (`Fit`).
