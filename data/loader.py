import pandas as pd

def load_dataset(filepath):
    """
    Load a dataset from a CSV file.

    Args:
        filepath (Path): The path to the CSV file.

    Returns:
        pd.DataFrame: The loaded dataset.
    """
    print(f"Loading dataset from:\n{filepath}")

    df = pd.read_csv(filepath)

    return df