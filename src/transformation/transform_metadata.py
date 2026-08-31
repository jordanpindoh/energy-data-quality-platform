

"""
Metadata Transformation Pipeline
---------------------------------
Transforme metadata.csv après contrôle qualité.

Principes :
- ne jamais modifier la donnée RAW ;
- supprimer uniquement les colonnes entièrement vides ;
- convertir les timestamps ;
- calculer les indicateurs métier ;
- conserver les anomalies non bloquantes ;
- isoler les lignes non conformes aux règles critiques.
"""

from pathlib import Path

import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_PATH = PROJECT_ROOT / "data" / "raw" / "metadata.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REJECTED_DIR = PROJECT_ROOT / "data" / "rejected"

PROCESSED_PATH = PROCESSED_DIR / "metadata_clean.csv"
REJECTED_PATH = REJECTED_DIR / "metadata_rejected.csv"


PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REJECTED_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# CHARGEMENT
# ============================================================

def load_raw_data() -> pd.DataFrame:
    """Charge la donnée RAW sans la modifier."""

    return pd.read_csv(
        RAW_PATH,
        sep=";",
        encoding="utf-8",
    )


# ============================================================
# NETTOYAGE DU SCHÉMA
# ============================================================

def remove_empty_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Supprime uniquement les colonnes dont 100 % des valeurs
    sont manquantes.
    """

    empty_columns = [
        column
        for column in df.columns
        if df[column].isna().all()
    ]

    if empty_columns:
        print(
            f"[TRANSFORMATION] Colonnes supprimées : "
            f"{empty_columns}"
        )

    return df.drop(columns=empty_columns)


# ============================================================
# STANDARDISATION
# ============================================================

def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Renomme les colonnes selon une convention snake_case."""

    return df.rename(
        columns={
            "ID": "site_id",
            "begin_ts": "begin_timestamp",
            "end_ts": "end_timestamp",
            "estimated_dc_capacity": "dc_capacity_kw",
            "estimated_ac_capacity": "ac_capacity_kw",
        }
    )


# ============================================================
# CONVERSION DES DATES
# ============================================================

def convert_timestamps(df: pd.DataFrame) -> pd.DataFrame:
    """Convertit les timestamps en datetime."""

    df["begin_timestamp"] = pd.to_datetime(
        df["begin_timestamp"],
        errors="coerce",
        utc=True,
    )

    df["end_timestamp"] = pd.to_datetime(
        df["end_timestamp"],
        errors="coerce",
        utc=True,
    )

    return df


# ============================================================
# INDICATEURS TEMPORELS
# ============================================================

def create_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
    """Crée les indicateurs de couverture temporelle."""

    duration = (
        df["end_timestamp"]
        - df["begin_timestamp"]
    )

    df["coverage_hours"] = (
        duration.dt.total_seconds() / 3600
    ).round(2)

    df["coverage_days"] = (
        duration.dt.total_seconds() / 86400
    ).round(2)

    return df


# ============================================================
# INDICATEURS CAPACITÉ
# ============================================================

def create_capacity_features(df: pd.DataFrame) -> pd.DataFrame:
    """Calcule les indicateurs relatifs aux capacités."""

    df["ac_dc_ratio"] = (
        df["ac_capacity_kw"]
        / df["dc_capacity_kw"]
    ).round(4)

    return df


# ============================================================
# QUALITÉ GÉOGRAPHIQUE
# ============================================================

