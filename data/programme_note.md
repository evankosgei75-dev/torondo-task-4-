# Programme note: appliance-finance programme 2026

Dhoopkiran Mini-Grids (fictional). Written by the programme officer, November 2026.

## How villages were chosen

- In October 2025 the company invited the customer committees of all 60 mini-grid villages to apply.
- 22 villages applied between 3 Nov 2025 and 7 Jan 2026. Applications needed a signed list of at least 10 customers who wanted an appliance and a room for the shared flour mill.
- The committee approved the first 18 complete applications by date. The other 4 were put on a waitlist for 2027. They were told the same week.
- Nobody chose villages at random. In practice the villages that applied early had active committees, more connections and more shops. `villages.csv` has `application_status` and `applied_on` for every village.

## What each programme village received

- Interest-free instalments for about 25 customers' first appliances (the company pays the interest).
- One energy mitra: a trained local helper paid a monthly fee to help customers choose, install and use the appliances safely.
- A one-day demonstration camp in the village.
- A shared flour mill (the company paid half).

## Start dates

- The plan was to start all 18 villages in the week of **2 March 2026** (`planned_start` in `villages.csv`).
- Appliances for 4 villages arrived late from the dealer. These villages actually started in the week of **4 May 2026**: V-03 (Kusumgarh), V-14 (Amlajhar), V-28 (Amlapani), V-38 (Jamunpali).
- Appliances were delivered in batches and customers took time to start using them, so we did not expect any change in the first month and a half.

## What we have not done

- We have not compared the programme villages with any other villages. Weekly sales data is in `village_weekly_kwh.csv`.
