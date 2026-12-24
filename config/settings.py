from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Data folders
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

# Default dataset
DEFAULT_DATASET = RAW_DATA_DIR / "ai4i2020.csv"

# Column names in the AI4I dataset
TARGET_COLUMN = "Machine failure"
FAILURE_MODE_COLUMNS = ["TWF", "HDF", "PWF", "OSF", "RNF"]

# ---------------------------------------------------------------
# VALIDATION RULES
# These are our "spec limits" for the data, like the acceptable
# range on a lab test method. The validator checks data against them.
# ---------------------------------------------------------------

# Every column the dataset MUST have. If one is missing, we stop.
# The * "unpacks" the FAILURE_MODE_COLUMNS list, dropping its 5 names
# into this list (instead of putting a list inside a list).
REQUIRED_COLUMNS = [
    "UDI", "Product ID", "Type",
    "Air temperature [K]", "Process temperature [K]",
    "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]",
    TARGET_COLUMN, *FAILURE_MODE_COLUMNS,
]

# The only allowed machine types: L (low), M (medium), H (high) quality.
# Curly brackets { } make a "set": a group where order doesn't matter,
# handy for "is this value allowed?" checks.
VALID_MACHINE_TYPES = {"L", "M", "H"}

# Physically believable range for each sensor, as (minimum, maximum).
# Set a bit wider than the real data, so they catch impossible readings
# (broken sensor, typo) without flagging normal variation.
SENSOR_RANGES = {
    "Air temperature [K]": (290, 310),      # Kelvin. 290-310 K is about 17-37 °C
    "Process temperature [K]": (300, 320),  # the process runs hotter than the air
    "Rotational speed [rpm]": (1000, 3000), # revolutions per minute
    "Torque [Nm]": (0, 100),                # twisting force, newton-metres
    "Tool wear [min]": (0, 300),            # minutes the current tool has been used
}