import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

np.random.seed(42)
random.seed(42)

n = 10000

regions = ['North India', 'South India', 'West India', 'East India', 'International']
region_weights = [0.28, 0.22, 0.25, 0.13, 0.12]

packages = ['Beach Getaway', 'Hill Station', 'Heritage Tour', 'Adventure Trek',
            'Luxury Resort', 'Budget Backpacker', 'Honeymoon Special', 'Family Vacation']
package_weights = [0.18, 0.15, 0.12, 0.10, 0.08, 0.14, 0.10, 0.13]

agents = [f'AGT{str(i).zfill(3)}' for i in range(1, 41)]

base_prices = {
    'Beach Getaway': 18000, 'Hill Station': 12000, 'Heritage Tour': 15000,
    'Adventure Trek': 14000, 'Luxury Resort': 45000, 'Budget Backpacker': 7000,
    'Honeymoon Special': 35000, 'Family Vacation': 22000
}

statuses = ['Confirmed', 'Cancelled', 'Pending']
start_date = datetime(2023, 1, 1)
end_date   = datetime(2024, 12, 31)

def random_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))

booking_dates = [random_date(start_date, end_date) for _ in range(n)]
package_col   = random.choices(packages, weights=package_weights, k=n)
region_col    = random.choices(regions,  weights=region_weights,  k=n)

# Q3 (Jul-Sep) deliberately has lower conversion — drives the 23% drop story
def assign_status(date):
    month = date.month
    if 7 <= month <= 9:
        weights = [0.58, 0.32, 0.10]
    else:
        weights = [0.72, 0.18, 0.10]
    return random.choices(statuses, weights=weights, k=1)[0]

status_col = [assign_status(booking_dates[i]) for i in range(n)]

prices = []
for i in range(n):
    base  = base_prices[package_col[i]]
    noise = np.random.normal(0, base * 0.12)
    price = max(base * 0.7, base + noise)
    if status_col[i] == 'Cancelled':
        price = 0
    prices.append(round(price, 2))

durations = {
    'Beach Getaway': (4,7), 'Hill Station': (3,6), 'Heritage Tour': (5,9),
    'Adventure Trek': (4,8), 'Luxury Resort': (5,10), 'Budget Backpacker': (7,14),
    'Honeymoon Special': (6,10), 'Family Vacation': (5,9)
}

duration_col  = [random.randint(*durations[p]) for p in package_col]
pax_col       = [random.randint(1, 6) for _ in range(n)]
agent_col     = random.choices(agents, k=n)
customer_ids  = [f'CUST{str(random.randint(1000, 9999))}' for _ in range(n)]
booking_ids   = [f'BK{str(i+1).zfill(5)}' for i in range(n)]

df = pd.DataFrame({
    'booking_id':      booking_ids,
    'customer_id':     customer_ids,
    'booking_date':    [d.strftime('%Y-%m-%d') for d in booking_dates],
    'region':          region_col,
    'package_type':    package_col,
    'status':          status_col,
    'amount':          prices,
    'duration_days':   duration_col,
    'num_passengers':  pax_col,
    'agent_id':        agent_col,
    'travel_month':    [d.strftime('%Y-%m') for d in booking_dates],
    'quarter':         ['Q' + str((d.month-1)//3 + 1) + '-' + str(d.year) for d in booking_dates]
})

df.to_csv('../data/travel_bookings.csv', index=False)
print(f"Dataset generated: {len(df)} rows")
print(df['status'].value_counts())
q3_mask = df['booking_date'].str[5:7].isin(['07','08','09'])
print(f"\nQ3 cancellation rate : {df[q3_mask]['status'].eq('Cancelled').mean()*100:.1f}%")
print(f"Non-Q3 cancel rate   : {df[~q3_mask]['status'].eq('Cancelled').mean()*100:.1f}%")
