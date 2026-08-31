

"""
SQL Runner
----------
Exécute les requêtes SQL du projet sur DuckDB.
"""

from pathlib import Path

from database.connection import get_connection


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SQL_DIR = PROJECT_ROOT / "sql"


# ============================================================
# SQL EXECUTION
# ============================================================

def execute_sql_file(
    connection,
    sql_file: Path,
) -> None:
    """Exécute un fichier SQL."""

    print(f"\nExecuting : {sql_file.name}")

    sql = sql_file.read_text(
        encoding="utf-8"
    )

    connection.execute(sql)

    print("Status    : PASS")


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("SQL EXECUTION ENGINE")
    print("=" * 80)

    connection = get_connection()

    sql_files = sorted(
        SQL_DIR.glob("*.sql")
    )

    print(
        f"\nSQL files found : {len(sql_files)}"
    )

    for sql_file in sql_files:

        execute_sql_file(
            connection,
            sql_file,
        )

    connection.close()

    print("\n" + "=" * 80)
    print("SQL EXECUTION : PASS")
    print("=" * 80)


if __name__ == "__main__":
    main()