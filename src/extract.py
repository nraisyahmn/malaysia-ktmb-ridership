
import requests
import json
import pprint

from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_URL = "https://api.data.gov.my/data-catalogue"

PARAMS = {
    "id": "ridership_ktmb_daily",
    "date_start": "2025-01-01@date",
    "date_end": "2026-12-31@date",
    "limit": 10000
}


# ==========================================
# 2. PROJECT DIRECTORY
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 3. EXTRACT DATA
# ==========================================

def extract_data():

    print("Starting KTMB ridership extraction...")
    print("Date range: 2025-01-01 to 2026-12-31")

    response = requests.get(
        url=BASE_URL,
        params=PARAMS,
        timeout=60
    )

    response.raise_for_status()

    response_json = response.json()

    if not isinstance(response_json, list):
        raise ValueError("Unexpected API response format.")

    if not response_json:
        raise ValueError("No records returned.")

    print(f"Successfully extracted {len(response_json)} records.")

    return response_json


# ==========================================
# 4. SAVE RAW DATA
# ==========================================

def save_raw_data(data):

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = f"ktmb_ridership_2025_2026_{timestamp}.json"

    file_path = RAW_DATA_DIR / filename

    with open(file_path, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Raw data saved to: {file_path}")

    return file_path


# ==========================================
# 5. MAIN EXECUTION
# ==========================================

def main():

    data = extract_data()

    save_raw_data(data)

    print("\nExtracted data preview:")

    pprint.pprint(data[:5])

    print("\nExtraction completed successfully!")


if __name__ == "__main__":
    main()
