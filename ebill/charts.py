import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import PercentFormatter


def lift_by_arm(table, path):
    fig, ax = plt.subplots(figsize=(7, 3.5))
    t = table.sort_values("lift")
    labels = t.arm.replace({"bill_insert": "Bill insert", "sms": "SMS", "email": "Email"})
    ax.errorbar(100 * t.lift, labels, xerr=[100 * (t.lift - t.ci_low), 100 * (t.ci_high - t.lift)],
                fmt="o", capsize=4, color="#126B63", linewidth=2)
    ax.axvline(0, color="grey", lw=1, ls="--")
    ax.set_xlabel("Difference from holdout (percentage points)")
    ax.set_title("E-bill enrolment lift with 95% intervals · simulated")
    _save(fig, path)


def enrolment_curve(curve, path):
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.lineplot(data=curve, dashes=False, ax=ax)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("days since assignment")
    ax.set_title("Cumulative enrolment by arm · simulated")
    _save(fig, path)


def segment_heatmap(df, path):
    grid = df.pivot_table(index=["digital", "age_band"], columns="arm", values="enrolled", aggfunc="mean")
    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.heatmap(grid, annot=True, fmt=".1%", cmap="Blues", cbar=False, ax=ax)
    ax.set_ylabel("")
    ax.set_title("Enrolment rate by segment · simulated")
    _save(fig, path)


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
