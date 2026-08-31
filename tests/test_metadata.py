
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROCESSED_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "metadata_clean.csv"
)


def load_metadata():
    return pd.read_csv(PROCESSED_FILE)


def test_processed_file_exists():
    assert PROCESSED_FILE.exists()


def test_row_count_preserved():
    df = load_metadata()

    assert len(df) == 175


def test_site_ids_are_complete():
    df = load_metadata()

    assert df["site_id"].notna().all()


def test_site_ids_are_unique():
    df = load_metadata()

    assert df["site_id"].is_unique


def test_required_columns_exist():

    df = load_metadata()

    required_columns = {
       "site_id",
    "begin_timestamp",
    "end_timestamp",
    "dc_capacity_kw",
    "ac_capacity_kw",
    "annual_yield",
    "ac_dc_ratio",
    "coverage_days",
    "geo_quality_status",
    "data_quality_status",
    }

    assert required_columns.issubset(
        set(df.columns)
    )


def test_capacities_are_positive():

    df = load_metadata()

    assert (
        df["dc_capacity_kw"] > 0
    ).all()

    assert (
        df["ac_capacity_kw"] > 0
    ).all()


def test_temporal_consistency():

    df = load_metadata()

    begin = pd.to_datetime(
       df["begin_timestamp"],
        utc=True,
    )

    end = pd.to_datetime(
       df["end_timestamp"],
        utc=True,
    )

    assert (
        begin < end
    ).all()


def test_ac_dc_ratio_is_valid():

    df = load_metadata()

    assert (
        df["ac_dc_ratio"] > 0
    ).all()


def test_id139_warning_is_preserved():

    df = load_metadata()

    row = df[
        df["site_id"] == "ID139"
    ]

    assert len(row) == 1

    assert (
        row.iloc[0]["geo_quality_status"]
        == "MISSING"
    )

    assert (
        row.iloc[0]["data_quality_status"]
        == "WARNING"
    )