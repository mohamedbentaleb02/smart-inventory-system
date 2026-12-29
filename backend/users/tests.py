from django.db import IntegrityError
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User

PASSWORD = "Motdepasse123!"


class RG6RoleUniqueTests(APITestCase):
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

    def authenticate(self, email):
        response = self.client.post(
            "/api/auth/token/",
            {"email": email, "password": PASSWORD},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        return response

    def test_jwt_retourne_un_seul_role(self):
        response = self.authenticate("magasinier@test.ma")
        self.assertEqual(response.data["role"], User.Role.MAGASINIER)
        self.assertEqual(self.magasinier.role, User.Role.MAGASINIER)

    def test_rg6_utilisateur_possede_un_seul_role(self):
        self.assertIn(self.magasinier.role, User.Role.values)
        self.assertEqual(
            User.objects.filter(email=self.magasinier.email).values_list("role", flat=True).count(),
            1,
        )

    def test_rg6_role_invalide_refuse(self):
        self.authenticate("admin@test.ma")
        response = self.client.post(
            "/api/users/",
            {
                "email": "nouveau@test.ma",
                "password": PASSWORD,
                "first_name": "Nouveau",
                "last_name": "User",
                "role": "SUPERVISEUR",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(email="nouveau@test.ma").exists())

    def test_api_users_reservee_admin(self):
        self.authenticate("magasinier@test.ma")
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.authenticate("admin@test.ma")
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_rg6_contrainte_base_refuse_role_inconnu(self):
        with self.assertRaises(IntegrityError):
            User.objects.create(
                email="invalide@test.ma",
                role="AUTRE",
            )
