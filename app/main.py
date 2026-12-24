# Bring in the pieces we need from our own files.
from config.settings import DEFAULT_DATASET          # where the CSV lives
from data.loader import load_dataset                 # reads the CSV into a table
from data.inspector import inspect_dataset           # prints a description of the data
from data.validator import validate_dataset, print_validation_report  # QC checks


def main():
    print("Factory Intelligence OS is starting...")

    # Step 1: load the data into a table called df
    df = load_dataset(DEFAULT_DATASET)

    # Step 2: describe it (for humans to read)
    inspect_dataset(df)

    # Step 3: run the QC checks and get back a list of results
    results = validate_dataset(df)

    # Step 4: print the report. If it says "not OK" (False), stop here.
    if not print_validation_report(results):
        print("Stopping: fix the data errors above before continuing.")
        return  # 'return' ends main() early, so nothing below runs

    # Only reached if validation passed (warnings are allowed)
    print("\nData passed validation. Ready for preprocessing.")


# Only run main() when this file is started directly
# (python -m app.main), not when another file imports it.
if __name__ == "__main__":
    main()