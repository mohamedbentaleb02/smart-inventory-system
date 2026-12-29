# Rapport fonctionnel — Smart Inventory Management System

**Projet :** Smart Inventory  
**Date :** 29 décembre 2026  
**Périmètre :** fonctionnalités réellement présentes dans le code (API Django + interface React)

Ce rapport décrit les cas d’utilisation du système, les acteurs concernés, et **comment réaliser chaque cas** dans l’application.

---

## 1. Objectif du système

Smart Inventory permet de gérer le stock d’un entrepôt :

- authentifier les utilisateurs selon un rôle unique ;
- consulter et alimenter le catalogue produits ;
- enregistrer les mouvements de stock de façon tracée ;
- déclencher et traiter les alertes de seuil ;
- produire des prévisions de demande et des quantités de réapprovisionnement.

L’interface web est disponible sur `http://localhost:5173`.  
L’API est disponible sur `http://127.0.0.1:8000/api/`.  
L’administration Django est disponible sur `http://127.0.0.1:8000/admin/`.

---

## 2. Acteurs

| Acteur | Rôle | Responsabilité principale |
|---|---|---|
| Administrateur | `ADMIN` | Accès complet : utilisateurs, catalogue, stock, alertes, prévisions, commandes |
| Magasinier | `MAGASINIER` | Consultation du catalogue, saisie des mouvements, consultation des alertes |
| Gestionnaire | `GESTIONNAIRE` | Catalogue, import CSV, traitement des alertes, validation des commandes, prévisions IA |
| Système | automatique | Mise à jour du stock, traçabilité, alertes de seuil, calcul des recommandations |

**RG6 :** un utilisateur possède un seul rôle parmi `ADMIN`, `MAGASINIER` et `GESTIONNAIRE`.

### Comptes de démonstration (après seed)

Mot de passe commun : `Test1234!`

| Rôle | Email |
|---|---|
| ADMIN | `admin@smartinventory.ma` |
| MAGASINIER | `magasinier@smartinventory.ma` |
| GESTIONNAIRE | `gestionnaire@smartinventory.ma` |

---

## 3. Règles de gestion

| Code | Règle | Où elle s’applique |
|---|---|---|
| RG1 | Le stock ne peut pas être négatif. Une sortie est refusée si la quantité demandée dépasse le stock disponible. | Mouvements, import CSV, contraintes produit |
| RG2 | Une alerte active est créée lorsque `quantité <= seuil_min`. Une seule alerte active par produit. | Après chaque mouvement et à chaque sauvegarde produit |
| RG3 | Chaque mouvement trace le produit, l’utilisateur, la date, le type et la quantité. | Création d’un mouvement |
| RG4 | La validation d’une commande est réservée au `GESTIONNAIRE` et à l’`ADMIN`. | `POST /api/stock/orders/{id}/validate/` |
| RG5 | La référence produit est unique et indexée. | Catalogue |
| RG6 | Un utilisateur a un seul rôle. | Authentification et gestion des comptes |
| RG7 | `quantite_recommandee = max(0, demande_prevue + stock_securite - stock_actuel)` avec `stock_securite = seuil_min`. | Prévisions IA |

---

## 4. Matrice des droits

| Fonction | ADMIN | MAGASINIER | GESTIONNAIRE |
|---|---|---|---|
| Se connecter / se déconnecter | Oui | Oui | Oui |
| Tableau de bord | Oui | Oui | Oui |
| Consulter le catalogue | Oui | Oui | Oui |
| Importer un CSV produits | Oui | Non | Oui |
| Créer / modifier un produit (API ou admin) | Oui | Lecture seule | Oui |
| Enregistrer un mouvement | Oui | Oui | Oui |
| Consulter les alertes | Oui | Oui | Oui |
| Marquer une alerte traitée | Oui | Non | Oui |
| Prévisions IA (écran) | Oui | Non | Oui |
| Gérer les utilisateurs | Oui | Non | Non |
| Valider une commande (API) | Oui | Non | Oui |
| Créer / consulter une commande (API) | Oui | Oui | Oui |

---

## 5. Catalogue des cas d’utilisation

### 5.1 Cas disponibles dans l’interface React

