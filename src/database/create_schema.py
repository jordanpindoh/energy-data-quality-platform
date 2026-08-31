
"""
Database Schema Initialization
------------------------------
Création du schéma DuckDB du projet.
"""

from pathlib import Path

from database.connection import get_connection


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SCHEMA_PATH = PROJECT_ROOT / "sql" / "01_schema.sql"


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("DATABASE SCHEMA INITIALIZATION")
    print("=" * 80)

    connection = get_connection()

    sql = SCHEMA_PATH.read_text(
        encoding="utf-8"
    )

    connection.execute(sql)

    print("\nSchema created successfully.")

    # --------------------------------------------------------
    # Vérification
    # --------------------------------------------------------

    tables = connection.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'main'
        ORDER BY table_name;
        """
    ).fetchall()

    print("\nTables:")
    print("-" * 80)

    for table in tables:
        print(f"- {table[0]}")

    connection.close()

    print("\n" + "=" * 80)
    print("SCHEMA INITIALIZATION : PASS")
    print("=" * 80)


if __name__ == "__main__":
    main()
