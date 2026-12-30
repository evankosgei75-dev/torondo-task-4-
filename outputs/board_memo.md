# Task 4: Difference-in-Differences Programme Evaluation

## Memo to the board

The programme did not merely correlate with lower or higher use; in a like-for-like comparison, programme villages changed by 0.009 kWh per active connection per metering day relative to non-programme villages.
That difference is +1.0% versus the programme-group before period.
The four 12-week averages were 0.894 before and 0.837 after for programme villages, compared with 0.858 and 0.792 for villages without the programme.
Our village-cluster bootstrap gives an approximate 95% range of 0.000 to 0.019 kWh per connection-day.
The false start on 1 September 2025 produces a small placebo effect of 0.004 kWh per connection-day (+0.5% of the programme before level).
I also reviewed the field log: tariff changes, monsoon, grid joining, storm outages, late-start villages and dealer spillovers could all affect the comparison, so the estimate is not a clean experimental result.
One other reason use could have dropped is a seasonal or operating shock, such as monsoon irrigation demand falling or grid/meter disruptions.
At the average programme-village connection count, the estimate is about 22 extra kWh per village per week, or 1145 per year.
At Rs 8 net margin per kWh, that implies about Rs 9,163 of annual company margin per programme village; customers could earn about Rs 54,978 per programme village per year before paying for electricity.
The year-1 company programme cost is Rs 90,500 per village, while later-year recurring cost is Rs 58,200; the first-year benefit is only a return if the effect persists and other benefits are not double counted.
I recommend a controlled 2027 pilot, starting with the 4 waitlisted villages, and not a 42-village expansion based on this evidence alone.
Measure randomised or matched roll-out, appliance ownership, actual start dates, metering disruptions and costs monthly, then update the effect and village-level net benefit before expansion.

## Data and method

- Rows were deduplicated, and kWh sold was divided by active connections and metering days.
- Programme means used 18 programme villages; the main control used villages where `application_status` was `not_applied`.
- The 12-week before/after windows were 8 December 2025 to 1 March 2026 and 2 March to 24 May 2026.
- The cluster bootstrap resampled the programme/control villages 5,000 times.
- This analysis is descriptive and should be interpreted with the documented design and field shocks.
