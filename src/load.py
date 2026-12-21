
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

# 1. Database credentials
DB_USER = "ktmb_user"
DB_PASSWORD = "ktmb_dev_password"
DB_HOST = "localhost"
DB_PORT = "5438"
DB_NAME = "ktmb_ridership"

# 2. Create database connection
DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL)

# 3. Load your cleaned DataFrame
PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
processed_files = list(
    PROCESSED_DATA_DIR.glob("ktmb_ridership_cleaned_*.csv")
)

if not processed_files:
    raise FileNotFoundError(
        f"No processed CSV files found in {PROCESSED_DATA_DIR}. "
        "Run src/transform.py first."
    )

csv_file = max(processed_files, key=lambda file: file.stat().st_mtime)
print(f"Reading processed file: {csv_file}")
df = pd.read_csv(csv_file)

# 4. Check data before loading
print("Data preview:")
print(df.head())

print("\nData types:")
print(df.dtypes)

# 5. Load into PostgreSQL
df.to_sql(
    name="ktmb_ridership",
    con=engine,
    if_exists="append",
    index=False
)

print("\nData successfully loaded into PostgreSQL!")

# 6. Verify the number of records
with engine.connect() as connection:
    result = connection.execute(
        text("SELECT COUNT(*) FROM ktmb_ridership")
    )
    print("Total records:", result.scalar())

engine.dispose()
