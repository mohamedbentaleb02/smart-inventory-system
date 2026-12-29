from django.db.models.signals import post_save
from django.dispatch import receiver

from alerts.services import synchroniser_alerte_stock
from products.models import Produit


@receiver(post_save, sender=Produit)
def declencher_alerte_seuil(sender, instance, **kwargs):
    synchroniser_alerte_stock(instance)
