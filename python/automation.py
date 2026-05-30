"""
Project 1: Travel Agency Sales Dashboard
File: automation.py

What this script does:
  1. Loads travel_bookings.csv
  2. Runs all key analyses with Pandas
  3. Generates a formatted multi-sheet Excel report (weekly refresh ready)
  4. Prints a business summary to console

Run: python automation.py
Output: ../report/weekly_sales_report.xlsx
"""

import pandas as pd
import numpy as np
from openpyxl import load_workbook
from openpyxl.styles import (PatternFill, Font, Alignment, Border, Side,
                              numbers)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.series import SeriesLabel
import os
from datetime import datetime

# ── 1. Load data ──────────────────────────────────────────────────────────────
df = pd.read_csv('../data/travel_bookings.csv', parse_dates=['booking_date'])
print(f"Loaded {len(df)} rows")

# ── 2. Core analysis ──────────────────────────────────────────────────────────

# KPI summary
total       = len(df)
confirmed   = df[df['status'] == 'Confirmed']
cancelled   = df[df['status'] == 'Cancelled']
revenue     = confirmed['amount'].sum()
conversion  = len(confirmed) / total * 100
avg_value   = confirmed['amount'].mean()
cancel_rate = len(cancelled) / total * 100

kpi_df = pd.DataFrame({
    'Metric': ['Total Bookings', 'Confirmed', 'Cancelled', 'Pending',
               'Total Revenue (₹)', 'Avg Booking Value (₹)',
               'Conversion Rate (%)', 'Cancellation Rate (%)'],
    'Value': [
        total,
        len(confirmed),
        len(cancelled),
        df[df['status'] == 'Pending'].shape[0],
        round(revenue, 2),
        round(avg_value, 2),
        round(conversion, 2),
        round(cancel_rate, 2)
    ]
})

# Quarterly analysis
quarterly = df.groupby('quarter').agg(
    Total_Bookings=('booking_id', 'count'),
    Confirmed=('status', lambda x: (x == 'Confirmed').sum()),
    Cancelled=('status', lambda x: (x == 'Cancelled').sum()),
    Revenue=('amount', 'sum'),
).reset_index()
quarterly['Conversion_Pct'] = (quarterly['Confirmed'] / quarterly['Total_Bookings'] * 100).round(2)
quarterly['Cancel_Pct']     = (quarterly['Cancelled'] / quarterly['Total_Bookings'] * 100).round(2)
quarterly['Revenue']        = quarterly['Revenue'].round(2)
quarterly = quarterly.sort_values('quarter')

# Q3 drop analysis
q3_mask   = df['booking_date'].dt.month.isin([7, 8, 9])
q3_conv   = df[q3_mask]['status'].eq('Confirmed').mean() * 100
nonq3_conv = df[~q3_mask]['status'].eq('Confirmed').mean() * 100
drop_pp   = nonq3_conv - q3_conv

# Regional breakdown
regional = df.groupby('region').agg(
    Total_Bookings=('booking_id', 'count'),
    Confirmed=('status', lambda x: (x == 'Confirmed').sum()),
    Revenue=('amount', 'sum'),
).reset_index()
regional['Conversion_Pct'] = (regional['Confirmed'] / regional['Total_Bookings'] * 100).round(2)
regional['Revenue']        = regional['Revenue'].round(2)
regional = regional.sort_values('Revenue', ascending=False)

# Package performance
package = df.groupby('package_type').agg(
    Total_Bookings=('booking_id', 'count'),
    Confirmed=('status', lambda x: (x == 'Confirmed').sum()),
    Cancellations=('status', lambda x: (x == 'Cancelled').sum()),
    Revenue=('amount', 'sum'),
    Avg_Value=('amount', lambda x: x[x > 0].mean()),
).reset_index()
package['Conversion_Pct'] = (package['Confirmed'] / package['Total_Bookings'] * 100).round(2)
package['Revenue']        = package['Revenue'].round(2)
package['Avg_Value']      = package['Avg_Value'].round(2)
package = package.sort_values('Revenue', ascending=False)