| ID | Cas d’utilisation | Acteurs | Écran |
|---|---|---|---|
| UC01 | Se connecter | Tous | `/login` |
| UC02 | Se déconnecter | Tous | Barre latérale |
| UC03 | Consulter le tableau de bord | Tous | `/` |
| UC04 | Consulter et rechercher le catalogue | Tous | `/produits` |
| UC05 | Consulter le détail d’un produit | Tous | `/produits` |
| UC06 | Importer des produits par CSV | ADMIN, GESTIONNAIRE | `/produits` |
| UC07 | Enregistrer un mouvement de stock | Tous | `/mouvements` |
| UC08 | Consulter et filtrer l’historique des mouvements | Tous | `/mouvements` |
| UC09 | Consulter les alertes | Tous | `/alertes` |
| UC10 | Traiter une alerte | ADMIN, GESTIONNAIRE | `/alertes` |
| UC11 | Consulter les prévisions et recommandations | ADMIN, GESTIONNAIRE | `/previsions` |
| UC12 | Comparer les modèles de prévision | ADMIN, GESTIONNAIRE | `/previsions` |

### 5.2 Cas automatiques (système)

| ID | Cas d’utilisation | Déclencheur |
|---|---|---|
| UC13 | Mettre à jour le stock de façon atomique | Création d’un mouvement |
| UC14 | Déclencher ou clôturer une alerte de seuil | Mouvement ou sauvegarde produit |
| UC15 | Calculer la demande prévue et la quantité recommandée | Appel des prévisions |

### 5.3 Cas présents dans l’API, sans écran React dédié

| ID | Cas d’utilisation | Acteurs | Accès |
|---|---|---|---|
| UC16 | Gérer les utilisateurs | ADMIN | `/api/users/` ou admin Django |
| UC17 | Créer, modifier ou supprimer un produit | ADMIN, GESTIONNAIRE | `/api/products/` ou admin Django |
| UC18 | Gérer les catégories | ADMIN, GESTIONNAIRE (écriture) | `/api/products/categories/` |
| UC19 | Gérer les fournisseurs | ADMIN, GESTIONNAIRE (écriture) | `/api/products/suppliers/` |
| UC20 | Créer et consulter une commande | Tous authentifiés | `/api/stock/orders/` |
| UC21 | Valider une commande | ADMIN, GESTIONNAIRE | `/api/stock/orders/{id}/validate/` |
| UC22 | Consulter les prévisions enregistrées | Tous authentifiés (lecture) | `/api/forecast/` |

---

## 6. Prérequis pour réaliser les cas

1. PostgreSQL démarré, base `smart_inventory` créée.
2. Backend Django lancé (`python manage.py runserver`) dans `backend/`.
3. Frontend lancé (`npm run dev`) dans `frontend/`, avec Node 22.
4. Données de test chargées :

```powershell
cd E:\smart-inventory-system\smart-inventory-system\backend
.\.venv\Scripts\Activate.ps1
$env:POSTGRES_PASSWORD = "votre_mot_de_passe"
python manage.py migrate
python ..\database\seeds\seed.py
python manage.py runserver
```

5. Ouvrir `http://localhost:5173/login`.

---

## 7. Fiches des cas d’utilisation

### UC01 — Se connecter

**Acteurs :** ADMIN, MAGASINIER, GESTIONNAIRE  
**Objectif :** ouvrir une session JWT et accéder à l’application selon son rôle.  
**Préconditions :** compte actif, backend et frontend démarrés.

**Comment le faire :**

1. Ouvrir `http://localhost:5173/login`.
2. Cliquer une pastille `ADMIN`, `MAGASINIER` ou `GESTIONNAIRE` pour remplir l’email de démonstration, ou saisir un email manuellement.
3. Saisir le mot de passe. Le bouton **Voir** / **Masquer** affiche ou cache le mot de passe.
4. Cliquer **Entrer dans l’entrepôt**.
5. En cas de succès, l’utilisateur arrive sur le tableau de bord. Le jeton d’accès et le jeton de rafraîchissement sont stockés dans le navigateur.

**API :** `POST /api/auth/token/` avec `{ "email", "password" }`, puis `GET /api/auth/me/`.

**Scénarios d’échec :**

