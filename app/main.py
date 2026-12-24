from config.settings import DEFAULT_DATASET
from data.loader import load_dataset
from data.inspector import inspect_dataset


def main():
    print("Factory Intelligence OS is starting...")
    df = load_dataset(DEFAULT_DATASET)
    inspect_dataset(df)


if __name__ == "__main__":
    main()
