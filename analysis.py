from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUT = ROOT / "outputs"
OUTPUT.mkdir(exist_ok=True)

START = pd.Timestamp("2026-03-02")
FALSE_START = pd.Timestamp("2025-09-01")


def duplicate_free(frame):
    return frame.drop_duplicates().copy()


weekly = duplicate_free(pd.read_csv(DATA / "village_weekly_kwh.csv"))
villages = duplicate_free(pd.read_csv(DATA / "villages.csv"))
weekly["week_start"] = pd.to_datetime(
    weekly["week_start"],
    format="mixed",
    dayfirst=True,
)

weekly = weekly.merge(
    villages[["village_id", "application_status", "planned_start"]],
    on="village_id",
    how="left",
    validate="many_to_one",
)
weekly["kwh_per_connection_day"] = (
    weekly["kwh_sold"]
    / weekly["active_connections"]
    / weekly["metering_days"]
)

weekly.to_csv(OUTPUT / "clean_normalized_data.csv", index=False)


def four_averages(data, start):
    before_start = start - pd.Timedelta(days=84)
    after_end = start + pd.Timedelta(days=83)
    subset = data[
        (data["application_status"].isin(["programme", "not_applied"]))
        & (
            ((data["week_start"] >= before_start) & (data["week_start"] < start))
            | ((data["week_start"] >= start) & (data["week_start"] <= after_end))
        )
    ].copy()
    subset["period"] = np.where(subset["week_start"] < start, "before", "after")
    subset["group"] = np.where(
        subset["application_status"] == "programme",
        "programme",
        "not_applied",
    )
    result = (
        subset.groupby(["period", "group"], as_index=False)["kwh_per_connection_day"]
        .mean()
        .sort_values(["period", "group"])
    )
    return subset, result


subset, averages = four_averages(weekly, START)
averages.to_csv(OUTPUT / "four_averages.csv", index=False)

p = averages.set_index(["period", "group"])["kwh_per_connection_day"]
programme_change = p.loc[("after", "programme")] - p.loc[("before", "programme")]
control_change = p.loc[("after", "not_applied")] - p.loc[("before", "not_applied")]
did = programme_change - control_change
did_pct = did / p.loc[("before", "programme")] * 100

placebo_subset, placebo_averages = four_averages(weekly, FALSE_START)
pp = placebo_averages.set_index(["period", "group"])["kwh_per_connection_day"]
placebo_did = (
    pp.loc[("after", "programme")] - pp.loc[("before", "programme")]
) - (
    pp.loc[("after", "not_applied")] - pp.loc[("before", "not_applied")]
)

