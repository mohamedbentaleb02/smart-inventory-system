import pytest
from rest_framework.test import APIClient

from products.models import Categorie, Fournisseur, Produit
from users.models import User

TEST_PASSWORD = "Motdepasse123!"


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="admin@test.ma",
        password=TEST_PASSWORD,
        first_name="Admin",
        last_name="Test",
        role=User.Role.ADMIN,
    )


@pytest.fixture
def magasinier_user(db):
    return User.objects.create_user(
        email="magasinier@test.ma",
        password=TEST_PASSWORD,
        first_name="Magasinier",
        last_name="Test",
        role=User.Role.MAGASINIER,
    )


@pytest.fixture
def gestionnaire_user(db):
    return User.objects.create_user(
        email="gestionnaire@test.ma",
        password=TEST_PASSWORD,
        first_name="Gestionnaire",
        last_name="Test",
        role=User.Role.GESTIONNAIRE,
    )


@pytest.fixture
def catalogue(db):
    categorie = Categorie.objects.create(nom="Informatique")
    fournisseur = Fournisseur.objects.create(nom="Atlas Distribution", ville="Casablanca")
    produit = Produit.objects.create(
        nom="Toner HP 85A",
        reference="TON-HP-85A",
        prix="640.00",
        quantite=10,
        seuil_min=4,
        categorie=categorie,
        fournisseur=fournisseur,
    )
    return {
        "categorie": categorie,
        "fournisseur": fournisseur,
        "produit": produit,
    }


def authenticate(client, email, password=TEST_PASSWORD):
    response = client.post(
        "/api/auth/token/",
        {"email": email, "password": password},
        format="json",
    )
    assert response.status_code == 200, response.data
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
    return response.data
