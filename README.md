# Travel Sales Dashboard

An end-to-end travel agency sales analytics project built with Python, SQL, and Excel reporting. The pipeline starts with synthetic booking data, runs a repeatable analysis workflow, and exports a polished weekly sales report with charts, KPI summaries, and business insights.

## Project Snapshot

| Metric | Value |
| --- | ---: |
| Total bookings | 10,000 |
| Confirmed revenue | INR 130.1M |
| Conversion rate | 68.0% |
| Cancellation rate | 21.6% |
| Q3 conversion rate | 57.5% |
| Non-Q3 conversion rate | 71.5% |

## What This Project Shows

- A realistic travel booking dataset with regions, packages, agents, booking dates, and outcomes.
- A pandas-based automation script that calculates KPIs, quarterly trends, regional revenue, package performance, monthly movement, and top agents.
- A formatted Excel report for weekly refreshes: `report/weekly_sales_report.xlsx`.
- SQL schema and analysis queries for anyone who wants to reproduce the same business questions in MySQL or a similar database.
- A complete results gallery saved under `assets/` and embedded below.

## Results Gallery

### KPI Overview

![KPI Overview](assets/01_kpi_overview.png)

### Quarterly Revenue and Conversion

![Quarterly Performance](assets/02_quarterly_performance.png)

### Revenue by Region

![Region Performance](assets/03_region_performance.png)

### Package Performance

![Package Performance](assets/04_package_performance.png)

### Monthly Revenue Trend

![Monthly Trend](assets/05_monthly_trend.png)

### Top Sales Agents

![Top Agents](assets/06_top_agents.png)

### Q3 Conversion Drop Analysis

![Q3 Comparison](assets/07_q3_comparison.png)

## Key Business Insights

- North India is the highest-revenue region in the dataset.
- Luxury Resort is the top-performing package by revenue.
- AGT037 leads the sales team on revenue.
- Q3 is the weakest period, with conversion falling from 71.5% outside Q3 to 57.5% during Jul-Sep.
- The analysis suggests seasonality, cancellation pressure, and package mix have a visible impact on revenue quality.

## Repository Structure

```text
README.md
assets/
	01_kpi_overview.png
	02_quarterly_performance.png
	03_region_performance.png
	04_package_performance.png
	05_monthly_trend.png
	06_top_agents.png
	07_q3_comparison.png
data/
	travel_bookings.csv
python/
	automation.py
	generate_dataset.py
	generate_report_images.py
report/
	weekly_sales_report.xlsx
sql/
	01_schema.sql
	02_analysis_queries.sql
```

## How to Recreate the Project

1. Install Python dependencies.

	 ```bash
	 pip install pandas numpy openpyxl matplotlib
	 ```

2. Generate the dataset.

	 ```bash
	 python python/generate_dataset.py
	 ```

3. Run the main analysis and Excel export.

	 ```bash
	 python python/automation.py
	 ```

4. Regenerate the chart images for the README gallery.

	 ```bash
	 python python/generate_report_images.py
	 ```

## SQL Assets

- `sql/01_schema.sql` defines the `bookings` table.
- `sql/02_analysis_queries.sql` contains the KPI, quarterly, regional, package, monthly, agent, and Q3 deep-dive queries.

## Output Files

- `data/travel_bookings.csv` - generated dataset.
- `report/weekly_sales_report.xlsx` - formatted workbook with analysis sheets.
- `assets/*.png` - polished visuals used in this README.

## Notes

- The dataset is synthetic and seeded for repeatable outputs.
- The report and charts are designed for weekly refreshes or portfolio presentation.