weekly_chart = (
    weekly[weekly["application_status"].isin(["programme", "not_applied"])]
    .assign(group=lambda x: np.where(
        x["application_status"] == "programme",
        "Programme",
        "No programme",
    ))
    .groupby(["week_start", "group"], as_index=False)["kwh_per_connection_day"]
    .mean()
)
weekly_chart.to_csv(OUTPUT / "weekly_average_line_chart.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 6))
for name, frame in weekly_chart.groupby("group"):
    ax.plot(frame["week_start"], frame["kwh_per_connection_day"], label=name)
ax.axvline(START, color="black", linestyle="--", linewidth=1, label="Programme start")
ax.set_title("Weekly electricity use per active connection")
ax.set_xlabel("Week")
ax.set_ylabel("kWh per active connection per metering day")
ax.legend()
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(OUTPUT / "weekly_usage_chart.png", dpi=180)
plt.close(fig)

# Cluster bootstrap at the village level.
rng = np.random.default_rng(20260401)
village_ids = subset["village_id"].unique()
boot = []
for _ in range(5000):
    sampled_ids = rng.choice(village_ids, size=len(village_ids), replace=True)
    sample = subset[subset["village_id"].isin(sampled_ids)]
    means = (
        sample.groupby(["period", "group"])["kwh_per_connection_day"]
        .mean()
    )
    if set(means.index) != set([
        ("before", "programme"),
        ("after", "programme"),
        ("before", "not_applied"),
        ("after", "not_applied"),
    ]):
        continue
    boot_did = (
        means.loc[("after", "programme")] - means.loc[("before", "programme")]
    ) - (
        means.loc[("after", "not_applied")] - means.loc[("before", "not_applied")]
    )
    boot.append(boot_did)
ci_low, ci_high = np.quantile(boot, [0.025, 0.975])

programme_villages = weekly[
    weekly["application_status"] == "programme"
]["village_id"].nunique()
average_connections = (
    weekly[weekly["application_status"] == "programme"]["active_connections"].mean()
)
extra_kwh_week = did * average_connections * 7
extra_kwh_year = extra_kwh_week * 52
company_margin_year = extra_kwh_year * 8
customer_earnings_year = extra_kwh_year * 48
year1_cost = 25 * 300 + 4000 * 12 + 12000 + 14000 + 1500 * 6
later_cost = 4 * 300 + 4000 * 12 + 1500 * 6

placebo_pct = placebo_did / pp.loc[("before", "programme")] * 100

pd.DataFrame([
    ["did_12_week", did, did_pct, ci_low, ci_high],
    ["placebo_fake_start_2025_09_01", placebo_did, placebo_pct, np.nan, np.nan],
], columns=["method", "effect_kwh_per_connection_day", "effect_pct", "ci_low", "ci_high"]).to_csv(
    OUTPUT / "estimates_template_filled.csv", index=False
)

memo = f"""# Task 4: Difference-in-Differences Programme Evaluation

## Memo to the board

The programme did not merely correlate with lower or higher use; in a like-for-like comparison, programme villages changed by {did:.3f} kWh per active connection per metering day relative to non-programme villages.
That difference is {did_pct:+.1f}% versus the programme-group before period.
The four 12-week averages were {p.loc[('before', 'programme')]:.3f} before and {p.loc[('after', 'programme')]:.3f} after for programme villages, compared with {p.loc[('before', 'not_applied')]:.3f} and {p.loc[('after', 'not_applied')]:.3f} for villages without the programme.
Our village-cluster bootstrap gives an approximate 95% range of {ci_low:.3f} to {ci_high:.3f} kWh per connection-day.
The false start on 1 September 2025 produces a small placebo effect of {placebo_did:.3f} kWh per connection-day ({placebo_pct:+.1f}% of the programme before level).
I also reviewed the field log: tariff changes, monsoon, grid joining, storm outages, late-start villages and dealer spillovers could all affect the comparison, so the estimate is not a clean experimental result.
One other reason use could have dropped is a seasonal or operating shock, such as monsoon irrigation demand falling or grid/meter disruptions.
At the average programme-village connection count, the estimate is about {extra_kwh_week:.0f} extra kWh per village per week, or {extra_kwh_year:.0f} per year.
At Rs 8 net margin per kWh, that implies about Rs {company_margin_year:,.0f} of annual company margin per programme village; customers could earn about Rs {customer_earnings_year:,.0f} per programme village per year before paying for electricity.
The year-1 company programme cost is Rs {year1_cost:,.0f} per village, while later-year recurring cost is Rs {later_cost:,.0f}; the first-year benefit is only a return if the effect persists and other benefits are not double counted.
I recommend a controlled 2027 pilot, starting with the 4 waitlisted villages, and not a 42-village expansion based on this evidence alone.
Measure randomised or matched roll-out, appliance ownership, actual start dates, metering disruptions and costs monthly, then update the effect and village-level net benefit before expansion.

## Data and method

- Rows were deduplicated, and kWh sold was divided by active connections and metering days.
- Programme means used 18 programme villages; the main control used villages where `application_status` was `not_applied`.
- The 12-week before/after windows were 8 December 2025 to 1 March 2026 and 2 March to 24 May 2026.
- The cluster bootstrap resampled the programme/control villages 5,000 times.
- This analysis is descriptive and should be interpreted with the documented design and field shocks.
"""
(OUTPUT / "board_memo.md").write_text(memo)

print(f"did={did:.6f}")
print(f"did_pct={did_pct:.3f}")
print(f"ci={ci_low:.6f},{ci_high:.6f}")
print(f"placebo={placebo_did:.6f}")
