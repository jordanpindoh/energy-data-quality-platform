"""
QUALITY RULES DATABASE LOADER
-----------------------------

Charge les règles Data Quality dans DuckDB.

Le chargement est idempotent :
- règle existante  -> UPDATE
- nouvelle règle   -> INSERT

Aucune suppression n'est effectuée afin de préserver
les références depuis fact_quality_result.
"""

from database.connection import get_connection


# ============================================================
# QUALITY RULES
# ============================================================

QUALITY_RULES = [

    (
        "DQ001",
        "Empty columns",
        "Schema",
        "HIGH",
        "REMOVE_COLUMN",
        "Aucune colonne ne doit être totalement vide.",
    ),

    (
        "DQ002",
        "ID completeness",
        "Completeness",
        "CRITICAL",
        "REJECT_ROW",
        "Chaque installation doit posséder un identifiant.",
    ),

    (
        "DQ003",
        "ID uniqueness",
        "Uniqueness",
        "CRITICAL",
        "REJECT_ROW",
        "Chaque installation doit avoir un identifiant unique.",
    ),

    (
        "DQ004",
        "Duplicate rows",
        "Uniqueness",
        "HIGH",
        "REJECT_ROW",
        "Aucune ligne complètement dupliquée ne doit être présente.",
    ),

    (
        "DQ005",
        "Valid timestamps",
        "Validity",
        "CRITICAL",
        "REJECT_ROW",
        "Les dates begin_ts et end_ts doivent être interprétables.",
    ),

    (
        "DQ006",
        "Temporal consistency",
        "Consistency",
        "CRITICAL",
        "REJECT_ROW",
        "begin_ts doit être antérieur à end_ts.",
    ),

    (
        "DQ007",
        "Geographic completeness",
        "Completeness",
        "MEDIUM",
        "FLAG_ROW",
        "Les coordonnées géographiques doivent être renseignées.",
    ),

    (
        "DQ008",
        "Latitude validity",
        "Validity",
        "HIGH",
        "FLAG_ROW",
        "Les latitudes doivent être comprises entre -90 et 90.",
    ),

    (
        "DQ009",
        "Longitude validity",
        "Validity",
        "HIGH",
        "FLAG_ROW",
        "Les longitudes doivent être comprises entre -180 et 180.",
    ),

    (
        "DQ010",
        "DC capacity positivity",
        "Validity",
        "HIGH",
        "REJECT_ROW",
        "La capacité DC doit être strictement positive.",
    ),

    (
        "DQ011",
        "AC capacity positivity",
        "Validity",
        "HIGH",
        "REJECT_ROW",
        "La capacité AC doit être strictement positive.",
    ),

    (
        "DQ012",
        "Tilt validity",
        "Validity",
        "MEDIUM",
        "FLAG_ROW",
        "L'inclinaison doit être comprise entre 0 et 90 degrés.",
    ),

    (
        "DQ013",
        "Azimuth validity",
        "Validity",
        "MEDIUM",
        "FLAG_ROW",
        "L'azimut doit être compris entre 0 et 360 degrés.",
    ),

    (
        "DQ014",
        "Annual yield positivity",
        "Validity",
        "MEDIUM",
        "FLAG_ROW",
        "Le rendement annuel doit être strictement positif.",
    ),
]


# ============================================================
# UPSERT
# ============================================================

def load_quality_rules(connection):

    for rule in QUALITY_RULES:

        connection.execute(
            """
            INSERT INTO dim_quality_rule (
                rule_id,
                name,
                dimension,
                severity,
                action,
                description
            )

            VALUES (?, ?, ?, ?, ?, ?)

            ON CONFLICT (rule_id)

            DO UPDATE SET

                name = EXCLUDED.name,
                dimension = EXCLUDED.dimension,
                severity = EXCLUDED.severity,
                action = EXCLUDED.action,
                description = EXCLUDED.description;
            """,
            rule,
        )


# ============================================================
# VALIDATION
# ============================================================

def validate_load(connection):

    expected = len(QUALITY_RULES)

    actual = connection.execute(
        """
        SELECT COUNT(*)
        FROM dim_quality_rule;
        """
    ).fetchone()[0]

    print(
        f"Règles attendues : {expected}"
    )

    print(
        f"Règles présentes : {actual}"
    )

    if actual < expected:

        raise RuntimeError(
            "Le nombre de règles présentes "
            "est inférieur au nombre attendu."
        )

    duplicates = connection.execute(
        """
        SELECT rule_id, COUNT(*) AS occurrences

        FROM dim_quality_rule

        GROUP BY rule_id

        HAVING COUNT(*) > 1;
        """
    ).fetchall()

    if duplicates:

        raise RuntimeError(
            f"Règles dupliquées détectées : {duplicates}"
        )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("QUALITY RULES DATABASE LOADER")
    print("=" * 80)

    connection = get_connection()

    load_quality_rules(
        connection
    )

    validate_load(
        connection
    )

    print()
    print("=" * 80)
    print("QUALITY RULES LOAD : PASS")
    print("=" * 80)

    connection.close()


if __name__ == "__main__":
    main()