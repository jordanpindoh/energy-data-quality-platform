"""
Metadata Loader
---------------
Charge metadata_clean.csv dans la table dim_site de DuckDB.
"""

from pathlib import Path

import pandas as pd

from database.connection import get_connection


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "metadata_clean.csv"
)


# ============================================================
# LOAD CSV
# ============================================================

def load_processed_metadata() -> pd.DataFrame:
    """Charge le fichier nettoyé."""

    return pd.read_csv(
        PROCESSED_PATH,
        parse_dates=[
            "begin_timestamp",
            "end_timestamp",
        ],
    )


# ============================================================
# LOAD DATABASE
# ============================================================

def load_to_database(
    connection,
    df: pd.DataFrame,
) -> None:
    """Charge les données dans dim_site."""

    # On vide la table avant le chargement.
    # Cela rend le script rejouable.
    connection.execute(
        "DELETE FROM dim_site"
    )

    # Rend le DataFrame accessible depuis DuckDB.
    connection.register(
        "metadata_clean_df",
        df,
    )

    connection.execute(
        """
        INSERT INTO dim_site (
            site_id,
            begin_timestamp,
            end_timestamp,
            coverage_hours,
            coverage_days,
            dc_capacity_kw,
            ac_capacity_kw,
            ac_dc_ratio,
            tilt,
            azimuth,
            annual_yield,
            north,
            south,
            west,
            east,
            geo_quality_status,
            data_quality_status
        )

        SELECT
            site_id,
            begin_timestamp,
            end_timestamp,
            coverage_hours,
            coverage_days,
            dc_capacity_kw,
            ac_capacity_kw,
            ac_dc_ratio,
            tilt,
            azimuth,
            annual_yield,
            north,
            south,
            west,
            east,
            geo_quality_status,
            data_quality_status

        FROM metadata_clean_df
        """
    )


# ============================================================
# VALIDATION
# ============================================================

def validate_load(connection) -> None:
    """Vérifie le chargement."""

    count = connection.execute(
        """
        SELECT COUNT(*)
        FROM dim_site
        """
    ).fetchone()[0]

    print(
        f"Nombre de lignes dans dim_site : {count}"
    )

    if count != 175:
        raise ValueError(
            f"Expected 175 rows, got {count}"
        )

    duplicate_count = connection.execute(
        """
        SELECT COUNT(*) - COUNT(DISTINCT site_id)
        FROM dim_site
        """
    ).fetchone()[0]

    print(
        f"Nombre de doublons site_id : "
        f"{duplicate_count}"
    )

    if duplicate_count != 0:
        raise ValueError(
            "Duplicate site_id detected."
        )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("METADATA DATABASE LOADER")
    print("=" * 80)

    print(
        f"\nSource : {PROCESSED_PATH}"
    )

    df = load_processed_metadata()

    print(
        f"Rows loaded from CSV : {len(df)}"
    )

    connection = get_connection()

    load_to_database(
        connection,
        df,
    )

    validate_load(
        connection
    )

    print("\n" + "=" * 80)
    print("DATABASE LOAD : PASS")
    print("=" * 80)

    connection.close()


if __name__ == "__main__":
    main()