- identifiants invalides : message d’erreur sur le formulaire ;
- page protégée sans session : redirection vers `/login`.

---

### UC02 — Se déconnecter

**Acteurs :** tous les utilisateurs connectés  
**Objectif :** fermer la session locale.

**Comment le faire :**

1. Dans la barre latérale, cliquer **Déconnexion**.
2. Les jetons sont supprimés.
3. Toute tentative d’accès à une page protégée renvoie vers `/login`.

---

### UC03 — Consulter le tableau de bord

**Acteurs :** tous les utilisateurs connectés  
**Objectif :** voir l’état du stock, les alertes et les graphiques.

**Comment le faire :**

1. Après connexion, ouvrir **Tableau de bord**.
2. Lire les indicateurs : nombre de produits, alertes actives, produits sous le seuil, nombre de mouvements.
3. Cliquer une carte KPI pour ouvrir l’écran correspondant (catalogue, alertes ou mouvements).
4. Consulter les graphiques : mouvements dans le temps, stock dormant (aucune sortie depuis 30 jours), stock actuel contre demande prévue.
5. Pour un `MAGASINIER`, le graphique de prévision affiche que les prévisions IA sont réservées au gestionnaire.

**Données utilisées :** `GET /api/products/`, `GET /api/stock/movements/`, `GET /api/alerts/?statut=ACTIVE`, et pour ADMIN/GESTIONNAIRE `GET /api/forecast/recommendations/`.

---

### UC04 — Consulter et rechercher le catalogue

**Acteurs :** tous les utilisateurs connectés  
**Objectif :** retrouver un produit par nom ou référence.

**Comment le faire :**

1. Ouvrir **Catalogue**.
2. Saisir un texte dans **Rechercher par nom ou référence**.
3. Basculer entre **Cartes** et **Tableau**.
4. Les produits sous le seuil apparaissent en alerte visuelle.

**API :** `GET /api/products/?search=...`

---

### UC05 — Consulter le détail d’un produit

**Acteurs :** tous les utilisateurs connectés  
**Objectif :** voir le niveau de stock, le seuil, la catégorie, le prix et le fournisseur.

**Comment le faire :**

1. Rester en vue **Cartes**.
2. Cliquer une carte produit.
3. La carte s’ouvre et affiche catégorie, prix en MAD et fournisseur, ainsi qu’une barre de stock.
4. Cliquer à nouveau pour refermer le détail.

---

### UC06 — Importer des produits par CSV

**Acteurs :** ADMIN, GESTIONNAIRE  
**Objectif :** créer ou mettre à jour plusieurs produits en une fois.  
**Règles :** RG1, RG5.

**Comment le faire :**

1. Se connecter en ADMIN ou GESTIONNAIRE.
2. Ouvrir **Catalogue**.
3. Cliquer **Importer CSV** et choisir un fichier `.csv`.
4. Le fichier doit contenir les colonnes : `reference`, `nom`, `prix`, `quantite`, `seuil_min`, `categorie`, `fournisseur`. La colonne `description` est facultative.
5. Le système crée les catégories et fournisseurs manquants, puis crée ou met à jour chaque produit par référence.
6. Un message indique le nombre de produits créés et mis à jour.

**API :** `POST /api/products/import-csv/` (fichier `file`).

**Exemple de ligne CSV :**

```csv
reference,nom,prix,quantite,seuil_min,categorie,fournisseur,description
PAP-A4-80G,Ramette papier A4 80g,42.50,120,40,Fournitures de bureau,Maghreb Office Supply,Papier standard
```

---

### UC07 — Enregistrer un mouvement de stock

**Acteurs :** tous les utilisateurs connectés  
**Objectif :** enregistrer une entrée, une sortie ou un transfert.  
**Règles :** RG1, RG2, RG3.

**Comment le faire :**

1. Ouvrir **Mouvements**.
2. Choisir le produit. La liste affiche la référence, le nom et le stock actuel.
3. Choisir le type : **Entrée**, **Sortie** ou **Transfert**.
4. Ajuster la quantité avec **−** / **+**, ou saisir un entier supérieur ou égal à 1.
5. Ajouter un commentaire si besoin.
6. Cliquer **Enregistrer**.
7. En cas de succès : message **Mouvement enregistré**, stock mis à jour, ligne ajoutée au journal avec l’utilisateur et la date.

