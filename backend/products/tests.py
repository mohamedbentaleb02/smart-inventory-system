from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase

from products.models import Categorie, Fournisseur, Produit
from users.models import User

PASSWORD = "Motdepasse123!"


class ProduitAPITests(APITestCase):
    def setUp(self):
        self.gestionnaire = User.objects.create_user(
            email="gestionnaire@test.ma",
            password=PASSWORD,
            first_name="Gestionnaire",
            last_name="Test",
            role=User.Role.GESTIONNAIRE,
        )
        self.magasinier = User.objects.create_user(
            email="magasinier@test.ma",
            password=PASSWORD,
            first_name="Magasinier",
            last_name="Test",
            role=User.Role.MAGASINIER,
        )
        self.categorie = Categorie.objects.create(nom="Informatique")
        self.fournisseur = Fournisseur.objects.create(nom="Atlas Distribution")
        self.produit = Produit.objects.create(
            nom="Ecran LG 27",
            reference="ECR-LG-27",
            prix="2190.00",
            quantite=8,
            seuil_min=3,
            categorie=self.categorie,
            fournisseur=self.fournisseur,
        )

    def authenticate(self, email):
        response = self.client.post(
            "/api/auth/token/",
            {"email": email, "password": PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")

    def test_recherche_produit_par_reference(self):
        self.authenticate("magasinier@test.ma")
        response = self.client.get("/api/products/", {"search": "ECR-LG-27"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"] if isinstance(response.data, dict) else response.data
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["reference"], "ECR-LG-27")

    def test_import_csv_par_gestionnaire(self):
        self.authenticate("gestionnaire@test.ma")
        contenu = (
            "reference,nom,prix,quantite,seuil_min,categorie,fournisseur,description\n"
            "CLA-LOG-MX,Clavier MX,890.00,4,6,Informatique,Atlas Distribution,Clavier sans fil\n"
        )
        fichier = SimpleUploadedFile(
            "produits.csv",
            contenu.encode("utf-8"),
            content_type="text/csv",
        )
        response = self.client.post(
            "/api/products/import-csv/",
            {"file": fichier},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertTrue(Produit.objects.filter(reference="CLA-LOG-MX").exists())
