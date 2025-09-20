import json
import requests
import os
import random
import time
import glob
import pandas as pd
from datetime import datetime
from typing import Optional, Annotated
from pydantic import BaseModel

# 🔧 Set local data folder (adjust if needed)
DATA_DIR = os.path.join(os.path.dirname(`__file__`), "data")


class HourlyIntervalUsage(BaseModel):
    start_ts: datetime
    end_ts: datetime
    usage_kwh: float
    cost: float


class UsageBill(BaseModel):
    start_date: datetime
    end_date: datetime
    total_usage_kwh: float
    cost: float


def get_interval_df():
    """
    Load all interval usage CSVs (pattern: 202*.csv) from the data folder.
    Returns a combined pandas DataFrame.
    """
    csv_files = glob.glob(os.path.join(DATA_DIR, "202*.csv"))

    if not csv_files:
        raise FileNotFoundError("No interval CSV files found in data/ folder")

    dfs = [pd.read_csv(file, sep=",") for file in csv_files]
    combined_df = pd.concat(dfs, ignore_index=True)

    # Clean numeric fields
    combined_df["USAGE (kWh)"] = (
        combined_df["USAGE (kWh)"].astype(str).str.replace(",", "").astype(float)
    )
    combined_df["COST"] = (
        combined_df["COST"].astype(str).str.replace("$", "").astype(float)
    )

    # Parse datetime columns
    combined_df["START DATETIME"] = pd.to_datetime(
        combined_df["DATE"] + " " + combined_df["START TIME"],
        format="%m/%d/%y %H:%M",
        errors="coerce",
    )
    combined_df["END DATETIME"] = pd.to_datetime(
        combined_df["DATE"] + " " + combined_df["END TIME"],
        format="%m/%d/%y %H:%M",
        errors="coerce",
    )

    return combined_df


def get_bill_df():
    """
    Load billing summary CSV (billing_data.csv) from the data folder.
    """
    file_path = os.path.join(DATA_DIR, "billing_data.csv")
    if not os.path.exists(file_path):
        raise FileNotFoundError("billing_data.csv not found in data/ folder")

    df = pd.read_csv(file_path, sep=",")
    df["START DATE"] = pd.to_datetime(df["START DATE"], format="%m/%d/%y", errors="coerce")
    df["END DATE"] = pd.to_datetime(df["END DATE"], format="%m/%d/%y", errors="coerce")
    df["USAGE (kWh)"] = df["USAGE (kWh)"].astype(str).str.replace(",", "").astype(float)
    df["COST"] = df["COST"].astype(str).str.replace("$", "").astype(float)

    return df


def get_usage_and_cost_from_kwh(start_date: datetime, end_date: datetime):
    """
    Compute total usage (kWh) and cost between two datetime ranges
    using interval data.
    """
    df = get_interval_df()

    # Keep only rows within the range
    mask = (df["END DATETIME"] >= start_date) & (df["START DATETIME"] <= end_date)
    filtered = df.loc[mask]

    total_usage = filtered["USAGE (kWh)"].sum()
    total_cost = filtered["COST"].sum()

    return total_usage, total_cost


def get_bill_total(start_date: datetime, end_date: datetime):
    """
    Compute total bill cost from billing_data.csv between two dates.
    """
    df = get_bill_df()
    mask = (df["END DATE"] >= start_date) & (df["END DATE"] <= end_date)
    filtered = df.loc[mask]

    cost = filtered["COST"].sum()
    return float(cost)


def get_billing_summary():
    """
    Return a human-readable summary of billing data.
    """
    df = get_bill_df()
    selected_columns = df[["START DATE", "END DATE", "USAGE (kWh)", "COST"]].copy()

    # Convert datetime columns to just dates
    selected_columns["START DATE"] = selected_columns["START DATE"].dt.date
    selected_columns["END DATE"] = selected_columns["END DATE"].dt.date

    summary = []
    for x in selected_columns.values.tolist():
        summary.append(
            f"Between the dates {x[0]} - {x[1]}, usage was {x[2]} kWh, total cost ${x[3]}"
        )

    return summary
