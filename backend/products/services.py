import csv
import io
from decimal import Decimal, InvalidOperation

from django.db import transaction
from rest_framework.exceptions import ValidationError

from products.models import Categorie, Fournisseur, Produit


REQUIRED_COLUMNS = {
    "reference",
    "nom",
    "prix",
    "quantite",
    "seuil_min",
    "categorie",
    "fournisseur",
}


def _parse_int(value, field_name, line_number):
    try:
        parsed = int(str(value).strip())
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            {field_name: f"Ligne {line_number} : entier invalide."}
        ) from exc
    if parsed < 0:
        raise ValidationError(
            {field_name: f"Ligne {line_number} : la valeur doit être >= 0 (RG1)."}
        )
    return parsed


def _parse_prix(value, line_number):
    try:
        parsed = Decimal(str(value).strip().replace(",", "."))
    except (InvalidOperation, AttributeError) as exc:
        raise ValidationError(
            {"prix": f"Ligne {line_number} : prix invalide."}
        ) from exc
    if parsed < 0:
        raise ValidationError({"prix": f"Ligne {line_number} : le prix doit être >= 0."})
    return parsed


@transaction.atomic
def importer_produits_csv(uploaded_file):
    if not uploaded_file:
        raise ValidationError({"file": "Aucun fichier CSV fourni."})

    raw = uploaded_file.read()
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8-sig")

    reader = csv.DictReader(io.StringIO(raw))
    if not reader.fieldnames:
        raise ValidationError({"file": "Le fichier CSV est vide ou sans en-tête."})

    headers = {name.strip() for name in reader.fieldnames if name}
    missing = REQUIRED_COLUMNS - headers
    if missing:
        raise ValidationError(
            {"file": f"Colonnes manquantes : {', '.join(sorted(missing))}."}
        )

    created = 0
    updated = 0
    errors = []

    for index, row in enumerate(reader, start=2):
        try:
            reference = (row.get("reference") or "").strip()
            nom = (row.get("nom") or "").strip()
            if not reference or not nom:
                raise ValidationError("reference et nom sont obligatoires.")

            categorie, _ = Categorie.objects.get_or_create(
                nom=(row.get("categorie") or "").strip() or "Non classé"
            )
            fournisseur, _ = Fournisseur.objects.get_or_create(
                nom=(row.get("fournisseur") or "").strip() or "Fournisseur inconnu"
            )
            defaults = {
                "nom": nom,
                "description": (row.get("description") or "").strip(),
                "prix": _parse_prix(row.get("prix"), index),
                "quantite": _parse_int(row.get("quantite"), "quantite", index),
                "seuil_min": _parse_int(row.get("seuil_min"), "seuil_min", index),
                "categorie": categorie,
                "fournisseur": fournisseur,
            }
            _, was_created = Produit.objects.update_or_create(
                reference=reference,
                defaults=defaults,
            )
            if was_created:
                created += 1
            else:
                updated += 1
        except ValidationError as exc:
            errors.append({"ligne": index, "detail": exc.detail if hasattr(exc, "detail") else str(exc)})

    if errors and created == 0 and updated == 0:
        raise ValidationError({"file": "Import CSV impossible.", "errors": errors})

    return {"created": created, "updated": updated, "errors": errors}
