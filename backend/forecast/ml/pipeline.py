from pathlib import Path

import numpy as np
import pandas as pd
from django.utils import timezone

from forecast.ml.preprocessing import (
    FEATURE_COLUMNS,
    charger_mouvements_csv,
    derniere_ligne_features,
    preparer_series_temporelles,
)
from forecast.ml.recommendation import quantite_recommandee
from forecast.ml.training import comparer_modeles
from forecast.models import Prevision
from products.models import Produit
from stock.models import Mouvement

DEFAULT_CSV = Path(__file__).resolve().parent.parent / "data" / "mouvements_ventes.csv"


def dataframe_depuis_base() -> pd.DataFrame:
    lignes = list(
        Mouvement.objects.filter(type=Mouvement.Type.SORTIE).values(
            "date",
            "quantite",
            "produit__reference",
        )
    )
    if not lignes:
        return pd.DataFrame(columns=["date", "reference", "quantite"])
    df = pd.DataFrame(lignes)
    df = df.rename(columns={"produit__reference": "reference"})
    df["date"] = pd.to_datetime(df["date"])
    return df[["date", "reference", "quantite"]]


def charger_donnees_demande(csv_path=None) -> pd.DataFrame:
    df_base = dataframe_depuis_base()
    if len(df_base) >= 8:
        return df_base

    chemin = Path(csv_path) if csv_path else DEFAULT_CSV
    if chemin.exists():
        return charger_mouvements_csv(chemin)
    return df_base


def generer_recommandations(csv_path=None, frequence: str = "W", persister: bool = True) -> list[dict]:
    df = charger_donnees_demande(csv_path=csv_path)
    series = preparer_series_temporelles(df, frequence=frequence)
    produits = {produit.reference: produit for produit in Produit.objects.all()}
    resultats = []

    references = sorted(set(series["reference"].unique()) | set(produits.keys()))
    for reference in references:
        produit = produits.get(reference)
        serie = series[series["reference"] == reference].copy()
        comparaison = comparer_modeles(serie) if not serie.empty else {
            "meilleur_modele": "naive",
            "demande_prevue": 0.0,
            "metriques": {"naive": {"mape": None, "rmse": None}},
            "modele": None,
            "historique_insuffisant": True,
        }

        if comparaison["historique_insuffisant"] or comparaison["modele"] is None:
            demande_prevue = float(comparaison.get("demande_prevue") or 0.0)
            periode = timezone.now().date()
        else:
            features = derniere_ligne_features(serie)
            prediction = comparaison["modele"].predict(features[FEATURE_COLUMNS])
            demande_prevue = float(np.clip(prediction[0], 0, None))
            periode = pd.Timestamp(features.iloc[0]["periode"]).date()

        stock_actuel = produit.quantite if produit else 0
        stock_securite = produit.seuil_min if produit else 0
        recommandee = quantite_recommandee(demande_prevue, stock_securite, stock_actuel)

        if persister and produit:
            Prevision.objects.update_or_create(
                produit=produit,
                periode=periode,
                defaults={"quantite_prevue": max(0, int(round(demande_prevue)))},
            )

        resultats.append(
            {
                "produit_id": produit.id if produit else None,
                "reference": reference,
                "nom": produit.nom if produit else reference,
                "periode": periode.isoformat(),
                "stock_actuel": stock_actuel,
                "stock_securite": stock_securite,
                "demande_prevue": round(demande_prevue, 2),
                "quantite_recommandee": recommandee,
                "meilleur_modele": comparaison["meilleur_modele"],
                "metriques": comparaison["metriques"],
                "historique_insuffisant": comparaison["historique_insuffisant"],
            }
        )

    return resultats