**Effet sur le stock :**

- **ENTREE** : le stock augmente ;
- **SORTIE** : le stock diminue, sous réserve de RG1 ;
- **TRANSFERT** : le mouvement est tracé ; la quantité en stock du produit reste inchangée dans l’implémentation actuelle.

**API :** `POST /api/stock/movements/` avec `{ "produit", "type", "quantite", "commentaire" }`. L’utilisateur et la date sont renseignés par le serveur.

**Scénario d’échec RG1 :** une sortie supérieure au stock est refusée. L’écran affiche un message du type `RG1 — stock insuffisant`.

---

### UC08 — Consulter et filtrer l’historique des mouvements

**Acteurs :** tous les utilisateurs connectés  
**Objectif :** retracer qui a bougé quel produit, quand, et en quelle quantité.  
**Règle :** RG3.

**Comment le faire :**

1. Ouvrir **Mouvements**.
2. Utiliser les filtres **Tous**, **ENTREE**, **SORTIE**, **TRANSFERT**.
3. Lire le tableau : date, produit, type, quantité, email de l’utilisateur.

**API :** `GET /api/stock/movements/`

---

### UC09 — Consulter les alertes

**Acteurs :** tous les utilisateurs connectés  
**Objectif :** voir les produits dont le stock est au niveau du seuil ou en dessous.  
**Règle :** RG2.

**Comment le faire :**

1. Ouvrir **Alertes**.
2. Filtrer **Actives**, **Traitées** ou **Toutes**.
3. Lire pour chaque alerte : référence, nom, message, stock, seuil et statut.

**API :** `GET /api/alerts/`

---

### UC10 — Traiter une alerte

**Acteurs :** ADMIN, GESTIONNAIRE  
**Objectif :** marquer une alerte active comme traitée.

**Comment le faire :**

1. Se connecter en ADMIN ou GESTIONNAIRE.
2. Ouvrir **Alertes**, filtre **Actives**.
3. Cliquer **Marquer traitée** sur l’alerte concernée.
4. L’alerte passe au statut `TRAITEE`.

Le magasinier peut consulter les alertes. Le bouton de traitement n’apparaît pas pour ce rôle, et l’API refuse l’action.

**API :** `POST /api/alerts/{id}/traiter/`

**Note :** si le stock remonte au-dessus du seuil après une entrée, le système clôture automatiquement l’alerte active (UC14).

---

### UC11 — Consulter les prévisions et recommandations

**Acteurs :** ADMIN, GESTIONNAIRE  
**Objectif :** obtenir la demande prévue et la quantité à commander.  
**Règle :** RG7.

**Comment le faire :**

1. Se connecter en ADMIN ou GESTIONNAIRE.
2. Ouvrir **Prévisions IA**.
3. Choisir **Semaine** ou **Mois**.
4. Lire le graphique stock actuel / demande prévue.
5. Lire le tableau : produit, stock, demande prévue, quantité recommandée, meilleur modèle, MAPE / RMSE.

**Calcul RG7 :**

```text
quantite_recommandee = max(0, demande_prevue + seuil_min - stock_actuel)
```

**API :** `GET /api/forecast/recommendations/?frequence=W` ou `frequence=M`

**Fonctionnement interne :**

- la demande est construite à partir des mouvements de type `SORTIE` ;
- si l’historique en base est trop court, le fichier `forecast/data/mouvements_ventes.csv` est utilisé ;
- les modèles comparés sont : naïve, régression linéaire, Random Forest, Gradient Boosting ;
- le meilleur modèle est choisi selon MAPE puis RMSE ;
- les prévisions sont enregistrées dans la table `forecast_prevision`.

Un magasinier qui ouvre `/previsions` est renvoyé vers le tableau de bord.

---

### UC12 — Comparer les modèles de prévision

**Acteurs :** ADMIN, GESTIONNAIRE  
**Objectif :** voir les scores de chaque modèle pour un produit.

**Comment le faire :**

1. Sur **Prévisions IA**, cliquer une ligne du tableau.
2. La ligne s’ouvre et affiche, pour chaque modèle, MAPE et RMSE.
3. Cliquer à nouveau pour refermer.

