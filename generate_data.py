"""Builds the synthetic CSVs in data/. Same seed, same files."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).parent / "data"
DISTRICTS = ["Binagadi", "Nasimi", "Yasamal", "Khatai", "Surakhani", "Sabunchu"]
ARMS = ["sms", "email", "bill_insert", "holdout"]
COST = {"sms": 0.04, "email": 0.01, "bill_insert": 0.11, "holdout": 0.0}
UPLIFT = {"sms": 0.055, "email": 0.028, "bill_insert": 0.012, "holdout": 0.0}
LAUNCH = pd.Timestamp("2026-03-02")


def main(n=12_000, seed=41):
    rng = np.random.default_rng(seed)
    age = rng.choice(["18-34", "35-54", "55+"], n, p=[0.28, 0.47, 0.25])
    online = rng.random(n) < np.select([age == "18-34", age == "35-54"], [0.62, 0.45], 0.18)
    households = pd.DataFrame({
        "household_id": [f"H{i:06d}" for i in range(1, n + 1)],
        "district": rng.choice(DISTRICTS, n),
        "dwelling": rng.choice(["flat", "house"], n, p=[0.71, 0.29]),
        "meter_type": rng.choice(["smart", "analog"], n, p=[0.64, 0.36]),
        "age_band": age,
        "tenure_years": rng.integers(0, 21, n),
        "avg_monthly_kwh": rng.gamma(4.0, 62, n).round(0).astype(int),
        "paid_online_before": online.astype(int),
    })

    arm = rng.choice(ARMS, n, p=[0.3, 0.3, 0.2, 0.2])
    sent = LAUNCH + pd.to_timedelta(rng.integers(0, 3, n), unit="D")
    outreach = pd.DataFrame({
        "household_id": households.household_id,
        "arm": arm,
        "sent_on": sent,
        "cost_azn": [COST[a] for a in arm],
    })

    # response depends on arm, and SMS works noticeably better on people who already pay online
    p = 0.035 + 0.05 * online + np.array([UPLIFT[a] for a in arm])
    p += np.where((arm == "sms") & online, 0.035, 0.0)
    p -= np.where(age == "55+", 0.015, 0.0)
    joined = np.flatnonzero(rng.random(n) < p)
    delay = np.minimum(rng.exponential(9, joined.size).astype(int), 41)
    enrolments = pd.DataFrame({
        "household_id": households.household_id.to_numpy()[joined],
        "enrolled_on": sent[joined] + pd.to_timedelta(delay, unit="D"),
        "signup_via": rng.choice(["web", "app", "service_centre"], joined.size, p=[0.5, 0.36, 0.14]),
    })

    DATA.mkdir(exist_ok=True)
    households.to_csv(DATA / "households.csv", index=False)
    outreach.to_csv(DATA / "outreach.csv", index=False)
    enrolments.sort_values(["enrolled_on", "household_id"]).to_csv(DATA / "enrolments.csv", index=False)


if __name__ == "__main__":
    main()
