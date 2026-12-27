# Zippto Night Owl: report
Live dashboard: https://zippto-night-owl-bggrtjvewhictdzbrplqn2.streamlit.app/ · [Answer table](ANSWERS.md) · [CFO memo](CFO_MEMO.md)

## M1 Data quality
| Issue | Rows | Fix |
|---|---|---|
| UTC and IST mixed (legacy_pos rows end in Z) | 102,224 | +5:30 to get IST |
| City spellings (Bombay, BLR, Gurgaon, Hyd, case, spaces) | 102,359 | mapped to 4 names |
| Duplicate orders (1,133 exact copies; the rest differ only in time format, source or city spelling) | 3,702 | DISTINCT after standardising |
| Test orders (is_test) | 917 raw, 900 after dedup | removed |
| Refunds as negative rows | 10,128 raw, 10,005 after dedup | joined to the original order |
| Cancelled orders | 8,661 after cleaning | excluded |

Row counts: raw 340,249 → deduplicated 336,547 → no test 335,647 → delivered orders 316,981.

## M2 Unit economics (since launch)
Margin per order = 22% × (GMV − discount) + delivery fee − rider − ₹7 packaging − night store cost.
Store cost = ₹2,300 × 16 night stores × 56 nights, including empty store-nights.

| City | 00-04 | 06-22 | 22-24 |
|---|---|---|---|
| Bengaluru | -1.77 | 97.91 | 88.85 |
| Gurugram | -50.65 | 98.46 | 90.26 |
| Hyderabad | -52.14 | 97.78 | 91.37 |
| Mumbai | -9.41 | 97.91 | 90.41 |

**Night orders are not margin-positive (₹-21.52).** Day figures carry no store cost because the cost sheet gives none.
The cost sheet formula does not deduct refunds. Removing the 22% margin on refunded GMV gives night ₹-24.36, so the conclusion is the same.

## M4 Experiment
Randomisation: 21,098 free vs 20,902 control (sample ratio p=0.34), ordering users' city mix p=0.34, pre-launch orders per user p=0.83. Balanced.

Per assigned user since launch (night_aov: converters only). Welch t-test, 95% CI. "converted" = at least one night order; frequency = night_orders. Contribution excludes the fixed store cost.

| metric | free | control | diff | ci_low | ci_high | lift_pct | p |
|---|---|---|---|---|---|---|---|
| pre_orders | 3.4076 | 3.4141 | -0.0065 | -0.0648 | 0.0517 | -0.19 | 0.826 |
| converted | 0.2153 | 0.2118 | 0.0035 | -0.0043 | 0.0114 | 1.67 | 0.377 |
| night_orders | 0.7467 | 0.6501 | 0.0966 | 0.067 | 0.1262 | 14.85 | 1.66e-10 |
| night_aov | 473.893 | 474.338 | -0.445 | -6.4473 | 5.5572 | -0.09 | 0.884 |
| day_orders | 3.4539 | 3.4213 | 0.0326 | -0.026 | 0.0912 | 0.95 | 0.275 |
| night_cm_before_store | 27.9089 | 40.2097 | -12.3008 | -14.1253 | -10.4763 | -30.59 | 8.759999999999999e-40 |
| total_cm_before_store | 364.4585 | 371.747 | -7.2884 | -13.6427 | -0.9341 | -1.96 | 0.0246 |

Weekly night orders per user (novelty check):

| week | control | free_delivery | lift_pct |
|---|---|---|---|
| 2026-09-28 | 0.0794 | 0.1084 | 36.5735 |
| 2026-10-05 | 0.0789 | 0.1003 | 27.1882 |
| 2026-10-12 | 0.0851 | 0.0954 | 12.0466 |
| 2026-10-19 | 0.079 | 0.0904 | 14.4234 |
| 2026-10-26 | 0.0801 | 0.0883 | 10.1906 |
| 2026-11-02 | 0.0815 | 0.0917 | 12.5093 |
| 2026-11-09 | 0.0819 | 0.088 | 7.4668 |
| 2026-11-16 | 0.0843 | 0.0842 | -0.0289 |

The lift falls from 37% to 0%, so the 8-week average (14.9%) overstates the lasting effect. Several metrics are tested, so treat the total-contribution p=0.025 with care.

## Bonus
- Day orders: free group +0.95% vs control (p=0.28). No proven spill-over into daytime.
- Forecast: linear trend × weekday factor; 14-day backtest MAPE 4.4%. Next 4 weeks: about 3,440, 3,390, 3,340, 3,290 night orders.

## M7 AI judgment
- AI (Claude) wrote the SQL, Python, dashboard and drafts.
- Checks: row counts reconciled at each step; app and legacy_pos hourly patterns line up after the UTC conversion; night margin from pooled totals (Q6) matches the city-week allocation.
- Where it was wrong: the first draft of experiment.py had leftover placeholder lines that built the night margin column from zeros before overwriting it. Found on review and removed.
