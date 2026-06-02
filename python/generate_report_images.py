from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "travel_bookings.csv"
ASSETS_DIR = ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

plt.style.use("seaborn-v0_8-whitegrid")
plt.rcParams.update({
    "figure.dpi": 160,
    "savefig.dpi": 160,
    "font.size": 11,
    "axes.titlesize": 18,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

PALETTE = {
    "navy": "#1F3C88",
    "blue": "#2F6FED",
    "teal": "#16A085",
    "gold": "#D99000",
    "rose": "#C0392B",
    "slate": "#5B6B7A",
    "light": "#EEF3FB",
}


def save_figure(fig, filename):
    output_path = ASSETS_DIR / filename
    fig.tight_layout()
    fig.savefig(output_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return output_path


def add_value_labels(ax, fmt="{:,}"):
    for container in ax.containers:
        labels = []
        for bar in container:
            height = bar.get_height()
            labels.append(fmt.format(int(round(height))))
        ax.bar_label(container, labels=labels, padding=3, fontsize=9)


def make_kpi_overview(df):
    total = len(df)
    confirmed = df[df["status"] == "Confirmed"]
    cancelled = df[df["status"] == "Cancelled"]
    pending = df[df["status"] == "Pending"]
    revenue = confirmed["amount"].sum()
    conversion = len(confirmed) / total * 100
    cancel_rate = len(cancelled) / total * 100
    avg_value = confirmed["amount"].mean()

    metrics = [
        ("Total Bookings", f"{total:,}", PALETTE["navy"]),
        ("Confirmed Revenue", f"₹{revenue:,.0f}", PALETTE["blue"]),
        ("Conversion Rate", f"{conversion:.1f}%", PALETTE["teal"]),
        ("Cancellation Rate", f"{cancel_rate:.1f}%", PALETTE["rose"]),
        ("Average Booking Value", f"₹{avg_value:,.0f}", PALETTE["gold"]),
        ("Pending Bookings", f"{len(pending):,}", PALETTE["slate"]),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(16, 8))
    axes = axes.flatten()
    for ax, (label, value, color) in zip(axes, metrics):
        ax.set_facecolor(PALETTE["light"])
        ax.text(0.5, 0.62, value, ha="center", va="center", fontsize=26, fontweight="bold", color=color, transform=ax.transAxes)
        ax.text(0.5, 0.28, label, ha="center", va="center", fontsize=12, color="#334155", transform=ax.transAxes)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.suptitle("Travel Sales Dashboard - KPI Overview", y=1.02)
    save_figure(fig, "01_kpi_overview.png")


def make_quarterly_chart(df):
    q = df.groupby("quarter").agg(
        Total_Bookings=("booking_id", "count"),
        Confirmed=("status", lambda s: (s == "Confirmed").sum()),
        Revenue=("amount", "sum"),
    ).reset_index()
    q["Conversion_Pct"] = q["Confirmed"] / q["Total_Bookings"] * 100
    q = q.sort_values("quarter")

    fig, ax1 = plt.subplots(figsize=(14, 7))
    colors = [PALETTE["navy"], PALETTE["blue"], PALETTE["rose"], PALETTE["teal"]]
    bars = ax1.bar(q["quarter"], q["Revenue"] / 1_000_000, color=colors, width=0.62)
    ax1.set_ylabel("Revenue (₹M)")
    ax1.set_xlabel("Quarter")
    ax1.set_title("Quarterly Revenue and Conversion Performance")

    for idx, bar in enumerate(bars):
        if q.iloc[idx]["quarter"].startswith("Q3"):
            bar.set_color(PALETTE["gold"])

    ax2 = ax1.twinx()
    ax2.plot(q["quarter"], q["Conversion_Pct"], color=PALETTE["rose"], marker="o", linewidth=2.5, label="Conversion %")
    ax2.set_ylabel("Conversion Rate (%)")
    ax2.set_ylim(0, max(q["Conversion_Pct"]) * 1.2)

    for x, y in zip(q["quarter"], q["Conversion_Pct"]):
        ax2.annotate(f"{y:.1f}%", (x, y), textcoords="offset points", xytext=(0, 8), ha="center", color=PALETTE["rose"], fontsize=10, fontweight="bold")

    fig.legend(loc="upper left", bbox_to_anchor=(0.1, 0.94), frameon=False)
    save_figure(fig, "02_quarterly_performance.png")


def make_region_chart(df):
    region = df.groupby("region").agg(
        Total_Bookings=("booking_id", "count"),
        Confirmed=("status", lambda s: (s == "Confirmed").sum()),
        Revenue=("amount", "sum"),
    ).reset_index().sort_values("Revenue", ascending=True)

    fig, ax = plt.subplots(figsize=(14, 7))
    bars = ax.barh(region["region"], region["Revenue"] / 1_000_000, color=[PALETTE["slate"], PALETTE["teal"], PALETTE["blue"], PALETTE["gold"], PALETTE["navy"]])
    ax.set_title("Revenue by Region")
    ax.set_xlabel("Revenue (₹M)")
    ax.set_ylabel("")
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.08, bar.get_y() + bar.get_height() / 2, f"₹{width:.1f}M", va="center", fontsize=10)
    save_figure(fig, "03_region_performance.png")


def make_package_chart(df):
    package = df.groupby("package_type").agg(
        Total_Bookings=("booking_id", "count"),
        Revenue=("amount", "sum"),
    ).reset_index().sort_values("Revenue", ascending=False)

    fig, ax = plt.subplots(figsize=(15, 7))
    bars = ax.bar(package["package_type"], package["Revenue"] / 1_000_000, color=PALETTE["blue"])
    ax.set_title("Top Package Types by Revenue")
    ax.set_xlabel("Package Type")
    ax.set_ylabel("Revenue (₹M)")
    ax.tick_params(axis="x", rotation=25)
    add_value_labels(ax, fmt="₹{:,}")
    save_figure(fig, "04_package_performance.png")


def make_monthly_chart(df):
    monthly = df.groupby("travel_month").agg(
        Bookings=("booking_id", "count"),
        Confirmed=("status", lambda s: (s == "Confirmed").sum()),
        Revenue=("amount", "sum"),
    ).reset_index().sort_values("travel_month")
    monthly["Conversion_Pct"] = monthly["Confirmed"] / monthly["Bookings"] * 100
    monthly["Month"] = pd.to_datetime(monthly["travel_month"] + "-01")

    fig, ax1 = plt.subplots(figsize=(15, 7))
    ax1.plot(monthly["Month"], monthly["Revenue"] / 1_000_000, color=PALETTE["navy"], marker="o", linewidth=2.6, label="Revenue")
    ax1.set_title("Monthly Revenue Trend")
    ax1.set_ylabel("Revenue (₹M)")
    ax1.set_xlabel("Month")

    ax2 = ax1.twinx()
    ax2.plot(monthly["Month"], monthly["Conversion_Pct"], color=PALETTE["rose"], marker="s", linewidth=2.2, label="Conversion %")
    ax2.set_ylabel("Conversion Rate (%)")
    ax2.set_ylim(0, 100)

    ax1.axvspan(pd.Timestamp("2023-07-01"), pd.Timestamp("2023-09-30"), color=PALETTE["gold"], alpha=0.12, label="Q3 slowdown")
    ax1.grid(True, axis="y", alpha=0.25)
    fig.autofmt_xdate()
    fig.legend(loc="upper left", bbox_to_anchor=(0.1, 0.94), frameon=False)
    save_figure(fig, "05_monthly_trend.png")


def make_agents_chart(df):
    agents = df.groupby("agent_id").agg(
        Total_Bookings=("booking_id", "count"),
        Revenue=("amount", "sum"),
    ).reset_index().sort_values("Revenue", ascending=False).head(10)
    agents = agents.sort_values("Revenue", ascending=True)

    fig, ax = plt.subplots(figsize=(14, 7))
    bars = ax.barh(agents["agent_id"], agents["Revenue"] / 1_000_000, color=PALETTE["teal"])
    ax.set_title("Top 10 Sales Agents by Revenue")
    ax.set_xlabel("Revenue (₹M)")
    ax.set_ylabel("Agent ID")
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.05, bar.get_y() + bar.get_height() / 2, f"₹{width:.1f}M", va="center", fontsize=9)
    save_figure(fig, "06_top_agents.png")


def make_q3_comparison(df):
    q3_mask = df["booking_date"].dt.month.isin([7, 8, 9])
    comparison = pd.DataFrame({
        "Period": ["Q3 (Jul-Sep)", "Non-Q3"],
        "Conversion": [df[q3_mask]["status"].eq("Confirmed").mean() * 100, df[~q3_mask]["status"].eq("Confirmed").mean() * 100],
        "Cancellation": [df[q3_mask]["status"].eq("Cancelled").mean() * 100, df[~q3_mask]["status"].eq("Cancelled").mean() * 100],
    })

    fig, ax = plt.subplots(figsize=(12, 7))
    x = np.arange(len(comparison["Period"]))
    width = 0.32
    ax.bar(x - width / 2, comparison["Conversion"], width, label="Conversion", color=PALETTE["blue"])
    ax.bar(x + width / 2, comparison["Cancellation"], width, label="Cancellation", color=PALETTE["rose"])
    ax.set_xticks(x)
    ax.set_xticklabels(comparison["Period"])
    ax.set_ylabel("Rate (%)")
    ax.set_title("Q3 Conversion Drop vs Non-Q3")
    ax.legend(frameon=False)
    for idx, value in enumerate(comparison["Conversion"]):
        ax.text(idx - width / 2, value + 1.2, f"{value:.1f}%", ha="center", fontsize=10)
    for idx, value in enumerate(comparison["Cancellation"]):
        ax.text(idx + width / 2, value + 1.2, f"{value:.1f}%", ha="center", fontsize=10)
    save_figure(fig, "07_q3_comparison.png")


def main():
    df = pd.read_csv(DATA_PATH, parse_dates=["booking_date"])
    make_kpi_overview(df)
    make_quarterly_chart(df)
    make_region_chart(df)
    make_package_chart(df)
    make_monthly_chart(df)
    make_agents_chart(df)
    make_q3_comparison(df)
    print(f"Generated chart images in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
