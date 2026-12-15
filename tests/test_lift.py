import pandas as pd
import pytest

from ebill.lift import two_proportion
from ebill.load import build_frame, load


def test_equal_rates_give_no_lift():
    diff, low, high, p = two_proportion(50, 1000, 100, 2000)
    assert diff == pytest.approx(0)
    assert low < 0 < high
    assert p == pytest.approx(1)


def test_clear_difference_is_significant():
    assert two_proportion(200, 1000, 100, 1000)[3] < 0.001


def test_late_enrolment_is_not_counted():
    households = pd.DataFrame({"household_id": ["a", "b"], "paid_online_before": [0, 1]})
    outreach = pd.DataFrame({"household_id": ["a", "b"], "arm": ["sms", "holdout"],
                             "sent_on": pd.to_datetime(["2026-03-02"] * 2), "cost_azn": [0.04, 0]})
    enrolments = pd.DataFrame({"household_id": ["a", "b"],
                               "enrolled_on": pd.to_datetime(["2026-04-13", "2026-04-12"])})
    assert build_frame(households, outreach, enrolments).enrolled.tolist() == [0, 1]


def test_shipped_data_loads():
    df = build_frame(*load())
    assert len(df) == 12_000
    assert set(df.arm) == {"sms", "email", "bill_insert", "holdout"}


def test_holm_and_power():
    from ebill.lift import holm, minimum_lift
    assert holm([.04, .01, .03]) == pytest.approx([.06, .03, .06])
    assert minimum_lift(4000, 3000) < minimum_lift(2000, 1500)


@pytest.mark.parametrize("problem", ["orphan", "duplicate", "missing_date", "missing_cost"])
def test_invalid_source_rows_fail_before_join(problem):
    households, outreach, enrolments = load()
    if problem == "orphan":
        enrolments.loc[0, "household_id"] = "UNKNOWN"
    elif problem == "duplicate":
        outreach.loc[0, "household_id"] = outreach.loc[1, "household_id"]
    elif problem == "missing_cost":
        outreach.loc[0, "cost_azn"] = float("nan")
    else:
        enrolments.loc[0, "enrolled_on"] = pd.NaT
    with pytest.raises(ValueError):
        build_frame(households, outreach, enrolments)


def test_adjustment_spans_tables_and_suppresses_uncertain_costs():
    from ebill.lift import adjust_family
    a = pd.DataFrame({"p_value": [.04], "azn_per_extra_signup": [.4]})
    b = pd.DataFrame({"p_value": [.001, .03], "azn_per_extra_signup": [.3, .2]})
    adjust_family([a, b])
    assert a.p_holm.item() == pytest.approx(.06)
    assert pd.isna(a.azn_per_extra_signup.item())
    assert b.azn_per_extra_signup[0] == pytest.approx(.3)


def test_arm_counts_and_holdout():
    from ebill.lift import lift_table
    t = lift_table(build_frame(*load())).set_index("arm")
    assert (t.households.sum() + t.holdout_n.iloc[0]) == 12000
    assert t.loc["sms", "enrolled"] == 472
    assert t.loc["sms", "lift"] == pytest.approx(472 / 3593 - 114 / 2335)
