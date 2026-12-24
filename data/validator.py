# Bring in pandas, the library for working with tables (DataFrames).
import pandas as pd

# Bring in our rules from the settings file, so they live in one place.
from config.settings import (
    REQUIRED_COLUMNS,
    VALID_MACHINE_TYPES,
    SENSOR_RANGES,
    TARGET_COLUMN,
    FAILURE_MODE_COLUMNS,
)


def _result(check, passed, detail, severity="error"):
    """Package one check's outcome in a consistent format."""
    # Every check fills in the same "results form" with 4 boxes:
    #   check    -> name of the check
    #   passed   -> True (good) or False (problem)
    #   detail   -> short explanation with numbers
    #   severity -> "error" (stop) or "warning" (continue, but record it)
    # severity="error" means: if we don't say otherwise, treat it as an error.
    # The _ at the start of the name means "helper for this file only".
    return {"check": check, "passed": passed, "detail": detail, "severity": severity}


def validate_dataset(df: pd.DataFrame) -> list[dict]:
    """Run data quality checks and return one result per check."""
    # df: pd.DataFrame  -> this function takes a table, called df
    # -> list[dict]     -> and gives back a list of results forms

    results = []  # start with an empty list; each check adds one form

    # ---------- CHECK 1: are all expected columns present? ----------
    # Go through every required column name and keep the ones NOT found.
    # Excel idea: a lookup for each name, keeping the #N/A ones.
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    # "not missing_cols" is True when the list is empty (nothing missing).
    results.append(_result("Required columns", not missing_cols,
                           f"Missing: {missing_cols}" if missing_cols else "All present"))
    # If columns are missing, the checks below would crash,
    # so stop here and return what we have.
    if missing_cols:
        return results

    # ---------- CHECK 2: any blank values? ----------
    # .isna() marks each cell True if blank. .sum().sum() counts them:
    # the first sum totals each column, the second totals all columns.
    n_missing = int(df[REQUIRED_COLUMNS].isna().sum().sum())
    results.append(_result("No missing values", n_missing == 0, f"{n_missing} missing values"))

    # ---------- CHECK 3: any duplicate records? ----------
    # UDI is the unique row ID. .duplicated() marks repeats as True,
    # and .sum() counts them (True counts as 1, False as 0).
    n_dupes = int(df["UDI"].duplicated().sum())
    results.append(_result("Unique record IDs", n_dupes == 0, f"{n_dupes} duplicate IDs"))

    # ---------- CHECK 4: machine type is one of L, M, H ----------
    # .unique() lists the distinct values found, e.g. {"L", "M", "H"}.
    # Subtracting the allowed set leaves only the NOT-allowed values.
    bad_types = set(df["Type"].unique()) - VALID_MACHINE_TYPES
    results.append(_result("Valid machine types", not bad_types,
                           f"Unexpected: {bad_types}" if bad_types else "All L/M/H"))

    # ---------- CHECK 5: sensor readings within believable ranges ----------
    # Loop through each sensor and its (low, high) limits from settings.
    for col, (low, high) in SENSOR_RANGES.items():
        # .between(low, high) is True if a value is inside the range.
        # ~ means NOT, so ~ ... between(...) is True if OUTSIDE the range.
        # .sum() counts how many readings are out of spec.
        n_out = int((~df[col].between(low, high)).sum())
        results.append(_result(f"{col} in {low}-{high}", n_out == 0, f"{n_out} out of range"))

    # ---------- CHECK 6: physics check ----------
    # The process should always be hotter than the surrounding air.
    # Count rows where it isn't. That would mean a faulty sensor.
    n_cooler = int((df["Process temperature [K]"] <= df["Air temperature [K]"]).sum())
    results.append(_result("Process hotter than air", n_cooler == 0, f"{n_cooler} rows violate this"))

    # ---------- CHECK 7: target column only contains 0 or 1 ----------
    # .isin([0, 1]) is True for allowed values; ~ flips it to find bad ones.
    bad_target = int((~df[TARGET_COLUMN].isin([0, 1])).sum())
    results.append(_result("Target is 0/1", bad_target == 0, f"{bad_target} invalid values"))

    # ---------- CHECK 8: do the labels agree with each other? ----------
    # Helper column 1: was ANY failure type flagged in this row?
    #   .sum(axis=1) adds ACROSS each row (axis=0 would add DOWN columns).
    #   > 0 turns the total into True/False. Excel: =SUM(J2:N2)>0
    has_mode = df[FAILURE_MODE_COLUMNS].sum(axis=1) > 0

    # Helper column 2: did the machine fail?  Excel: =I2=1
    failed = df[TARGET_COLUMN] == 1

    # & means AND, ~ means NOT. .sum() counts the True rows (like COUNTIFS).
    # Conflict type A: a failure type flagged, but no failure recorded.
    mode_no_failure = int((has_mode & ~failed).sum())
    # Conflict type B: a failure recorded, but no failure type flagged.
    failure_no_mode = int((failed & ~has_mode).sum())

    n_conflicts = mode_no_failure + failure_no_mode  # total contradicting rows

    results.append(_result(
        "Label consistency",
        n_conflicts == 0,  # passes only if there are zero conflicts
        f"{n_conflicts} conflicting rows ({mode_no_failure} type without failure, "
        f"{failure_no_mode} failure without type)",
        severity="warning",  # a WARNING, not an error: we keep going (see docs/data_decisions.md)
    ))

    # Hand the full list of results forms back to whoever called this function.
    return results


def print_validation_report(results: list[dict]) -> bool:
    """Print the results. Return True if no errors (warnings are allowed)."""
    print("\n=== Data validation ===")  # \n adds a blank line before the heading

    # Go through each results form, one at a time.
    for r in results:
        # r["passed"] reads the "passed" box on this form.
        # Nested IF, like Excel: IF(passed,"PASS",IF(warning,"WARN","FAIL"))
        if r["passed"]:
            status = "PASS"
        elif r["severity"] == "warning":
            status = "WARN"
        else:
            status = "FAIL"
        # Print one line, e.g.  [WARN] Label consistency: 27 conflicting rows ...
        print(f"[{status}] {r['check']}: {r['detail']}")

    # Keep only the forms that FAILED and are ERRORS (warnings are ignored here).
    # This one-line filter is a "list comprehension", like Excel FILTER.
    errors = [r for r in results if not r["passed"] and r["severity"] == "error"]

    # An empty list counts as "nothing", so "not errors" is True when there are none.
    if not errors:
        print("\nResult: OK to proceed")
    else:
        print(f"\nResult: {len(errors)} error(s), stop and fix")  # len() counts items

    # Send back True (go ahead) or False (stop) to main.py.
    return not errors