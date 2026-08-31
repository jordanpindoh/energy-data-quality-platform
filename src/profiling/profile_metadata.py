

from pathlib import Path
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "metadata.csv"


# ============================================================
# CHARGEMENT DES DONNÉES
# ============================================================

print("=" * 70)
print("ENERGY DATA QUALITY PIPELINE")
print("DATA PROFILING - METADATA")
print("=" * 70)

print(f"\nSource : {DATA_PATH}")

df = pd.read_csv(
    DATA_PATH,
    sep=";",
    encoding="utf-8"
)


# ============================================================
# DIMENSIONS
# ============================================================

print("\n[1] DIMENSIONS")
print("-" * 70)

print(f"Nombre de lignes   : {df.shape[0]}")
print(f"Nombre de colonnes : {df.shape[1]}")


# ============================================================
# COLONNES
# ============================================================

print("\n[2] COLONNES")
print("-" * 70)

for column in df.columns:
    print(f"- {column}")


# ============================================================
# TYPES DE DONNÉES
# ============================================================

print("\n[3] TYPES DE DONNÉES")
print("-" * 70)

print(df.dtypes)


# ============================================================
# VALEURS MANQUANTES
# ============================================================

print("\n[4] VALEURS MANQUANTES")
print("-" * 70)

missing = pd.DataFrame({
    "missing_count": df.isna().sum(),
    "missing_percentage": df.isna().mean() * 100
})

print(
    missing
    .sort_values("missing_count", ascending=False)
    .to_string()
)


# ============================================================
# DOUBLONS
# ============================================================

print("\n[5] DOUBLONS")
print("-" * 70)

duplicate_count = df.duplicated().sum()

print(f"Nombre de lignes dupliquées : {duplicate_count}")


# ============================================================
# IDENTIFIANTS
# ============================================================

print("\n[6] IDENTIFIANTS")
print("-" * 70)

if "ID" in df.columns:
    print(f"Nombre d'IDs uniques    : {df['ID'].nunique()}")
    print(f"Nombre d'IDs manquants  : {df['ID'].isna().sum()}")


# ============================================================
# STATISTIQUES NUMÉRIQUES
# ============================================================

print("\n[7] STATISTIQUES NUMÉRIQUES")
print("-" * 70)

print(
    df.describe(include="number")
    .transpose()
    .to_string()
)


# ============================================================
# APERÇU
# ============================================================

print("\n[8] APERÇU DES DONNÉES")
print("-" * 70)

print(df.head().to_string())


# ============================================================
# FIN
# ============================================================

print("\n" + "=" * 70)
print("PROFILING TERMINÉ")
print("=" * 70)