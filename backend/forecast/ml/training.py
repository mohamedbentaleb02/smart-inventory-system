import numpy as np
import pandas as pd

from forecast.ml.metrics import mape, rmse
from forecast.ml.models import construire_modeles
from forecast.ml.preprocessing import FEATURE_COLUMNS


def _split_temporel(X: pd.DataFrame, y: pd.Series, test_ratio: float = 0.25):
    n_test = max(1, int(len(X) * test_ratio))
    if len(X) <= n_test + 2:
        n_test = 1
    split = len(X) - n_test
    return X.iloc[:split], X.iloc[split:], y.iloc[:split], y.iloc[split:]


def comparer_modeles(serie_produit: pd.DataFrame, random_state: int = 42) -> dict:
    """
    Entraîne et compare baseline naïve, régression, Random Forest et Gradient Boosting.
    Retourne les métriques MAPE / RMSE et le meilleur modèle ré-entraîné.
    """
    donnees = serie_produit.dropna(subset=FEATURE_COLUMNS + ["demande"]).sort_values("periode")
    if len(donnees) < 6:
        moyenne = float(donnees["demande"].mean()) if not donnees.empty else 0.0
        return {
            "meilleur_modele": "naive",
            "demande_prevue": max(0.0, moyenne),
            "metriques": {
                "naive": {"mape": None, "rmse": None},
            },
            "modele": None,
            "historique_insuffisant": True,
        }

    X = donnees[FEATURE_COLUMNS]
    y = donnees["demande"]
    X_train, X_test, y_train, y_test = _split_temporel(X, y)

    metriques = {}
    modeles_entraines = {}
    for nom, modele in construire_modeles(random_state=random_state).items():
        modele.fit(X_train, y_train)
        predictions = np.clip(modele.predict(X_test), 0, None)
        metriques[nom] = {
            "mape": round(mape(y_test, predictions), 3),
            "rmse": round(rmse(y_test, predictions), 3),
        }
        modele.fit(X, y)
        modeles_entraines[nom] = modele

    meilleur = min(metriques, key=lambda nom: (metriques[nom]["rmse"], metriques[nom]["mape"]))
    return {
        "meilleur_modele": meilleur,
        "metriques": metriques,
        "modele": modeles_entraines[meilleur],
        "historique_insuffisant": False,
        "demande_prevue": None,
    }
