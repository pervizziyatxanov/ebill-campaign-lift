# Which e-bill reminder earns an extra registration?

https://github.com/user-attachments/assets/6d5fe15d-a3fe-4443-a1c8-737eee4db576

**Synthetic data.** In this simulated utility campaign, 12,000 households were randomly assigned to SMS, email, a printed bill insert or a holdout group that received no reminder. The data generator sets different response probabilities by channel, so these figures illustrate how to evaluate a campaign.

The [Python analysis](ebill/lift.py) uses pandas and NumPy to compare each reminder with the holdout group and estimate the cost of an extra registration.

## What would the marketing team do next?

SMS had the biggest estimated gain over the holdout. Email cost **0.37 AZN per additional registration**, compared with **0.48 AZN for SMS**. If the budget is tight, test email first among reachable households. Before rolling out a second contact, run a separate trial to learn whether SMS adds value after email. Each household here had only one assignment.

| Assignment | Registered / assigned | Rate | Change vs holdout in percentage points (95% interval) | Spend, AZN |
|---|---:|---:|---:|---:|
| SMS | 472 / 3,593 | 13.1% | +8.3 (6.8 to 9.7) | 143.72 |
| Email | 277 / 3,665 | 7.6% | +2.7 (1.5 to 3.9) | 36.65 |
| Bill insert | 145 / 2,407 | 6.0% | +1.1 (−0.1 to 2.4) | 264.77 |
| Holdout | 114 / 2,335 | 4.9% | Reference | 0.00 |

![Simulated lift in percentage points by channel](docs/results/lift_by_arm.png)

**The denominator matters.** Applying the holdout rate to 3,593 SMS households gives about 175 expected sign-ups without a reminder. Subtracting those from 472 observed sign-ups gives an estimated 297 extra. Dividing 143.72 AZN by the unrounded estimate gives 0.48 AZN per extra sign-up. These costs cover messages only. Profitability also depends on how long a customer keeps paperless billing and the cost of printing and delivery.

## Reproduce the report

Run from the project root with Python 3.10 or newer. The three input CSVs are included.

```bash
python -m pip install -r requirements.txt
python run_report.py
python -m pytest -q
```

The report writes to `outputs/`. Compare with the [saved results](docs/results). To refresh the checked-in tables and figures, use `python run_report.py --out docs/results`. Run `python generate_data.py` only to regenerate the simulation.

The loader checks IDs, assignments, costs and dates before computing outcomes. The holdout also gets a start date. Everyone assigned stays in the denominator and only registrations on days 0 through 41 count. The [assignment summary](docs/results/assignment_summary.csv) compares baseline consumption, tenure and online payment history across groups. The share that previously paid online varies from 41.9% to 43.5%.

See the [method notes](docs/method.md) for the tests, multiple comparisons and the smallest effect this design could reliably detect.
