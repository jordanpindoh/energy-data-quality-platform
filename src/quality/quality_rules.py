

"""
Data Quality Rules
------------------
Centralisation des règles de qualité appliquées
au dataset metadata des installations photovoltaïques.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class QualityRule:
    """Définit une règle de qualité des données."""

    rule_id: str
    name: str
    dimension: str
    severity: str
    description: str
    action: str


QUALITY_RULES = [

    QualityRule(
        rule_id="DQ001",
        name="Empty columns",
        dimension="Schema",
        severity="HIGH",
        description="Aucune colonne ne doit être totalement vide.",
        action="REMOVE_COLUMN",
    ),

    QualityRule(
        rule_id="DQ002",
        name="ID completeness",
        dimension="Completeness",
        severity="CRITICAL",
        description="Chaque installation doit posséder un identifiant.",
        action="REJECT_ROW",
    ),

    QualityRule(
        rule_id="DQ003",
        name="ID uniqueness",
        dimension="Uniqueness",
        severity="CRITICAL",
        description="Chaque installation doit avoir un identifiant unique.",
        action="REJECT_ROW",
    ),

    QualityRule(
        rule_id="DQ004",
        name="Duplicate rows",
        dimension="Uniqueness",
        severity="HIGH",
        description="Aucune ligne complètement dupliquée ne doit être présente.",
        action="REJECT_ROW",
    ),

    QualityRule(
        rule_id="DQ005",
        name="Valid timestamps",
        dimension="Validity",
        severity="CRITICAL",
        description="Les dates begin_ts et end_ts doivent être interprétables.",
        action="REJECT_ROW",
    ),

    QualityRule(
        rule_id="DQ006",
        name="Temporal consistency",
        dimension="Consistency",
        severity="CRITICAL",
        description="begin_ts doit être antérieur à end_ts.",
        action="REJECT_ROW",
    ),

    QualityRule(
        rule_id="DQ007",
        name="Geographic completeness",
        dimension="Completeness",
        severity="MEDIUM",
        description="Les coordonnées géographiques doivent être renseignées.",
        action="FLAG_ROW",
    ),

    QualityRule(
        rule_id="DQ008",
        name="Latitude validity",
        dimension="Validity",
        severity="HIGH",
        description="Les latitudes doivent être comprises entre -90 et 90.",
        action="FLAG_ROW",
    ),

    QualityRule(
        rule_id="DQ009",
        name="Longitude validity",
        dimension="Validity",
        severity="HIGH",
        description="Les longitudes doivent être comprises entre -180 et 180.",
        action="FLAG_ROW",
    ),

    QualityRule(
        rule_id="DQ010",
        name="DC capacity positivity",
        dimension="Validity",
        severity="HIGH",
        description="La capacité DC doit être strictement positive.",
        action="REJECT_ROW",
    ),

    QualityRule(
        rule_id="DQ011",
        name="AC capacity positivity",
        dimension="Validity",
        severity="HIGH",
        description="La capacité AC doit être strictement positive.",
        action="REJECT_ROW",
    ),

    QualityRule(
        rule_id="DQ012",
        name="Tilt validity",
        dimension="Validity",
        severity="MEDIUM",
        description="L'inclinaison doit être comprise entre 0 et 90 degrés.",
        action="FLAG_ROW",
    ),

    QualityRule(
        rule_id="DQ013",
        name="Azimuth validity",
        dimension="Validity",
        severity="MEDIUM",
        description="L'azimut doit être compris entre 0 et 360 degrés.",
        action="FLAG_ROW",
    ),

    QualityRule(
        rule_id="DQ014",
        name="Annual yield positivity",
        dimension="Validity",
        severity="MEDIUM",
        description="Le rendement annuel doit être strictement positif.",
        action="FLAG_ROW",
    ),
]