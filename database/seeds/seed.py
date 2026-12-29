"""
Seed de données de test réalistes pour Smart Inventory.

Usage (depuis backend/, venv activé, PostgreSQL démarré, migrations appliquées) :
    python ../database/seeds/seed.py
"""

from __future__ import annotations

import os
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2] / "backend"
sys.path.insert(0, str(BACKEND_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.db import transaction
from django.utils import timezone

from alerts.models import Alerte
from alerts.services import synchroniser_alerte_stock
from forecast.models import Prevision
from products.models import Categorie, Fournisseur, Produit
from stock.models import Commande, Mouvement
from stock.services import creer_mouvement_atomique
from users.models import User

SEED_PASSWORD = "Test1234!"


def reset_data():
    Alerte.objects.all().delete()
    Prevision.objects.all().delete()
    Mouvement.objects.all().delete()
    Commande.objects.all().delete()
    Produit.objects.all().delete()
    Fournisseur.objects.all().delete()
    Categorie.objects.all().delete()
    User.objects.filter(is_superuser=False).delete()
    User.objects.filter(email__in=[
        "admin@smartinventory.ma",
        "magasinier@smartinventory.ma",
        "gestionnaire@smartinventory.ma",
    ]).delete()


def create_users():
    users = {
        "admin": User.objects.create_superuser(
            email="admin@smartinventory.ma",
            password=SEED_PASSWORD,
            first_name="Mohamed",
            last_name="Ben Taleb",
            role=User.Role.ADMIN,
        ),
        "magasinier": User.objects.create_user(
            email="magasinier@smartinventory.ma",
            password=SEED_PASSWORD,
            first_name="Kaoutar",
            last_name="Madani",
            role=User.Role.MAGASINIER,
        ),
        "gestionnaire": User.objects.create_user(
            email="gestionnaire@smartinventory.ma",
            password=SEED_PASSWORD,
            first_name="Manal",
            last_name="El Haddad",
            role=User.Role.GESTIONNAIRE,
        ),
    }
    return users


def create_catalogue():
    categories = {
        "info": Categorie.objects.create(
            nom="Informatique",
            description="Postes, périphériques et consommables IT.",
        ),
        "bureau": Categorie.objects.create(
            nom="Fournitures de bureau",
            description="Papeterie et petit matériel administratif.",
        ),
        "hygiene": Categorie.objects.create(
            nom="Hygiène et entretien",
            description="Produits d'entretien des locaux.",
        ),
        "emballage": Categorie.objects.create(
            nom="Emballage",
            description="Cartons, films et consommables d'expédition.",
        ),
    }

    fournisseurs = {
        "atlas": Fournisseur.objects.create(
            nom="Atlas Distribution",
            email="contact@atlas-distribution.ma",
            telephone="+212522450180",
            adresse="Zone industrielle Sidi Bernoussi",
            ville="Casablanca",
        ),
        "maghreb": Fournisseur.objects.create(
            nom="Maghreb Office Supply",
            email="achats@maghreb-office.ma",
            telephone="+212537772210",
            adresse="Avenue Hassan II, Agdal",
            ville="Rabat",
        ),
        "souss": Fournisseur.objects.create(
            nom="Souss Emballages",
            email="commercial@souss-emballages.ma",
            telephone="+212528229940",
            adresse="Route d'Essaouira, Km 8",
            ville="Agadir",
        ),
    }

    produits_data = [
        ("PC-DELL-5540", "Dell Latitude 5540", "info", "atlas", "12490.00", 8, 3),
        ("ECR-LG-27", "Écran LG 27 pouces IPS", "info", "atlas", "2190.00", 14, 5),
        ("CLA-LOG-MX", "Clavier Logitech MX Keys", "info", "atlas", "890.00", 4, 6),
        ("SOU-LOG-MX", "Souris Logitech MX Master 3S", "info", "atlas", "790.00", 11, 4),
        ("TON-HP-85A", "Toner HP 85A noir", "info", "maghreb", "640.00", 2, 5),
        ("PAP-A4-80G", "Ramette papier A4 80g", "bureau", "maghreb", "42.50", 120, 40),
        ("STY-BIC-BLEU", "Stylo bille bleu (boîte de 50)", "bureau", "maghreb", "38.00", 18, 10),
        ("CLS-A4-DOS", "Classeur A4 dos 80 mm", "bureau", "maghreb", "16.90", 7, 8),
        ("GEL-HYDRO-5L", "Gel hydroalcoolique 5 L", "hygiene", "atlas", "95.00", 3, 4),
        ("SAC-POUB-100L", "Sacs poubelle 100 L (x200)", "hygiene", "atlas", "78.00", 22, 8),
        ("CAR-SIMPLE-60", "Carton simple cannelure 60x40x40", "emballage", "souss", "6.40", 260, 80),
        ("FIL-ETIR-500", "Film étirable 500 mm", "emballage", "souss", "54.00", 9, 12),
    ]

    produits = {}
    for reference, nom, cat_key, four_key, prix, quantite, seuil in produits_data:
        produits[reference] = Produit.objects.create(
            nom=nom,
            reference=reference,
            description=f"{nom} — article de test Smart Inventory.",
            prix=Decimal(prix),
            quantite=quantite,
            seuil_min=seuil,
            categorie=categories[cat_key],
            fournisseur=fournisseurs[four_key],
        )
        synchroniser_alerte_stock(produits[reference])

    return fournisseurs, produits


def create_mouvements(users, produits):
    now = timezone.now()
    mouvements = [
        (produits["PAP-A4-80G"], users["magasinier"], Mouvement.Type.ENTREE, 40, 12, "Réception fournisseur Maghreb Office"),
        (produits["PC-DELL-5540"], users["magasinier"], Mouvement.Type.SORTIE, 2, 9, "Dotation service finance"),
        (produits["TON-HP-85A"], users["magasinier"], Mouvement.Type.SORTIE, 1, 6, "Remplacement imprimante accueil"),
        (produits["CAR-SIMPLE-60"], users["magasinier"], Mouvement.Type.ENTREE, 80, 5, "Livraison Souss Emballages"),
        (produits["ECR-LG-27"], users["gestionnaire"], Mouvement.Type.TRANSFERT, 3, 3, "Transfert dépôt Casablanca vers Rabat"),
        (produits["CLA-LOG-MX"], users["magasinier"], Mouvement.Type.SORTIE, 1, 2, "Remplacement poste magasin"),
        (produits["GEL-HYDRO-5L"], users["magasinier"], Mouvement.Type.SORTIE, 1, 1, "Réassort sanitaires entrepôt"),
        (produits["FIL-ETIR-500"], users["magasinier"], Mouvement.Type.SORTIE, 2, 1, "Préparation commandes clients"),
    ]

    for produit, utilisateur, type_mvt, quantite, days_ago, commentaire in mouvements:
        creer_mouvement_atomique(
            produit_id=produit.id,
            utilisateur=utilisateur,
            type_mouvement=type_mvt,
            quantite=quantite,
            commentaire=commentaire,
            date=now - timedelta(days=days_ago),
        )
        produit.refresh_from_db()


def create_commandes(fournisseurs, produits):
    now = timezone.now()
    Commande.objects.create(
        produit=produits["TON-HP-85A"],
        fournisseur=fournisseurs["maghreb"],
        quantite=10,
        date=now - timedelta(days=2),
        statut=Commande.Statut.VALIDEE,
    )
    Commande.objects.create(
        produit=produits["CLA-LOG-MX"],
        fournisseur=fournisseurs["atlas"],
        quantite=8,
        date=now - timedelta(days=1),
        statut=Commande.Statut.EN_ATTENTE,
    )
    Commande.objects.create(
        produit=produits["FIL-ETIR-500"],
        fournisseur=fournisseurs["souss"],
        quantite=20,
        date=now - timedelta(days=4),
        statut=Commande.Statut.LIVREE,
    )
    Commande.objects.create(
        produit=produits["CLS-A4-DOS"],
        fournisseur=fournisseurs["maghreb"],
        quantite=30,
        date=now - timedelta(days=7),
        statut=Commande.Statut.BROUILLON,
    )
    Commande.objects.create(
        produit=produits["GEL-HYDRO-5L"],
        fournisseur=fournisseurs["atlas"],
        quantite=12,
        date=now - timedelta(days=10),
        statut=Commande.Statut.ANNULEE,
    )


def create_previsions(produits):
    debut_mois = date.today().replace(day=1)
    mois_suivant = (debut_mois + timedelta(days=32)).replace(day=1)
    previsions = [
        ("PAP-A4-80G", debut_mois, 90),
        ("PAP-A4-80G", mois_suivant, 110),
        ("TON-HP-85A", debut_mois, 6),
        ("TON-HP-85A", mois_suivant, 8),
        ("CAR-SIMPLE-60", debut_mois, 180),
        ("CAR-SIMPLE-60", mois_suivant, 210),
        ("PC-DELL-5540", mois_suivant, 4),
        ("FIL-ETIR-500", mois_suivant, 15),
        ("CLA-LOG-MX", mois_suivant, 7),
    ]
    for reference, periode, quantite in previsions:
        Prevision.objects.create(
            produit=produits[reference],
            periode=periode,
            quantite_prevue=quantite,
        )


@transaction.atomic
def run():
    reset_data()
    users = create_users()
    fournisseurs, produits = create_catalogue()
    create_mouvements(users, produits)
    create_commandes(fournisseurs, produits)
    create_previsions(produits)

    print("Seed terminé.")
    print(f"  Utilisateurs : {User.objects.count()}")
    print(f"  Produits     : {Produit.objects.count()}")
    print(f"  Mouvements   : {Mouvement.objects.count()}")
    print(f"  Commandes    : {Commande.objects.count()}")
    print(f"  Alertes      : {Alerte.objects.filter(statut=Alerte.Statut.ACTIVE).count()} actives")
    print(f"  Prévisions   : {Prevision.objects.count()}")
    print(f"  Mot de passe de test : {SEED_PASSWORD}")


if __name__ == "__main__":
    run()
