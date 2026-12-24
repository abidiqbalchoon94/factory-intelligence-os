import pandas as pd

from config.settings import TARGET_COLUMN, FAILURE_MODE_COLUMNS


def inspect_dataset(df: pd.DataFrame) -> None:
    """Print a quick health check of the dataset."""

    print("\n=== 1. Size ===")
    print(f"{df.shape[0]:,} rows x {df.shape[1]} columns")

    print("\n=== 2. Columns and data types ===")
    print(df.dtypes)

    print("\n=== 3. Missing values per column ===")
    print(df.isna().sum())

    print("\n=== 4. Duplicate rows ===")
    print(df.duplicated().sum())

    print("\n=== 5. Machine failure balance ===")
    print(df[TARGET_COLUMN].value_counts())
    print(f"Failure rate: {df[TARGET_COLUMN].mean():.2%}")

    print("\n=== 6. Failures by type ===")
    print(df[FAILURE_MODE_COLUMNS].sum())

    print("\n=== 7. Sensor summary statistics ===")
    print(df.describe().T)