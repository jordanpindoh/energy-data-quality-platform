
"""
Quality Results Loader
----------------------
Charge les résultats du Quality Engine dans DuckDB
et historise chaque exécution du pipeline.
"""

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from database.connection import get_connection


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

QUALITY_REPORT_PATH = (
    PROJECT_ROOT
    / "reports"
    / "metadata_quality_report.csv"
)


# ============================================================
# LOAD REPORT
# ============================================================

def load_quality_report() -> pd.DataFrame:
    """Charge le rapport produit par le Quality Engine."""

    return pd.read_csv(
        QUALITY_REPORT_PATH
    )


# ============================================================
# RUN ID
# ============================================================

def generate_run_id() -> str:
    """
    Génère un identifiant unique pour l'exécution.
    """

    return datetime.now(
        timezone.utc
    ).strftime(
        "%Y%m%d_%H%M%S"
    )


# ============================================================
# INSERT RESULTS
# ============================================================

def load_results(
    connection,
    df: pd.DataFrame,
    run_id: str,
) -> None:
    """Insère les résultats dans fact_quality_result."""

    for _, row in df.iterrows():

        connection.execute(
            """
            INSERT INTO fact_quality_result (
                quality_result_id,
                run_id,
                rule_id,
                dataset,
                passed,
                failed,
                total,
                failure_rate_pct,
                status
            )

            SELECT
                COALESCE(
                    MAX(quality_result_id),
                    0
                ) + 1,

                ?,
                ?,
                ?,
                ?,
                ?,
                ?,
                ?,
                ?

            FROM fact_quality_result
            """,
            [
                run_id,
                row["rule_id"],
                "metadata.csv",
                int(row["passed"]),
                int(row["failed"]),
                int(row["total"]),
                float(row["failure_rate_pct"]),
                row["status"],
            ],
        )


# ============================================================
# VALIDATION
# ============================================================

def validate_run(
    connection,
    run_id: str,
) -> None:

    result = connection.execute(
        """
        SELECT
            COUNT(*) AS rule_count,
            SUM(failed) AS total_failures
        FROM fact_quality_result
        WHERE run_id = ?
        """,
        [run_id],
    ).fetchone()

    rule_count = result[0]
    total_failures = result[1]

    print(
        f"Run ID              : {run_id}"
    )

    print(
        f"Rules inserted      : {rule_count}"
    )

    print(
        f"Total failed checks : {total_failures}"
    )

    if rule_count != 14:

        raise ValueError(
            f"Expected 14 rules, got {rule_count}"
        )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("QUALITY RESULTS DATABASE LOADER")
    print("=" * 80)

    df = load_quality_report()

    print(
        f"\nRows in quality report : {len(df)}"
    )

    run_id = generate_run_id()

    connection = get_connection()

    load_results(
        connection,
        df,
        run_id,
    )

    validate_run(
        connection,
        run_id,
    )

    connection.close()

    print("\n" + "=" * 80)
    print("QUALITY RESULTS LOAD : PASS")
    print("=" * 80)


if __name__ == "__main__":
    main() 