def create_geographic_quality_status(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Attribue un statut de qualité aux coordonnées."""

    geo_columns = [
        "north",
        "south",
        "west",
        "east",
    ]

    missing_geo = df[geo_columns].isna().any(axis=1)

    df["geo_quality_status"] = "VALID"

    df.loc[
        missing_geo,
        "geo_quality_status",
    ] = "MISSING"

    return df


# ============================================================
# VALIDATION CRITIQUE
# ============================================================

def identify_critical_failures(
    df: pd.DataFrame,
) -> pd.Series:
    """
    Identifie les lignes qui violent au moins une règle
    critique de qualité.
    """

    invalid_id = (
        df["site_id"].isna()
        | df["site_id"].duplicated(keep=False)
    )

    invalid_dates = (
        df["begin_timestamp"].isna()
        | df["end_timestamp"].isna()
        | (
            df["begin_timestamp"]
            >= df["end_timestamp"]
        )
    )

    invalid_capacity = (
        df["dc_capacity_kw"].isna()
        | (df["dc_capacity_kw"] <= 0)
        | df["ac_capacity_kw"].isna()
        | (df["ac_capacity_kw"] <= 0)
    )

    return (
        invalid_id
        | invalid_dates
        | invalid_capacity
    )


# ============================================================
# STATUT GLOBAL
# ============================================================

def create_data_quality_status(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Crée le statut global de qualité."""

    critical_failure = identify_critical_failures(df)

    df["data_quality_status"] = "VALID"

    df.loc[
        df["geo_quality_status"] == "MISSING",
        "data_quality_status",
    ] = "WARNING"

    df.loc[
        critical_failure,
        "data_quality_status",
    ] = "REJECTED"

    return df


# ============================================================
# TRANSFORMATION PRINCIPALE
# ============================================================

def transform_metadata(
    df: pd.DataFrame,
) -> pd.DataFrame:

    print("\n[1] Suppression des colonnes entièrement vides")

    df = remove_empty_columns(df)

    print("\n[2] Standardisation des noms de colonnes")

    df = standardize_columns(df)

    print("\n[3] Conversion des timestamps")

    df = convert_timestamps(df)

    print("\n[4] Création des indicateurs temporels")

    df = create_temporal_features(df)

    print("\n[5] Création des indicateurs de capacité")

    df = create_capacity_features(df)

    print("\n[6] Contrôle géographique")

    df = create_geographic_quality_status(df)

    print("\n[7] Calcul du statut global")

    df = create_data_quality_status(df)

    return df


# ============================================================
# ORDRE FINAL DES COLONNES
# ============================================================

def organize_columns(df: pd.DataFrame) -> pd.DataFrame:

    columns = [
        "site_id",
        "begin_timestamp",
        "end_timestamp",
        "coverage_hours",
        "coverage_days",
        "dc_capacity_kw",
        "ac_capacity_kw",
        "ac_dc_ratio",
        "tilt",
        "azimuth",
        "annual_yield",
        "north",
        "south",
        "west",
        "east",
        "geo_quality_status",
        "data_quality_status",
    ]

    return df[columns]


# ============================================================
# EXPORT
# ============================================================

def export_data(df: pd.DataFrame) -> None:

    rejected = df[
        df["data_quality_status"] == "REJECTED"
    ].copy()

    processed = df[
        df["data_quality_status"] != "REJECTED"
    ].copy()

    processed.to_csv(
        PROCESSED_PATH,
        index=False,
        encoding="utf-8",
    )

    rejected.to_csv(
        REJECTED_PATH,
        index=False,
        encoding="utf-8",
    )

    print("\n" + "=" * 80)
    print("EXPORT")
    print("=" * 80)

    print(
        f"Données traitées  : {len(processed)} lignes"
    )

    print(
        f"Données rejetées  : {len(rejected)} lignes"
    )

    print(
        f"\nProcessed : {PROCESSED_PATH}"
    )

    print(
        f"Rejected  : {REJECTED_PATH}"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("ENERGY DATA TRANSFORMATION PIPELINE")
    print("METADATA")
    print("=" * 80)

    print(f"\nSource RAW : {RAW_PATH}")

    df = load_raw_data()

    print(
        f"Nombre de lignes RAW : {len(df)}"
    )

    df = transform_metadata(df)

    df = organize_columns(df)

    export_data(df)

    print("\n" + "=" * 80)
    print("TRANSFORMATION TERMINÉE")
    print("=" * 80)


if __name__ == "__main__":
    main()