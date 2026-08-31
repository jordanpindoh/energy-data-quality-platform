

"""
Post-Transformation Validation
------------------------------
Valide automatiquement metadata_clean.csv après transformation.
"""

from pathlib import Path

import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_PATH = PROJECT_ROOT / "data" / "raw" / "metadata.csv"

PROCESSED_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "metadata_clean.csv"
)


# ============================================================
# CHARGEMENT
# ============================================================

def load_data():
    raw = pd.read_csv(
        RAW_PATH,
        sep=";",
    )

    processed = pd.read_csv(
        PROCESSED_PATH,
    )

    return raw, processed


# ============================================================
# VALIDATION
# ============================================================

def validate():

    raw, df = load_data()

    checks = []

    # --------------------------------------------------------
    # Nombre de lignes
    # --------------------------------------------------------

    checks.append({
        "check": "Row count preserved",
        "expected": len(raw),
        "actual": len(df),
        "status": "PASS" if len(raw) == len(df) else "FAIL",
    })

    # --------------------------------------------------------
    # Colonnes vides
    # --------------------------------------------------------

    empty_columns = [
        column
        for column in df.columns
        if df[column].isna().all()
    ]

    checks.append({
        "check": "No fully empty columns",
        "expected": 0,
        "actual": len(empty_columns),
        "status": "PASS" if not empty_columns else "FAIL",
    })

    # --------------------------------------------------------
    # IDs
    # --------------------------------------------------------

    missing_ids = df["site_id"].isna().sum()
    duplicate_ids = df["site_id"].duplicated().sum()

    checks.append({
        "check": "Missing site IDs",
        "expected": 0,
        "actual": missing_ids,
        "status": "PASS" if missing_ids == 0 else "FAIL",
    })

    checks.append({
        "check": "Duplicate site IDs",
        "expected": 0,
        "actual": duplicate_ids,
        "status": "PASS" if duplicate_ids == 0 else "FAIL",
    })

    # --------------------------------------------------------
    # Dates
    # --------------------------------------------------------

    begin = pd.to_datetime(
        df["begin_timestamp"],
        errors="coerce",
        utc=True,
    )

    end = pd.to_datetime(
        df["end_timestamp"],
        errors="coerce",
        utc=True,
    )

    invalid_dates = (
        begin.isna()
        | end.isna()
        | (begin >= end)
    ).sum()

    checks.append({
        "check": "Temporal consistency",
        "expected": 0,
        "actual": invalid_dates,
        "status": "PASS" if invalid_dates == 0 else "FAIL",
    })

    # --------------------------------------------------------
    # Coverage
    # --------------------------------------------------------

    invalid_coverage = (
        df["coverage_days"].isna()
        | (df["coverage_days"] <= 0)
    ).sum()

    checks.append({
        "check": "Valid coverage duration",
        "expected": 0,
        "actual": invalid_coverage,
        "status": "PASS" if invalid_coverage == 0 else "FAIL",
    })

    # --------------------------------------------------------
    # Capacity ratio
    # --------------------------------------------------------

    invalid_ratio = (
        df["ac_dc_ratio"].isna()
        | ~df["ac_dc_ratio"].map(
            lambda x: x > 0
        )
    ).sum()

    checks.append({
        "check": "Valid AC/DC ratio",
        "expected": 0,
        "actual": invalid_ratio,
        "status": "PASS" if invalid_ratio == 0 else "FAIL",
    })

    # --------------------------------------------------------
    # ID139
    # --------------------------------------------------------

    id139 = df[df["site_id"] == "ID139"]

    if len(id139) == 1:

        geo_status = id139.iloc[0]["geo_quality_status"]
        quality_status = id139.iloc[0]["data_quality_status"]

        checks.append({
            "check": "ID139 geographic anomaly retained",
            "expected": "MISSING",
            "actual": geo_status,
            "status": (
                "PASS"
                if geo_status == "MISSING"
                else "FAIL"
            ),
        })

        checks.append({
            "check": "ID139 global quality status",
            "expected": "WARNING",
            "actual": quality_status,
            "status": (
                "PASS"
                if quality_status == "WARNING"
                else "FAIL"
            ),
        })

    else:

        checks.append({
            "check": "ID139 retained",
            "expected": 1,
            "actual": len(id139),
            "status": "FAIL",
        })

    return pd.DataFrame(checks)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("POST-TRANSFORMATION DATA VALIDATION")
    print("METADATA")
    print("=" * 80)

    results = validate()

    print("\n")
    print(results.to_string(index=False))

    failures = (
        results["status"] == "FAIL"
    ).sum()

    print("\n" + "=" * 80)

    if failures == 0:
        print("VALIDATION : PASS")
        print("Toutes les validations sont conformes.")
    else:
        print("VALIDATION : FAIL")
        print(f"{failures} contrôle(s) en échec.")

    print("=" * 80)


if __name__ == "__main__":
    main()