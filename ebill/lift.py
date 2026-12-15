import math

import numpy as np
import pandas as pd

Z95 = 1.959964


def two_proportion(x_test, n_test, x_ctrl, n_ctrl):
    """Difference in rates, 95% interval and two-sided p-value."""
    p1, p0 = x_test / n_test, x_ctrl / n_ctrl
    diff = p1 - p0
    se = math.sqrt(p1 * (1 - p1) / n_test + p0 * (1 - p0) / n_ctrl)
    pooled = (x_test + x_ctrl) / (n_test + n_ctrl)
    se0 = math.sqrt(pooled * (1 - pooled) * (1 / n_test + 1 / n_ctrl))
    z = diff / se0 if se0 else 0.0
    return diff, diff - Z95 * se, diff + Z95 * se, math.erfc(abs(z) / math.sqrt(2))


def lift_table(df, by=None):
    keys = [by] if by else []
    agg = df.groupby(keys + ["arm"]).agg(households=("enrolled", "size"),
                                         enrolled=("enrolled", "sum"),
                                         spend_azn=("cost_azn", "sum")).reset_index()
    groups = agg.groupby(by) if by else [(None, agg)]
    rows = []
    for segment, g in groups:
        g = g.set_index("arm")
        if "holdout" not in g.index:
            raise ValueError(f"No control observations in segment {segment!r}")
        ctrl = g.loc["holdout"]
        for arm, r in g.drop("holdout").iterrows():
            diff, low, high, p = two_proportion(r.enrolled, r.households, ctrl.enrolled, ctrl.households)
            extra = diff * r.households
            row = {
                "arm": arm,
                "households": int(r.households),
                "enrolled": int(r.enrolled),
                "holdout_n": int(ctrl.households),
                "holdout_enrolled": int(ctrl.enrolled),
                "spend_azn": round(r.spend_azn, 2),
                "estimated_extra": extra,
                "rate": r.enrolled / r.households,
                "holdout_rate": ctrl.enrolled / ctrl.households,
                "lift": diff,
                "ci_low": low,
                "ci_high": high,
                "p_value": p,
                # The report also suppresses this ratio after multiplicity adjustment.
                "azn_per_extra_signup": r.spend_azn / extra if low > 0 else np.nan,
            }
            if by:
                row = {by: segment, **row}
            rows.append(row)
    return pd.DataFrame(rows)


def cumulative_rate(df, days=42):
    out = {}
    for arm, g in df.groupby("arm"):
        hits = g.loc[g.enrolled == 1, "days_to_enrol"].astype(int)
        out[arm] = np.bincount(hits, minlength=days).cumsum() / len(g)
    return pd.DataFrame(out).rename_axis("day")


def adjust_family(tables):
    """Apply a single correction across all rows of the supplied reports."""
    p_values = np.concatenate([table.p_value.to_numpy() for table in tables])
    adjusted = holm(p_values)
    start = 0
    for table in tables:
        table["p_holm"] = adjusted[start:start + len(table)]
        table.loc[table.p_holm > 0.05, "azn_per_extra_signup"] = np.nan
        start += len(table)


def holm(p_values):
    """Step-down family-wise error adjustment, restored to input order."""
    p = np.asarray(p_values, dtype=float)
    order = p.argsort()
    adjusted = np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    return adjusted[order.argsort()].clip(0, 1)


def minimum_lift(n_test, n_ctrl, baseline=.05, target=.80, arms=3):
    """Approximate MDE in rate units, two-sided Bonferroni design."""
    from statistics import NormalDist
    normal = NormalDist()
    cutoff = normal.inv_cdf(1 - .05 / (2 * arms))
    lo, hi = 0., 1 - baseline
    for _ in range(50):
        mid = (lo + hi) / 2
        effect = 2 * (math.asin(math.sqrt(baseline + mid)) - math.asin(math.sqrt(baseline)))
        shift = effect / math.sqrt(1 / n_test + 1 / n_ctrl)
        power = normal.cdf(shift - cutoff) + normal.cdf(-shift - cutoff)
        if power < target:
            lo = mid
        else:
            hi = mid
    return hi
