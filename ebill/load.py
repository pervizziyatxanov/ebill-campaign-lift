from pathlib import Path

import numpy as np
import pandas as pd

WINDOW_DAYS = 42


def load(data_dir="data"):
    d = Path(data_dir)
    households = pd.read_csv(d / "households.csv")
    outreach = pd.read_csv(d / "outreach.csv", parse_dates=["sent_on"])
    enrolments = pd.read_csv(d / "enrolments.csv", parse_dates=["enrolled_on"])
    return households, outreach, enrolments


def build_frame(households, outreach, enrolments):
    """One row per household with its arm and whether it enrolled inside the window."""
    for name, table in [("households", households), ("outreach", outreach), ("enrolments", enrolments)]:
        if table.household_id.isna().any():
            raise ValueError(f"{name}: missing household_id")
        if not table.household_id.isin(households.household_id).all():
            raise ValueError(f"{name}: unknown household_id")
        dupes = table.household_id.duplicated().sum()
        if dupes:
            raise ValueError(f"{name}: {dupes} duplicated household_id values")

    if outreach.sent_on.isna().any() or enrolments.enrolled_on.isna().any():
        raise ValueError("missing assignment or enrolment date")
    if not np.isfinite(outreach.cost_azn).all() or (outreach.cost_azn < 0).any():
        raise ValueError("invalid contact cost")
    if outreach.arm.isna().any() or "holdout" not in set(outreach.arm):
        raise ValueError("missing assignment or holdout")
    if not households.paid_online_before.isin([0, 1]).all():
        raise ValueError("expected binary online payment flag")

    df = households.merge(outreach, on="household_id", validate="one_to_one")
    if len(df) != len(households):
        raise ValueError("some households have no outreach row")

    df = df.merge(enrolments, on="household_id", how="left", validate="one_to_one")
    days = (df.enrolled_on - df.sent_on).dt.days
    if (days < 0).any():
        raise ValueError("enrolment dated before the message was sent")
    df["days_to_enrol"] = days
    df["enrolled"] = days.between(0, WINDOW_DAYS - 1).astype(int)
    df["digital"] = df.paid_online_before.map({1: "pays online", 0: "pays offline"})
    return df
