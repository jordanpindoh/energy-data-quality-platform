
"""
SQL Views Initialization
------------------------
Création des vues analytiques Data Quality.
"""

from pathlib import Path

from database.connection import get_connection


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SQL_PATH = (
    PROJECT_ROOT
    / "sql"
    / "02_quality_views.sql"
)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("QUALITY VIEWS INITIALIZATION")
    print("=" * 80)

    connection = get_connection()

    sql = SQL_PATH.read_text(
        encoding="utf-8"
    )

    connection.execute(sql)

    print("\nViews created:")

    views = connection.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'main'
        AND table_type = 'VIEW'
        ORDER BY table_name;
        """
    ).fetchall()

    for view in views:
        print(f"- {view[0]}")

    connection.close()

    print("\n" + "=" * 80)
    print("QUALITY VIEWS : PASS")
    print("=" * 80)


if __name__ == "__main__":
    main()