# SWYNEX IoT Internship, Task 03: Build Alerts

Simulated energy monitoring project. All data is synthetic practice data.

## Alert rules (`alert_rules.json`)
| Rule | Severity | Condition |
|---|---|---|
| R1 | CRITICAL | rolling average > 350 W |
| R2 | WARNING | rolling average > 300 W and not above 350 W |
| R3 | SPIKE | a single reading > 450 W |

- The rolling average covers the last 3 readings **of the same sensor**. Readings are 8 hours apart, so this is one day of samples.
- Comparisons are strictly "greater than": exactly 300 W does not alert.
- A row can raise R3 together with R1 or R2.
- No average is given for a sensor's first 2 readings, or when a reading is missing inside the window.

## Tools and setup
Python 3.8 or later, standard library only. Nothing to install.

    python alerts.py        # process input/practice-data.csv
    python run_tests.py     # run the 5 validation cases

## Workflow (original to output)
1. Read `input/practice-data.csv` (never modified).
2. Check each row. Bad rows go to `output/rejected_rows.csv` with a reason. No value is filled in.
3. Sort by time and calculate the rolling average per sensor.
4. Apply the rules and write the outputs.

Output files:
- `output/rolling_averages.csv`: accepted rows plus `rolling_avg_watts` and `alerts`
- `output/alerts.csv`: one line per alert, with the rule, value and threshold
- `output/rejected_rows.csv`: rejected rows (header only for the practice data)

## Input fields
| Field | Unit / meaning | Accepted |
|---|---|---|
| timestamp | ISO date/time, UTC | YYYY-MM-DDTHH:MM:SSZ |
| sensor_id | synthetic identifier | non-empty text, unique per timestamp |
| watts | watts | 0 to 600 |
| voltage | volts | 0 to 24 |
| status | fictional status | open, closed, pending |

## Result on the practice data
160 rows accepted, 0 rejected, 144 rolling averages, 53 alerts (18 CRITICAL, 18 WARNING, 17 SPIKE).

## Validation
See `validation-results.csv` and `evidence/test_log.txt`. Files in `test_data/` are synthetic examples made for these tests.

## Changes from the baseline
The previous task's output was not used. The baseline was rebuilt directly from the supplied practice CSV, as the learning guide allows. This task adds row checks, rolling averages, alert rules and tests.

## Assumptions
- The brief gives no threshold values, so 300, 350 and 450 W and the accepted ranges are chosen for this exercise.
- `status` does not suppress alerts, because its meaning is not defined.
- Voltage is range-checked but has no alert rule.

## Limitations
- Processes a saved file, not a live sensor stream, and sends no notifications.
- Thresholds are the same for all sensors and are not tuned on real equipment.
- A sustained high load raises an alert on every reading; there is no grouping or cooldown.
- The average reacts late to sudden changes; R3 only partly covers this.
- The expected alert counts in T01 come from a second calculation in the test script, not from manual counting.
