# SWYNEX IoT Task 02: Generate Simulated Readings

A Python simulator for a fictional energy monitoring case. It creates timestamped
sensor readings and flags missing or invalid values without replacing them.

## Run it
Needs Python 3.8 or newer. No extra packages. Run from this folder.

    python simulator.py      # writes output/simulated_readings.csv
    python run_tests.py      # writes validation-results.csv and tests/evidence/

Check another CSV:

    python simulator.py --input input/practice-data.csv --output output/checked.csv

Options: --count (160), --seed (42), --missing-rate (0.05, chance per cell).

## Workflow
1. Baseline: the first 8 supplied records (input/baseline.csv) are checked first
   (output/baseline_checked.csv). This baseline was rebuilt from the supplied
   input; the Task 1 output was not used.
2. Simulate 160 hourly readings from 8 sensors, starting 2026-01-08T00:00:00Z
   (the hour after the supplied data ends).
3. Randomly blank some watts, voltage and status cells to imitate dropouts.
4. Flag every row and save the CSV.

With the default settings: 160 rows, 140 OK, 20 MISSING.

## Fields
| Field | Meaning / unit |
|---|---|
| timestamp | ISO 8601 date and time, UTC |
| sensor_id | Synthetic ID, SENSOR-001 to SENSOR-008 |
| watts | Power in watts (W) |
| voltage | Voltage (V), fictional practice value |
| status | open, pending or closed |
| quality_flag | Added: OK, MISSING, INVALID or MISSING+INVALID |
| issues | Added: reason for the flag |

## Assumptions
- Limits are watts 0 to 500 and voltage 3 to 12. They come from the ranges seen in
  the practice data, not from a hardware specification.
- One reading per hour, sensors in rotation, matching the practice data.
- Values are independent uniform random numbers.
- Timestamps and sensor IDs are always generated; blanks are only injected into
  watts, voltage and status. The checker flags a blank in any of the five fields.

## Validation
See validation-results.csv: normal input (T01), empty input (T02a), missing value
(T02b) and constraint violation (T03). Logs and outputs are in tests/evidence/.

## Changes to the input
The supplied files are unchanged. The checker writes new files and adds only
quality_flag and issues.

## Limitations
- Random values have no daily load pattern and are not tied to each other, so they
  should not be used for energy analysis.
- The checker does not detect duplicate rows, gaps in time or unusual but
  in-range values.
- It is a batch script, with no real sensor, network or live streaming.
