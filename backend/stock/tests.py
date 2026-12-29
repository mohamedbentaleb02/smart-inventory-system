from rest_framework import status
from rest_framework.test import APITestCase

from alerts.models import Alerte
from products.models import Categorie, Fournisseur, Produit
from stock.models import Commande, Mouvement
from users.models import User

PASSWORD = "Motdepasse123!"


class StockAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            email="admin@test.ma",
            password=PASSWORD,
            first_name="Admin",
            last_name="Test",
            role=User.Role.ADMIN,
        )
        self.magasinier = User.objects.create_user(
            email="magasinier@test.ma",
            password=PASSWORD,
            first_name="Magasinier",
            last_name="Test",
            role=User.Role.MAGASINIER,
        )
        self.gestionnaire = User.objects.create_user(
            email="gestionnaire@test.ma",
            password=PASSWORD,
            first_name="Gestionnaire",
            last_name="Test",
            role=User.Role.GESTIONNAIRE,
        )
        self.categorie = Categorie.objects.create(nom="Informatique")
        self.fournisseur = Fournisseur.objects.create(nom="Atlas Distribution")
        self.produit = Produit.objects.create(
            nom="Toner HP 85A",
            reference="TON-HP-85A",
            prix="640.00",
            quantite=10,
            seuil_min=4,
            categorie=self.categorie,
            fournisseur=self.fournisseur,
        )

    def authenticate(self, email):
        response = self.client.post(
            "/api/auth/token/",
            {"email": email, "password": PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_rg1_refuse_sortie_superieure_au_stock(self):
        self.authenticate("magasinier@test.ma")
        response = self.client.post(
            "/api/stock/movements/",
            {
                "produit": self.produit.id,
                "type": Mouvement.Type.SORTIE,
                "quantite": 11,
                "commentaire": "Sortie trop grande",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.produit.refresh_from_db()
        self.assertEqual(self.produit.quantite, 10)
        self.assertEqual(Mouvement.objects.count(), 0)

    def test_rg1_accepte_sortie_egale_au_stock(self):
        self.authenticate("magasinier@test.ma")
        response = self.client.post(
            "/api/stock/movements/",
            {
                "produit": self.produit.id,
                "type": Mouvement.Type.SORTIE,
                "quantite": 10,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.produit.refresh_from_db()
        self.assertEqual(self.produit.quantite, 0)

    def test_rg2_cree_alerte_quand_stock_sous_seuil(self):
        self.authenticate("magasinier@test.ma")
        response = self.client.post(
            "/api/stock/movements/",
            {
                "produit": self.produit.id,
                "type": Mouvement.Type.SORTIE,
                "quantite": 7,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.produit.refresh_from_db()
        self.assertEqual(self.produit.quantite, 3)
        self.assertTrue(
            Alerte.objects.filter(
                produit=self.produit,
                statut=Alerte.Statut.ACTIVE,
            ).exists()
        )

    def test_rg3_mouvement_trace_utilisateur_et_date(self):
        self.authenticate("magasinier@test.ma")
        response = self.client.post(
            "/api/stock/movements/",
            {
                "produit": self.produit.id,
                "type": Mouvement.Type.ENTREE,
                "quantite": 5,
                "commentaire": "Réception fournisseur",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        mouvement = Mouvement.objects.get(pk=response.data["id"])
        self.assertEqual(mouvement.utilisateur, self.magasinier)
        self.assertIsNotNone(mouvement.date)
        self.assertEqual(response.data["utilisateur"], self.magasinier.id)
        self.assertEqual(response.data["utilisateur_email"], self.magasinier.email)
        self.produit.refresh_from_db()
        self.assertEqual(self.produit.quantite, 15)

    def test_rg4_validation_commande_reservee_gestionnaire(self):
        commande = Commande.objects.create(
            produit=self.produit,
            fournisseur=self.fournisseur,
            quantite=6,
            statut=Commande.Statut.EN_ATTENTE,
        )

        self.authenticate("magasinier@test.ma")
        forbidden = self.client.post(f"/api/stock/orders/{commande.id}/validate/")
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)
        commande.refresh_from_db()
        self.assertEqual(commande.statut, Commande.Statut.EN_ATTENTE)

        self.authenticate("gestionnaire@test.ma")
        allowed = self.client.post(f"/api/stock/orders/{commande.id}/validate/")
        self.assertEqual(allowed.status_code, status.HTTP_200_OK, allowed.data)
        commande.refresh_from_db()
        self.assertEqual(commande.statut, Commande.Statut.VALIDEE)