# Monthly trend
monthly = df.groupby('travel_month').agg(
    Bookings=('booking_id', 'count'),
    Confirmed=('status', lambda x: (x == 'Confirmed').sum()),
    Revenue=('amount', 'sum'),
).reset_index()
monthly['Conversion_Pct'] = (monthly['Confirmed'] / monthly['Bookings'] * 100).round(2)
monthly['Revenue']        = monthly['Revenue'].round(2)

# Top agents
agents = df.groupby('agent_id').agg(
    Total_Bookings=('booking_id', 'count'),
    Confirmed=('status', lambda x: (x == 'Confirmed').sum()),
    Revenue=('amount', 'sum'),
).reset_index()
agents['Conversion_Pct'] = (agents['Confirmed'] / agents['Total_Bookings'] * 100).round(2)
agents['Revenue']        = agents['Revenue'].round(2)
agents = agents.sort_values('Revenue', ascending=False).head(15)

# ── 3. Console business summary ───────────────────────────────────────────────
print("\n" + "="*55)
print("  WEEKLY SALES REPORT — Travel Agency Dashboard")
print(f"  Generated: {datetime.now().strftime('%d %b %Y %H:%M')}")
print("="*55)
print(f"  Total Revenue      : ₹{revenue:,.0f}")
print(f"  Total Bookings     : {total:,}")
print(f"  Conversion Rate    : {conversion:.1f}%")
print(f"  Cancellation Rate  : {cancel_rate:.1f}%")
print(f"\n  Q3 Conversion Drop : {drop_pp:.1f} percentage points vs rest of year")
print(f"  Q3 Conv Rate       : {q3_conv:.1f}%  |  Non-Q3: {nonq3_conv:.1f}%")
print("\n  Top Region by Revenue:")
print(f"    {regional.iloc[0]['region']} — ₹{regional.iloc[0]['Revenue']:,.0f}")
print("\n  Top Package by Revenue:")
print(f"    {package.iloc[0]['package_type']} — ₹{package.iloc[0]['Revenue']:,.0f}")
print("="*55)

# ── 4. Write Excel report ─────────────────────────────────────────────────────
os.makedirs('../report', exist_ok=True)
output_path = '../report/weekly_sales_report.xlsx'

with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
    kpi_df.to_excel(writer,     sheet_name='KPI Summary',     index=False)
    quarterly.to_excel(writer,  sheet_name='Quarterly',       index=False)
    regional.to_excel(writer,   sheet_name='By Region',       index=False)
    package.to_excel(writer,    sheet_name='By Package',      index=False)
    monthly.to_excel(writer,    sheet_name='Monthly Trend',   index=False)
    agents.to_excel(writer,     sheet_name='Top Agents',      index=False)

# ── 5. Style the Excel workbook ───────────────────────────────────────────────
wb = load_workbook(output_path)

HEADER_FILL   = PatternFill("solid", fgColor="1F3864")
HEADER_FONT   = Font(color="FFFFFF", bold=True, size=11)
ALT_FILL      = PatternFill("solid", fgColor="EEF2FF")
BORDER_SIDE   = Side(style='thin', color='CCCCCC')
CELL_BORDER   = Border(left=BORDER_SIDE, right=BORDER_SIDE,
                       top=BORDER_SIDE,  bottom=BORDER_SIDE)

def style_sheet(ws):
    # Header row
    for cell in ws[1]:
        cell.fill      = HEADER_FILL
        cell.font      = HEADER_FONT
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border    = CELL_BORDER
    ws.row_dimensions[1].height = 20

    # Data rows — alternating fill + border
    for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        fill = ALT_FILL if row_idx % 2 == 0 else None
        for cell in row:
            if fill:
                cell.fill = fill
            cell.border    = CELL_BORDER
            cell.alignment = Alignment(horizontal='center', vertical='center')

    # Auto-fit column widths
    for col in ws.columns:
        max_len = max((len(str(c.value)) if c.value else 0) for c in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 30)

for sheet_name in wb.sheetnames:
    style_sheet(wb[sheet_name])

wb.save(output_path)
print(f"\n  Excel report saved → {output_path}")
print("  Sheets: KPI Summary | Quarterly | By Region | By Package | Monthly Trend | Top Agents")
