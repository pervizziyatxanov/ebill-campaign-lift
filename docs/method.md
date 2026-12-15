# How to interpret the estimates

The [channel table](results/lift_by_arm.csv) reports proportions. Multiply a lift or an interval endpoint by 100 to express it in percentage points. For each arm, subtract the holdout rate from the observed registration rate. Use the resulting lift times the number assigned to estimate additional sign-ups.

## Why adjust the tests?

A two-sided test compares each registration proportion to the same holdout under the assumption that the rates are equal. The z-test pools the two rates under that assumption. The individual 95% intervals use separate estimates of variability for each group.

Testing many comparisons increases the chance of a false alarm. The Holm procedure ranks the p-values from smallest to largest, tests the smallest most strictly and relaxes the cutoff as comparisons pass. For three tests at the 5% level the successive thresholds are 0.05/3, 0.05/2 and 0.05. Stop at the first failure. The exported `p_holm` values can be compared directly with 0.05.

- Among the three primary comparisons, SMS and email pass. Bill inserts have an interval spanning zero. A small gain remains possible.
- All subgroup comparisons across the four segment tables form a second family. The 95% intervals remain individual intervals. A subgroup result needs an independent follow-up, especially with rare outcomes where the normal approximation is less accurate.
- Cost per additional sign-up is blank when the lower bound is at or below zero or the adjusted p-value exceeds 0.05. A small, uncertain denominator makes the cost ratio unstable.

## How large an effect was the study designed to see?

The minimum detectable effect (`mde_80`) describes a planning scenario. At a 5% baseline, this sample size would detect a gain of roughly 2.03 to 2.24 percentage points in about 80% of repeated tests under the model assumptions. The printed insert's estimated 1.14-point gain is smaller than that range. A larger test would be needed to resolve a small change reliably.

The calculation uses the actual assignment sizes, a two-sided Bonferroni threshold of 0.05/3 and an arcsine square-root transformation to stabilize the variance of proportions. The function searches for the smallest positive change reaching 80% power. The 5% baseline is a planning assumption, distinct from the observed 4.88% holdout rate.
