
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

REPORT_FILE = (
    PROJECT_ROOT
    / "reports"
    / "metadata_quality_report.csv"
)


def load_report():

    return pd.read_csv(
        REPORT_FILE
    )


def test_quality_report_exists():

    assert REPORT_FILE.exists()


def test_fourteen_rules_are_executed():

    df = load_report()

    assert len(df) == 14


def test_expected_rule_ids():

    df = load_report()

    expected = {
        "DQ001",
        "DQ002",
        "DQ003",
        "DQ004",
        "DQ005",
        "DQ006",
        "DQ007",
        "DQ008",
        "DQ009",
        "DQ010",
        "DQ011",
        "DQ012",
        "DQ013",
        "DQ014",
    }

    assert set(df["rule_id"]) == expected


def test_no_missing_id_failure():

    df = load_report()

    row = df[
        df["rule_id"] == "DQ002"
    ].iloc[0]

    assert row["failed"] == 0

    assert row["status"] == "PASS"


def test_no_duplicate_id_failure():

    df = load_report()

    row = df[
        df["rule_id"] == "DQ003"
    ].iloc[0]

    assert row["failed"] == 0

    assert row["status"] == "PASS"


def test_geographic_warning_exists():

    df = load_report()

    row = df[
        df["rule_id"] == "DQ007"
    ].iloc[0]

    assert row["failed"] == 1

    assert row["status"] == "WARNING"


def test_empty_columns_detected():

    df = load_report()

    row = df[
        df["rule_id"] == "DQ001"
    ].iloc[0]

    assert row["failed"] == 4

    assert row["status"] == "FAIL"