import os
import sqlite3
from datetime import datetime
import pandas as pd

RAW_FILE = "data/transactions.csv"
DB_FILE = "database/transactions.db"

def create_folders():
    os.makedirs("data", exist_ok=True)
    os.makedirs("database", exist_ok=True)

def create_sample_data():
    data = {
        "transaction_id": ["T101", "T102", "T103", "T104", "T105"],
        "date": [
            "2026-05-10",
            "10-05-2026",
            "2026/05/11",
            "2026-05-11",
            None
        ],
        "amount": [
            "5000.50",
            "2400",
            "invalid",
            "12500.75",
            "3000"
        ],
        "status": [
            " Success ",
            "pending",
            "success",
            "Failed",
            "Success"
        ]
    }

    df = pd.DataFrame(data)
    df.to_csv(RAW_FILE, index=False)
    print("Sample transaction data created")

def process_data():
    if not os.path.exists(RAW_FILE):
        print("File not found")
        return None
    df = pd.read_csv(RAW_FILE)
    # clean date column
    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    # clean amount column
    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    # clean status values
    df["status"] = (
        df["status"]
        .str.strip()
        .str.lower()
    )

    # remove invalid rows
    before_rows = len(df)
    df = df.dropna(
        subset=["date", "amount"]
    )

    removed_rows = before_rows - len(df)
    print(f"Removed {removed_rows} invalid rows")
    # add processing timestamp
    df["processed_time"] = datetime.now()
    return df

def save_to_database(df):
    conn = sqlite3.connect(DB_FILE)
    df.to_sql(
        "transactions",
        conn,
        if_exists="replace",
        index=False
    )

    conn.close()
    print("Data stored in SQLite database")

def generate_report(df):
    print("\nTransaction Summary\n")
    print(df)
    print("\nTransaction Count By Status\n")
    status_report = (
        df.groupby("status")["transaction_id"]
        .count()
    )

    print(status_report)
    print("\nTotal Amount By Status\n")
    amount_report = (
        df.groupby("status")["amount"]
        .sum()
    )

    print(amount_report)

def main():
    create_folders()
    create_sample_data()
    cleaned_data = process_data()
    if cleaned_data is not None:
        generate_report(cleaned_data)
        save_to_database(cleaned_data)
main()