# Data decisions

## 1. Prediction target
We predict `Machine failure` (1 = failed, 0 = did not fail), because it is the overall operational outcome that matters to production.

## 2. Failure-type columns are excluded from model inputs
`TWF`, `HDF`, `PWF`, `OSF` and `RNF` describe *how* a machine failed. They are only known after a failure has happened and been inspected. Using them as inputs would be data leakage: the model would score highly in testing but could not work in production, where these values do not yet exist. It is like predicting whether a lab batch will fail QC by reading its final QC report, which only exists after testing. 

Sensor readings (temperatures, rotational speed, torque, tool wear) are available before a failure and are used as inputs.

## 3. Inconsistent labels are flagged, not removed
Inspection found 27 rows where the labels disagree:
- 18 rows have `RNF = 1` but `Machine failure = 0`
- 9 rows have `Machine failure = 1` but no failure type recorded

We keep these rows and treat `Machine failure` as the source of truth. The validator will report them on every run so the issue stays visible and traceable.

## 4. Class imbalance
Only 3.39% of rows are failures (339 of 10,000). A model that always predicts "no failure" would be 96.6% accurate while catching none. Models will therefore be judged on recall, precision and related metrics, not accuracy.

- **Accuracy** = correct predictions / all predictions
- **Recall** = failures caught / all actual failures (how many real failures did we catch?)
- **Precision** = correct failure alarms / all failure alarms (when we raise an alarm, how often is it real?)

In maintenance, missing a real failure usually costs more than a false alarm, so recall is prioritised, while keeping precision high enough that alarms are still trusted.