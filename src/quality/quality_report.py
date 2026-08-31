

"""
Quality Report
--------------
Génère un rapport d'audit de qualité à partir des résultats
du Quality Engine.
"""

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

QUALITY_REPORT_PATH = (
    PROJECT_ROOT
    / "reports"
    / "metadata_quality_report.csv"
)

AUDIT_REPORT_PATH = (
    PROJECT_ROOT
    / "reports"
    / "metadata_quality_audit.csv"
)


# ============================================================
# POIDS DE CRITICITÉ
# ============================================================

SEVERITY_WEIGHTS = {
    "CRITICAL": 5,
    "HIGH": 3,
    "MEDIUM": 2,
    "LOW": 1,
}


# ============================================================
# CALCUL DU SCORE
# ============================================================

def calculate_quality_score(df: pd.DataFrame) -> float:
    """
    Calcule un score de qualité pondéré.

    Une règle sans échec obtient 100 %.
    Les règles en échec sont pénalisées selon leur criticité.
    """

    weighted_total = 0
    weighted_failure = 0

    for _, row in df.iterrows():

        severity = row["severity"]
        weight = SEVERITY_WEIGHTS.get(severity, 1)

        failure_rate = row["failure_rate_pct"]

        weighted_total += weight
        weighted_failure += weight * failure_rate / 100

    if weighted_total == 0:
        return 100.0

    score = (
        1 - weighted_failure / weighted_total
    ) * 100

    return round(score, 2)


# ============================================================
# STATUT GLOBAL
# ============================================================

def determine_global_status(df: pd.DataFrame) -> str:

    if (df["status"] == "FAIL").any():

        return "FAIL"

    if (df["status"] == "WARNING").any():

        return "WARNING"

    return "PASS"


# ============================================================
# RÉSUMÉ
# ============================================================

def build_summary(df: pd.DataFrame) -> dict:

    score = calculate_quality_score(df)

    status = determine_global_status(df)

    return {
        "run_timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "dataset": "metadata.csv",

        "total_rules": len(df),

        "pass_rules": int(
            (df["status"] == "PASS").sum()
        ),

        "warning_rules": int(
            (df["status"] == "WARNING").sum()
        ),

        "failed_rules": int(
            (df["status"] == "FAIL").sum()
        ),

        "critical_rules": int(
            (df["severity"] == "CRITICAL").sum()
        ),

        "high_rules": int(
            (df["severity"] == "HIGH").sum()
        ),

        "medium_rules": int(
            (df["severity"] == "MEDIUM").sum()
        ),

        "low_rules": int(
            (df["severity"] == "LOW").sum()
        ),

        "quality_score_pct": score,

        "global_status": status,
    }


# ============================================================
# EXPORT
# ============================================================

def export_audit(
    summary: dict,
    df: pd.DataFrame,
) -> None:

    summary_df = pd.DataFrame([summary])

    # On ajoute le résumé avant le détail des règles.
    summary_df.to_csv(
        AUDIT_REPORT_PATH,
        index=False,
        encoding="utf-8",
    )

    print(
        f"\nAudit sauvegardé : {AUDIT_REPORT_PATH}"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("DATA QUALITY AUDIT")
    print("METADATA")
    print("=" * 80)

    # --------------------------------------------------------
    # Chargement
    # --------------------------------------------------------

    df = pd.read_csv(
        QUALITY_REPORT_PATH
    )

    # --------------------------------------------------------
    # Résumé
    # --------------------------------------------------------

    summary = build_summary(df)

    print("\nRUN INFORMATION")
    print("-" * 80)

    print(
        f"Timestamp UTC       : "
        f"{summary['run_timestamp_utc']}"
    )

    print(
        f"Dataset             : "
        f"{summary['dataset']}"
    )

    print(
        f"Nombre de règles    : "
        f"{summary['total_rules']}"
    )

    print("\nQUALITY RESULTS")
    print("-" * 80)

    print(
        f"PASS                : "
        f"{summary['pass_rules']}"
    )

    print(
        f"WARNING             : "
        f"{summary['warning_rules']}"
    )

    print(
        f"FAIL                : "
        f"{summary['failed_rules']}"
    )

    print("\nSEVERITY")
    print("-" * 80)

    print(
        f"CRITICAL            : "
        f"{summary['critical_rules']}"
    )

    print(
        f"HIGH                : "
        f"{summary['high_rules']}"
    )

    print(
        f"MEDIUM              : "
        f"{summary['medium_rules']}"
    )

    print(
        f"LOW                 : "
        f"{summary['low_rules']}"
    )

    print("\nGLOBAL QUALITY")
    print("-" * 80)

    print(
        f"Quality Score       : "
        f"{summary['quality_score_pct']} %"
    )

    print(
        f"Global Status       : "
        f"{summary['global_status']}"
    )

    # --------------------------------------------------------
    # Export
    # --------------------------------------------------------

    export_audit(
        summary,
        df,
    )

    print("\n" + "=" * 80)
    print("QUALITY AUDIT TERMINÉ")
    print("=" * 80)


if __name__ == "__main__":
    main()