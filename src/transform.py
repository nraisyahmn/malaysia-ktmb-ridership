
import json
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone


# 1. CONFIGURATION

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)


# 2. FIND LATEST RAW JSON FILE

def get_latest_raw_file():

    files = list(RAW_DATA_DIR.glob("ktmb_ridership_2025_2026_*.json"))

    if not files:
        raise FileNotFoundError("No raw KTMB JSON files found.")

    latest_file = max(files, key=lambda file: file.stat().st_mtime)

    print(f"Reading raw file: {latest_file.name}")

    return latest_file


# 3. LOAD RAW DATA

def load_raw_data(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError("Expected a list of JSON records.")

    df = pd.DataFrame(records)

    print(f"Raw records loaded: {len(df)}")

    return df


# 4. DATA CLEANING

def clean_data(df):

    print("\nStarting data cleaning...")

    required_columns = ["date", "service", "ridership"]

    # Check required columns
    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing expected columns: {missing_columns}"
        )

    # Keep the relevant original columns
    df = df[required_columns].copy()

    # Convert date to datetime
    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    # Standardise service names
    df["service"] = (
        df["service"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    # Convert ridership into numeric values
    df["ridership"] = pd.to_numeric(
        df["ridership"],
        errors="coerce"
    )

    # Report missing values before removing invalid rows
    print("\nMissing values before cleaning:")
    print(df.isnull().sum())

    # Remove rows with missing required values
    df = df.dropna(subset=required_columns).copy()

    # Remove negative ridership values
    df = df[df["ridership"] >= 0].copy()

    # Ensure ridership contains whole numbers
    df = df[df["ridership"] % 1 == 0].copy()
    df["ridership"] = df["ridership"].astype("int64")

    # Filter date range
    df = df[
        (df["date"] >= "2025-01-01") &
        (df["date"] < "2027-01-01")
    ].copy()

    # Remove duplicate records
    duplicates = df.duplicated(
        subset=["date", "service"]
    ).sum()

    print(f"\nDuplicate records found: {duplicates}")

    df = df.drop_duplicates(
        subset=["date", "service"],
        keep="last"
    )

    # Sort records
    df = df.sort_values(
        by=["date", "service"]
    ).reset_index(drop=True)

    print(f"Records after cleaning: {len(df)}")

    return df


# 5. FEATURE ENGINEERING

def create_features(df):

    print("\nCreating analytical columns...")

    # Year
    df["year"] = df["date"].dt.year

    # Month number
    df["month"] = df["date"].dt.month

    # Month name
    df["month_name"] = df["date"].dt.month_name()

    # Day of week
    df["weekday"] = df["date"].dt.day_name()

    # Day number
    df["day"] = df["date"].dt.day

    return df



# 6. DATA QUALITY REPORT

def generate_quality_report(df):

    print("\n========== DATA QUALITY REPORT ==========")

    print(f"Total records: {len(df)}")

    print(f"Date range: {df['date'].min()} to {df['date'].max()}")

    print(f"Total services: {df['service'].nunique()}")

    print("\nRecords by service:")
    print(df["service"].value_counts())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate records:")
    print(df.duplicated(subset=["date", "service"]).sum())

    print("\n==========================================")


# 7. SAVE PROCESSED DATA

def save_processed_data(df):

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    csv_path = PROCESSED_DATA_DIR / (
        f"ktmb_ridership_cleaned_{timestamp}.csv"
    )

    parquet_path = PROCESSED_DATA_DIR / (
        f"ktmb_ridership_cleaned_{timestamp}.parquet"
    )

    # Save CSV
    df.to_csv(csv_path, index=False)

    # Save Parquet
    df.to_parquet(parquet_path, index=False)

    print("\nProcessed data saved:")
    print(f"CSV: {csv_path}")
    print(f"Parquet: {parquet_path}")


# 8. MAIN EXECUTION

def main():

    raw_file = get_latest_raw_file()

    df = load_raw_data(raw_file)

    df = clean_data(df)

    df = create_features(df)

    generate_quality_report(df)

    save_processed_data(df)

    print("\nTransformation completed successfully!")


if __name__ == "__main__":
    main()
