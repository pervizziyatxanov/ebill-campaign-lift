import argparse
from pathlib import Path

from ebill import charts
from ebill.lift import adjust_family, cumulative_rate, lift_table, minimum_lift
from ebill.load import build_frame, load


def main():
    ap = argparse.ArgumentParser(description="E-bill campaign readout")
    ap.add_argument("--data", default="data")
    ap.add_argument("--out", default="outputs")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    df = build_frame(*load(args.data))

    # Variables known before contact provide a basic check on the assignment.
    balance = df.groupby("arm").agg(
        households=("household_id", "size"),
        online_share=("paid_online_before", "mean"),
        mean_kwh=("avg_monthly_kwh", "mean"),
        mean_tenure=("tenure_years", "mean"),
    )
    balance.to_csv(out / "assignment_summary.csv", float_format="%.5f")

    overall = lift_table(df)
    adjust_family([overall])
    n_ctrl = int(df.arm.eq("holdout").sum())
    overall["mde_80"] = [minimum_lift(n, n_ctrl, arms=len(overall)) for n in overall.households]
    overall.to_csv(out / "lift_by_arm.csv", index=False)
    segments = {key: lift_table(df, key) for key in ("digital", "age_band", "district", "meter_type")}
    adjust_family(list(segments.values()))
    for key, table in segments.items():
        table.to_csv(out / f"lift_by_{key}.csv", index=False)

    charts.lift_by_arm(overall, out / "lift_by_arm.png")
    charts.enrolment_curve(cumulative_rate(df), out / "enrolment_curve.png")
    charts.segment_heatmap(df, out / "segments.png")
    print(overall.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
