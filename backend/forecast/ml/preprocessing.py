import math
from pathlib import Path

import pandas as pd

COLUMN_ALIASES = {
    "date": {"date", "datetime", "jour", "periode"},
    "reference": {"reference", "produit", "sku", "product", "ref"},
    "quantite": {"quantite", "quantity", "qty", "ventes", "sales"},
    "type": {"type", "mouvement", "movement_type"},
}

LAGS = (1, 2, 3, 4)
FEATURE_COLUMNS = [
    "lag_1",
    "lag_2",
    "lag_3",
    "lag_4",
    "rolling_mean_3",
    "rolling_mean_6",
    "mois",
    "semaine",
    "trimestre",
    "mois_sin",
    "mois_cos",
]


def _normaliser_colonnes(df: pd.DataFrame) -> pd.DataFrame:
    mapping = {}
    lowered = {str(col).strip().lower(): col for col in df.columns}
    for cible, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lowered:
                mapping[lowered[alias]] = cible
                break
    return df.rename(columns=mapping)


def normaliser_frequence(frequence: str) -> str:
    mapping = {"W": "W-MON", "M": "MS"}
    return mapping.get(frequence, frequence)


def debut_periode(dates: pd.Series, frequence: str) -> pd.Series:
    frequence = normaliser_frequence(frequence)
    if frequence.startswith("W"):
        return (dates - pd.to_timedelta(dates.dt.day_of_week, unit="D")).dt.normalize()
    return dates.dt.to_period("M").dt.start_time


def charger_mouvements_csv(source) -> pd.DataFrame:
    """Charge un CSV de mouvements/ventes et normalise les colonnes."""
    if isinstance(source, (str, Path)):
        df = pd.read_csv(source)
    else:
        df = pd.read_csv(source)

    df = _normaliser_colonnes(df)
    manquantes = {"date", "reference", "quantite"} - set(df.columns)
    if manquantes:
        raise ValueError(f"Colonnes CSV manquantes : {', '.join(sorted(manquantes))}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["reference"] = df["reference"].astype(str).str.strip()
    df["quantite"] = pd.to_numeric(df["quantite"], errors="coerce")
    df = df.dropna(subset=["date", "reference"])
    df["quantite"] = df["quantite"].fillna(0).clip(lower=0)

    if "type" in df.columns:
        types = df["type"].astype(str).str.upper().str.strip()
        df = df[types.isin(["SORTIE", "VENTE", "SALE", "OUT"]) | types.eq("") | df["type"].isna()]

    return df[["date", "reference", "quantite"]].copy()


def preparer_series_temporelles(df: pd.DataFrame, frequence: str = "W") -> pd.DataFrame:
    """
    Agrège la demande par produit et période, complète les dates manquantes,
    puis ajoute lags et variables de saisonnalité.
    """
    if df.empty:
        return pd.DataFrame(columns=["reference", "periode", "demande", *FEATURE_COLUMNS])

    travail = df.copy()
    frequence = normaliser_frequence(frequence)
    if getattr(travail["date"].dt, "tz", None) is not None:
        travail["date"] = travail["date"].dt.tz_convert("UTC").dt.tz_localize(None)
    travail["periode"] = debut_periode(travail["date"], frequence)
    demande = (
        travail.groupby(["reference", "periode"], as_index=False)["quantite"]
        .sum()
        .rename(columns={"quantite": "demande"})
    )

    series = []
    for reference, groupe in demande.groupby("reference"):
        groupe = groupe.sort_values("periode").set_index("periode")
        index_complet = pd.date_range(groupe.index.min(), groupe.index.max(), freq=frequence)
        groupe = groupe.reindex(index_complet)
        groupe["reference"] = reference
        groupe["demande"] = groupe["demande"].fillna(0.0)
        groupe = groupe.reset_index(names="periode")
        series.append(_ajouter_features(groupe))

    resultat = pd.concat(series, ignore_index=True)
    return resultat.dropna(subset=FEATURE_COLUMNS).reset_index(drop=True)


def _ajouter_features(groupe: pd.DataFrame) -> pd.DataFrame:
    featured = groupe.copy()
    for lag in LAGS:
        featured[f"lag_{lag}"] = featured["demande"].shift(lag)

    featured["rolling_mean_3"] = featured["demande"].shift(1).rolling(window=3, min_periods=1).mean()
    featured["rolling_mean_6"] = featured["demande"].shift(1).rolling(window=6, min_periods=1).mean()
    featured["mois"] = featured["periode"].dt.month
    featured["semaine"] = featured["periode"].dt.isocalendar().week.astype(int)
    featured["trimestre"] = featured["periode"].dt.quarter
    featured["mois_sin"] = (2 * math.pi * featured["mois"] / 12).map(math.sin)
    featured["mois_cos"] = (2 * math.pi * featured["mois"] / 12).map(math.cos)
    featured["rolling_mean_3"] = featured["rolling_mean_3"].fillna(0.0)
    featured["rolling_mean_6"] = featured["rolling_mean_6"].fillna(0.0)
    return featured


def derniere_ligne_features(serie_produit: pd.DataFrame) -> pd.DataFrame:
    """Construit le vecteur de features pour prédire la période suivante."""
    historique = serie_produit.sort_values("periode").copy()
    if historique.empty:
        raise ValueError("Série vide : impossible de construire les features.")

    ecart = historique["periode"].sort_values().diff().median()
    if pd.isna(ecart):
        ecart = pd.Timedelta(days=7)
    prochaine_periode = historique["periode"].max() + ecart
    demandes = historique["demande"].tolist()
    while len(demandes) < 6:
        demandes.insert(0, 0.0)

    mois = int(prochaine_periode.month)
    ligne = {
        "lag_1": demandes[-1],
        "lag_2": demandes[-2],
        "lag_3": demandes[-3],
        "lag_4": demandes[-4],
        "rolling_mean_3": sum(demandes[-3:]) / 3,
        "rolling_mean_6": sum(demandes[-6:]) / 6,
        "mois": mois,
        "semaine": int(prochaine_periode.isocalendar().week),
        "trimestre": int((mois - 1) // 3 + 1),
        "mois_sin": math.sin(2 * math.pi * mois / 12),
        "mois_cos": math.cos(2 * math.pi * mois / 12),
        "periode": prochaine_periode,
    }
    return pd.DataFrame([ligne])
