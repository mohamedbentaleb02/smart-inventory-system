from datetime import timedelta
from io import StringIO

import pandas as pd
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from forecast.ml.metrics import mape, rmse
from forecast.ml.preprocessing import charger_mouvements_csv, preparer_series_temporelles
from forecast.ml.recommendation import quantite_recommandee
from forecast.ml.training import comparer_modeles
from products.models import Categorie, Fournisseur, Produit
from stock.models import Mouvement
from users.models import User

PASSWORD = "Motdepasse123!"


class ForecastMLTests(APITestCase):
    def test_preprocessing_gere_valeurs_manquantes_lags_et_saisonnalite(self):
        csv_content = StringIO(
            "date,reference,quantite,type\n"
            "2026-01-05,TON-HP-85A,4,SORTIE\n"
            "2026-01-19,TON-HP-85A,,SORTIE\n"
            "2026-01-26,TON-HP-85A,6,SORTIE\n"
            "2026-02-02,TON-HP-85A,5,SORTIE\n"
            "2026-02-09,TON-HP-85A,7,SORTIE\n"
            "2026-02-16,TON-HP-85A,3,SORTIE\n"
            "2026-02-23,TON-HP-85A,8,SORTIE\n"
        )
        brut = charger_mouvements_csv(csv_content)
        series = preparer_series_temporelles(brut, frequence="W")
        self.assertFalse(series.empty)
        self.assertIn("lag_1", series.columns)
        self.assertIn("mois_sin", series.columns)
        self.assertTrue((series["demande"] >= 0).all())
        self.assertGreater(series["demande"].sum(), 0)

    def test_metrics_mape_rmse(self):
        self.assertAlmostEqual(rmse([10, 12], [10, 12]), 0.0)
        self.assertGreater(mape([10, 0, 20], [12, 1, 18]), 0)

    def test_comparaison_modeles_retourne_mape_et_rmse(self):
        dates = pd.date_range("2026-01-05", periods=16, freq="W")
        df = pd.DataFrame(
            {
                "date": dates,
                "reference": ["TON-HP-85A"] * 16,
                "quantite": [4, 5, 6, 5, 7, 8, 6, 9, 7, 8, 10, 9, 11, 10, 12, 11],
            }
        )
        series = preparer_series_temporelles(df, frequence="W")
        resultat = comparer_modeles(series)
        self.assertIn(resultat["meilleur_modele"], resultat["metriques"])
        for scores in resultat["metriques"].values():
            self.assertIn("mape", scores)
            self.assertIn("rmse", scores)

    def test_rg7_quantite_recommandee(self):
        self.assertEqual(quantite_recommandee(10, 4, 3), 11)
        self.assertEqual(quantite_recommandee(2, 1, 10), 0)
        self.assertEqual(quantite_recommandee(0, 0, 0), 0)


class ForecastAPITests(APITestCase):
    def setUp(self):
        self.gestionnaire = User.objects.create_user(
            email="gestionnaire@test.ma",
            password=PASSWORD,
            first_name="Gestionnaire",
            last_name="Test",
            role=User.Role.GESTIONNAIRE,
        )
        categorie = Categorie.objects.create(nom="Informatique")
        fournisseur = Fournisseur.objects.create(nom="Atlas Distribution")
        self.produit = Produit.objects.create(
            nom="Toner HP 85A",
            reference="TON-HP-85A",
            prix="640.00",
            quantite=3,
            seuil_min=4,
            categorie=categorie,
            fournisseur=fournisseur,
        )
        debut = timezone.now() - timedelta(weeks=16)
        for index in range(16):
            Mouvement.objects.create(
                produit=self.produit,
                utilisateur=self.gestionnaire,
                type=Mouvement.Type.SORTIE,
                quantite=4 + (index % 5),
                date=debut + timedelta(weeks=index),
            )

    def authenticate(self):
        response = self.client.post(
            "/api/auth/token/",
            {"email": "gestionnaire@test.ma", "password": PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_endpoint_recommendations(self):
        self.authenticate()
        response = self.client.get("/api/forecast/recommendations/")
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertGreaterEqual(response.data["count"], 1)
        ligne = response.data["results"][0]
        self.assertEqual(ligne["reference"], "TON-HP-85A")
        self.assertIn("demande_prevue", ligne)
        self.assertIn("quantite_recommandee", ligne)
        self.assertIn("metriques", ligne)
        self.assertGreaterEqual(ligne["quantite_recommandee"], 0)
        self.assertGreater(ligne["demande_prevue"], 0)
