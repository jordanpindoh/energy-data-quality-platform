

"""
Metadata Data Quality Engine
----------------------------
Exécute les contrôles de qualité sur metadata.csv
et génère un rapport structuré.
"""

from pathlib import Path

import pandas as pd

from quality.quality_rules import QUALITY_RULES


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "metadata.csv"

REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# CHARGEMENT
# ============================================================

def load_metadata() -> pd.DataFrame:
    """Charge le dataset metadata."""

    return pd.read_csv(
        DATA_PATH,
        sep=";",
        encoding="utf-8",
    )


# ============================================================
# UTILITAIRE
# ============================================================

def build_result(
    rule_id: str,
    passed: int,
    failed: int,
    total: int,
    message: str,
) -> dict:

    failure_rate = (
        failed / total * 100
        if total > 0
        else 0
    )

    if failed == 0:
        status = "PASS"
    else:
        status = "FAIL"

    return {
        "rule_id": rule_id,
        "passed": passed,
        "failed": failed,
        "total": total,
        "failure_rate_pct": round(failure_rate, 2),
        "status": status,
        "message": message,
    }


# ============================================================
# DQ001 — COLONNES VIDES
# ============================================================

def check_empty_columns(df: pd.DataFrame) -> dict:

    empty_columns = [
        column
        for column in df.columns
        if df[column].isna().all()
    ]

    failed = len(empty_columns)
    total = len(df.columns)

    return {
        "rule_id": "DQ001",
        "passed": total - failed,
        "failed": failed,
        "total": total,
        "failure_rate_pct": round(failed / total * 100, 2),
        "status": "FAIL" if failed else "PASS",
        "message": (
            f"{failed} colonne(s) entièrement vide(s): "
            f"{empty_columns}"
        ),
    }


# ============================================================
# DQ002 — ID COMPLETENESS
# ============================================================

def check_id_completeness(df: pd.DataFrame) -> dict:

    missing = df["ID"].isna().sum()
    total = len(df)

    return build_result(
        "DQ002",
        total - missing,
        missing,
        total,
        f"{missing} ID manquant(s).",
    )


# ============================================================
# DQ003 — ID UNIQUENESS
# ============================================================

def check_id_uniqueness(df: pd.DataFrame) -> dict:

    duplicated_ids = df["ID"].duplicated().sum()
    total = len(df)

    return build_result(
        "DQ003",
        total - duplicated_ids,
        duplicated_ids,
        total,
        f"{duplicated_ids} ID dupliqué(s).",
    )


# ============================================================
# DQ004 — DUPLICATE ROWS
# ============================================================

def check_duplicate_rows(df: pd.DataFrame) -> dict:

    duplicates = df.duplicated().sum()
    total = len(df)

    return build_result(
        "DQ004",
        total - duplicates,
        duplicates,
        total,
        f"{duplicates} ligne(s) dupliquée(s).",
    )


# ============================================================
# DQ005 — VALID TIMESTAMPS
# ============================================================

def check_valid_timestamps(df: pd.DataFrame) -> dict:

    begin = pd.to_datetime(
        df["begin_ts"],
        errors="coerce",
    )

    end = pd.to_datetime(
        df["end_ts"],
        errors="coerce",
    )

    invalid = (begin.isna() | end.isna()).sum()

    total = len(df)

    return build_result(
        "DQ005",
        total - invalid,
        invalid,
        total,
        f"{invalid} ligne(s) avec timestamp invalide.",
    )


# ============================================================
# DQ006 — TEMPORAL CONSISTENCY
# ============================================================

def check_temporal_consistency(df: pd.DataFrame) -> dict:

    begin = pd.to_datetime(
        df["begin_ts"],
        errors="coerce",
    )

    end = pd.to_datetime(
        df["end_ts"],
        errors="coerce",
    )

    invalid = (
        begin.isna()
        | end.isna()
        | (begin >= end)
    ).sum()

    total = len(df)

    return build_result(
        "DQ006",
        total - invalid,
        invalid,
        total,
        f"{invalid} période(s) temporelle(s) incohérente(s).",
    )


# ============================================================
# DQ007 — GEO COMPLETENESS
# ============================================================

def check_geographic_completeness(df: pd.DataFrame) -> dict:

    geo_columns = [
        "north",
        "south",
        "west",
        "east",
    ]

    missing = df[geo_columns].isna().any(axis=1)

    failed = missing.sum()
    total = len(df)

    return {
        "rule_id": "DQ007",
        "passed": total - failed,
        "failed": failed,
        "total": total,
        "failure_rate_pct": round(failed / total * 100, 2),
        "status": "WARNING" if failed else "PASS",
        "message": (
            f"{failed} installation(s) avec coordonnées "
            "géographiques incomplètes."
        ),
    }


# ============================================================
# DQ008 — LATITUDE
# ============================================================

