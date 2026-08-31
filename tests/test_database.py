
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_FILE = (
    PROJECT_ROOT
    / "data"
    / "database"
    / "energy_quality.duckdb"
)


def get_connection():

    return duckdb.connect(
        str(DATABASE_FILE)
    )


def test_database_exists():

    assert DATABASE_FILE.exists()


def test_dim_site_contains_175_sites():

    con = get_connection()

    result = con.execute(
        """
        SELECT COUNT(*)
        FROM dim_site
        """
    ).fetchone()[0]

    con.close()

    assert result == 175


def test_quality_rules_contains_14_rules():

    con = get_connection()

    result = con.execute(
        """
        SELECT COUNT(*)
        FROM dim_quality_rule
        """
    ).fetchone()[0]

    con.close()

    assert result == 14


def test_quality_result_contains_14_checks():

    con = get_connection()

    result = con.execute(
        """
        SELECT COUNT(*)
        FROM fact_quality_result
        """
    ).fetchone()[0]

    con.close()

    assert result >= 14


def test_id139_quality_status():

    con = get_connection()

    result = con.execute(
        """
        SELECT
            geo_quality_status,
            data_quality_status

        FROM dim_site

        WHERE site_id = 'ID139'
        """
    ).fetchone()

    con.close()

    assert result == (
        "MISSING",
        "WARNING",
    )


def test_quality_summary_view_exists():

    con = get_connection()

    result = con.execute(
        """
        SELECT COUNT(*)
        FROM vw_quality_summary
        """
    ).fetchone()[0]

    con.close()

    assert result >= 1


def test_portfolio_overview_view_exists():

    con = get_connection()

    result = con.execute(
        """
        SELECT COUNT(*)
        FROM vw_portfolio_overview
        """
    ).fetchone()[0]

    con.close()

    assert result == 1


def test_quality_kpi_view_exists():

    con = get_connection()

    result = con.execute(
        """
        SELECT COUNT(*)
        FROM vw_quality_kpi
        """
    ).fetchone()[0]

    con.close()

    assert result == 1