---

### UC13 — Mettre à jour le stock de façon atomique

**Acteur :** Système  
**Déclencheur :** UC07.

**Déroulement :**

1. Le produit est verrouillé en base (`select_for_update`).
2. Si le type est `SORTIE` et que la quantité dépasse le stock, l’opération est annulée (RG1).
3. Sinon, le stock est mis à jour pour `ENTREE` ou `SORTIE`.
4. Le mouvement est enregistré avec l’utilisateur connecté et la date (RG3).
5. L’alerte de seuil est synchronisée (RG2).

---

### UC14 — Déclencher ou clôturer une alerte de seuil

**Acteur :** Système  
**Règle :** RG2.

**Déroulement :**

1. Après un mouvement ou une sauvegarde produit, le système compare `quantite` et `seuil_min`.
2. Si `quantite <= seuil_min` et qu’aucune alerte active n’existe, une alerte `ACTIVE` est créée.
3. Si le stock repasse au-dessus du seuil, l’alerte active passe à `TRAITEE`.
4. Une contrainte empêche deux alertes actives pour le même produit.

---

### UC15 — Calculer la demande prévue et la quantité recommandée

**Acteur :** Système  
**Déclencheur :** UC11.  
**Règle :** RG7.

**Déroulement :**

1. Agréger les sorties par produit et par période (semaine ou mois).
2. Compléter les périodes sans vente par une demande nulle.
3. Entraîner et comparer les modèles.
4. Prédire la demande de la période suivante.
5. Calculer la quantité recommandée.
6. Enregistrer la prévision.

---

### UC16 — Gérer les utilisateurs

**Acteur :** ADMIN  
**Règle :** RG6.  
**Canal :** API ou admin Django. Aucun écran React dédié.

**Comment le faire (admin Django) :**

1. Ouvrir `http://127.0.0.1:8000/admin/`.
2. Se connecter avec le compte ADMIN.
3. Ouvrir **Utilisateurs**.
4. Créer, modifier ou désactiver un compte, en lui attribuant un seul rôle.

**Comment le faire (API) :**

- lister : `GET /api/users/`
- créer : `POST /api/users/` avec `email`, `password`, `first_name`, `last_name`, `role`
- modifier : `PATCH /api/users/{id}/`
- supprimer : `DELETE /api/users/{id}/`

Un magasinier ou un gestionnaire reçoit un refus d’accès.

---

### UC17 — Créer, modifier ou supprimer un produit

**Acteurs :** ADMIN, GESTIONNAIRE  
**Règles :** RG1, RG5.  
**Canal :** API ou admin Django. L’écran Catalogue permet la consultation et l’import CSV.

**Comment le faire (API) :**

1. S’authentifier en ADMIN ou GESTIONNAIRE.
2. Créer d’abord la catégorie et le fournisseur si besoin (UC18, UC19).
3. `POST /api/products/` avec `nom`, `reference`, `prix`, `quantite`, `seuil_min`, `categorie`, `fournisseur`.
4. Modifier avec `PATCH /api/products/{id}/`.
5. Supprimer avec `DELETE /api/products/{id}/`.

Le magasinier peut lire le catalogue. Toute écriture est refusée.

---

### UC18 — Gérer les catégories

**Acteurs :** lecture pour tous les connectés ; écriture pour ADMIN et GESTIONNAIRE.  
**Canal :** API ou admin Django.

**API :** `/api/products/categories/`  
Champs : `nom`, `description`. Le nom est unique.

---

### UC19 — Gérer les fournisseurs

**Acteurs :** lecture pour tous les connectés ; écriture pour ADMIN et GESTIONNAIRE.  
**Canal :** API ou admin Django.

**API :** `/api/products/suppliers/`  
Champs : `nom`, `email`, `telephone`, `adresse`, `ville`.

---

### UC20 — Créer et consulter une commande

**Acteurs :** tous les utilisateurs authentifiés  
**Canal :** API ou admin Django. Aucun écran React dédié. Le seed crée déjà des commandes d’exemple.

**Comment le faire :**

