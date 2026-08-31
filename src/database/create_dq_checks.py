

"""
SQL Data Quality Checks
-----------------------
Création des contrôles Data Quality métier dans DuckDB.
"""

from pathlib import Path

from database.connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SQL_PATH = (
    PROJECT_ROOT
    / "sql"
    / "04_data_quality_checks.sql"
)


def main():

    print("=" * 80)
    print("SQL DATA QUALITY CHECKS")
    print("=" * 80)

    connection = get_connection()

    sql = SQL_PATH.read_text(
        encoding="utf-8"
    )

    connection.execute(sql)

    views = connection.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'main'
          AND table_type = 'VIEW'
          AND table_name LIKE 'vw_dq_%'
        ORDER BY table_name;
        """
    ).fetchall()

    print("\nDQ views created:")

    for view in views:
        print(f"- {view[0]}")

    connection.close()

    print("\n" + "=" * 80)
    print("SQL DATA QUALITY CHECKS : PASS")
    print("=" * 80)


if __name__ == "__main__":
    main()