def check_latitude(df: pd.DataFrame) -> dict:

    columns = ["north", "south"]

    invalid = (
        df[columns]
        .notna()
        .any(axis=1)
        & ~df[columns].apply(
            lambda row: row.dropna().between(-90, 90).all(),
            axis=1,
        )
    )

    failed = invalid.sum()
    total = len(df)

    return build_result(
        "DQ008",
        total - failed,
        failed,
        total,
        f"{failed} installation(s) avec latitude invalide.",
    )


# ============================================================
# DQ009 — LONGITUDE
# ============================================================

def check_longitude(df: pd.DataFrame) -> dict:

    columns = ["west", "east"]

    invalid = (
        df[columns]
        .notna()
        .any(axis=1)
        & ~df[columns].apply(
            lambda row: row.dropna().between(-180, 180).all(),
            axis=1,
        )
    )

    failed = invalid.sum()
    total = len(df)

    return build_result(
        "DQ009",
        total - failed,
        failed,
        total,
        f"{failed} installation(s) avec longitude invalide.",
    )


# ============================================================
# DQ010 — DC CAPACITY
# ============================================================

def check_dc_capacity(df: pd.DataFrame) -> dict:

    invalid = (
        df["estimated_dc_capacity"].isna()
        | (df["estimated_dc_capacity"] <= 0)
    )

    failed = invalid.sum()
    total = len(df)

    return build_result(
        "DQ010",
        total - failed,
        failed,
        total,
        f"{failed} capacité(s) DC invalide(s).",
    )


# ============================================================
# DQ011 — AC CAPACITY
# ============================================================

def check_ac_capacity(df: pd.DataFrame) -> dict:

    invalid = (
        df["estimated_ac_capacity"].isna()
        | (df["estimated_ac_capacity"] <= 0)
    )

    failed = invalid.sum()
    total = len(df)

    return build_result(
        "DQ011",
        total - failed,
        failed,
        total,
        f"{failed} capacité(s) AC invalide(s).",
    )


# ============================================================
# DQ012 — TILT
# ============================================================

def check_tilt(df: pd.DataFrame) -> dict:

    invalid = (
        df["tilt"].isna()
        | ~df["tilt"].between(0, 90)
    )

    failed = invalid.sum()
    total = len(df)

    return build_result(
        "DQ012",
        total - failed,
        failed,
        total,
        f"{failed} inclinaison(s) invalide(s).",
    )


# ============================================================
# DQ013 — AZIMUTH
# ============================================================

def check_azimuth(df: pd.DataFrame) -> dict:

    invalid = (
        df["azimuth"].isna()
        | ~df["azimuth"].between(0, 360)
    )

    failed = invalid.sum()
    total = len(df)

    return build_result(
        "DQ013",
        total - failed,
        failed,
        total,
        f"{failed} azimut(s) invalide(s).",
    )


# ============================================================
# DQ014 — ANNUAL YIELD
# ============================================================

def check_annual_yield(df: pd.DataFrame) -> dict:

    invalid = (
        df["annual_yield"].isna()
        | (df["annual_yield"] <= 0)
    )

    failed = invalid.sum()
    total = len(df)

    return build_result(
        "DQ014",
        total - failed,
        failed,
        total,
        f"{failed} rendement(s) annuel(s) invalide(s).",
    )


# ============================================================
# QUALITY ENGINE
# ============================================================

def run_quality_checks(df: pd.DataFrame) -> pd.DataFrame:

    checks = [
        check_empty_columns(df),
        check_id_completeness(df),
        check_id_uniqueness(df),
        check_duplicate_rows(df),
        check_valid_timestamps(df),
        check_temporal_consistency(df),
        check_geographic_completeness(df),
        check_latitude(df),
        check_longitude(df),
        check_dc_capacity(df),
        check_ac_capacity(df),
        check_tilt(df),
        check_azimuth(df),
        check_annual_yield(df),
    ]

    results = pd.DataFrame(checks)

    metadata = {
        rule.rule_id: rule
        for rule in QUALITY_RULES
    }

    results["name"] = results["rule_id"].map(
        lambda rule_id: metadata[rule_id].name
    )

    results["dimension"] = results["rule_id"].map(
        lambda rule_id: metadata[rule_id].dimension
    )

    results["severity"] = results["rule_id"].map(
        lambda rule_id: metadata[rule_id].severity
    )

    results["action"] = results["rule_id"].map(
        lambda rule_id: metadata[rule_id].action
    )

    return results[
        [
            "rule_id",
            "name",
            "dimension",
            "severity",
            "action",
            "passed",
            "failed",
            "total",
            "failure_rate_pct",
            "status",
            "message",
        ]
    ]


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("ENERGY DATA QUALITY ENGINE")
    print("METADATA QUALITY ASSESSMENT")
    print("=" * 80)

    df = load_metadata()

    results = run_quality_checks(df)

    print("\n")
    print(results.to_string(index=False))

    # --------------------------------------------------------
    # EXPORT
    # --------------------------------------------------------

    output_path = REPORT_DIR / "metadata_quality_report.csv"

    results.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    print("\n" + "=" * 80)
    print(f"Rapport sauvegardé : {output_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()