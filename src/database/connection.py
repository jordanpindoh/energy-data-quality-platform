

"""
Database Connection
-------------------
Gestion centralisée de la connexion DuckDB.
"""

from pathlib import Path

import duckdb


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_DIR = PROJECT_ROOT / "data" / "database"

DATABASE_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

DATABASE_PATH = DATABASE_DIR / "energy_quality.duckdb"


# ============================================================
# CONNECTION
# ============================================================

def get_connection():
    """Retourne une connexion à la base DuckDB."""

    return duckdb.connect(
        str(DATABASE_PATH)
    )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    connection = get_connection()

    print("=" * 70)
    print("DUCKDB CONNECTION")
    print("=" * 70)

    print(f"Database : {DATABASE_PATH}")

    result = connection.execute(
        "SELECT version();"
    ).fetchone()

    print(f"Version  : {result[0]}")

    connection.close()

    print("\nConnection test : PASS")