1. `GET /api/stock/orders/` pour lister.
2. `POST /api/stock/orders/` avec `produit`, `fournisseur`, `quantite`.
3. Le statut initial est `EN_ATTENTE`. Les statuts possibles sont `BROUILLON`, `EN_ATTENTE`, `VALIDEE`, `LIVREE`, `ANNULEE`.

---

### UC21 — Valider une commande

**Acteurs :** ADMIN, GESTIONNAIRE  
**Règle :** RG4.  
**Canal :** API.

**Comment le faire :**

1. S’authentifier en ADMIN ou GESTIONNAIRE.
2. Appeler `POST /api/stock/orders/{id}/validate/`.
3. La commande passe à `VALIDEE`.

**Refus :**

- magasinier : accès interdit ;
- commande déjà validée, livrée ou annulée : erreur 400.

---

### UC22 — Consulter les prévisions enregistrées

**Acteurs :** tous les utilisateurs authentifiés en lecture ; écriture ADMIN / GESTIONNAIRE.  
**Canal :** API.

**API :** `GET /api/forecast/`  
Chaque ligne contient `produit`, `periode`, `quantite_prevue`.

L’écran **Prévisions IA** s’appuie surtout sur `/api/forecast/recommendations/`, qui calcule puis enregistre ces lignes.

---

## 8. Parcours types

### Parcours magasinier — sortie de stock

1. Se connecter avec `magasinier@smartinventory.ma`.
2. Ouvrir **Mouvements**.
3. Enregistrer une **SORTIE**.
4. Vérifier le journal et le nouveau stock dans **Catalogue**.
5. Si le stock atteint le seuil, une alerte apparaît dans **Alertes**.

### Parcours gestionnaire — alerte et réapprovisionnement

1. Se connecter avec `gestionnaire@smartinventory.ma`.
2. Consulter les alertes actives et en marquer une comme traitée après action.
3. Importer un CSV si le catalogue doit être mis à jour.
4. Ouvrir **Prévisions IA**, choisir semaine ou mois, puis lire la quantité recommandée (RG7).

### Parcours administrateur — contrôle complet

1. Se connecter avec `admin@smartinventory.ma`.
2. Parcourir tableau de bord, catalogue, mouvements, alertes et prévisions.
3. Gérer les comptes dans l’admin Django ou via `/api/users/`.
4. Valider une commande via `/api/stock/orders/{id}/validate/`.

---

## 9. Correspondance écrans / API

| Écran React | Actions utilisateur | Endpoints |
|---|---|---|
| Connexion | Saisie email / mot de passe | `POST /api/auth/token/`, `GET /api/auth/me/` |
| Tableau de bord | Lecture KPI et graphiques | produits, mouvements, alertes, recommandations |
| Catalogue | Recherche, vues, import CSV | `GET /api/products/`, `POST /api/products/import-csv/` |
| Mouvements | Saisie et filtres | `GET/POST /api/stock/movements/` |
| Alertes | Filtres et traitement | `GET /api/alerts/`, `POST /api/alerts/{id}/traiter/` |
| Prévisions IA | Semaine / mois, détail modèles | `GET /api/forecast/recommendations/` |

---

## 10. Limites fonctionnelles actuelles

Ces points font partie de l’état réel du projet. Ils aident à rédiger le dossier d’analyse sans attribuer au système des écrans qui n’existent pas encore.

- La création et la modification unitaires d’un produit, d’une catégorie, d’un fournisseur ou d’un utilisateur se font par l’API ou l’admin Django.
- Les commandes existent en base et en API, avec validation RG4, sans page React.
- Un mouvement de type `TRANSFERT` est historisé ; il ne modifie pas la quantité en stock.
- L’écran Prévisions IA est masqué pour le magasinier.

---

## 11. Glossaire

| Terme | Sens |
|---|---|
| Seuil minimum | Quantité en dessous de laquelle le produit est considéré en stock critique |
| Entrée | Réception qui augmente le stock |
| Sortie | Consommation ou livraison qui diminue le stock |
| Transfert | Mouvement tracé entre emplacements, sans variation de quantité dans l’implémentation actuelle |
| MAPE | Erreur moyenne en pourcentage du modèle de prévision |
| RMSE | Erreur quadratique moyenne du modèle de prévision |
| JWT | Jeton d’authentification envoyé à chaque appel API après connexion |
