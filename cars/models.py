from django.db import models

from users.models import User

FUELTYPE_CHOICES = [
    ('Gasoline', 'gasoline'),
    ('Ethanol', 'ethanol'),
    ('Flex', 'flex'),
    ('Diesel', 'diesel'),
    ('Eletric', 'electric'),
    ('Hybrid', 'hybrid'),
]

TRANSMISSIONTYPE_CHOICES = [
    ('Manual', 'manual'),
    ('Automatic', 'automatic'),
    ('Semi_automatic', 'semi_automatic'),
    ('CVT', 'cvt'),
]


class Brand(models.Model):
    name = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Car(models.Model):
    model = models.CharField(max_length=200)
    factory_year = models.IntegerField(blank=True, null=True)
    model_year = models.IntegerField(blank=True, null=True)
    color = models.CharField(max_length=30)
    plate = models.CharField(max_length=10, blank=True, null=True)

    fuel_type = models.CharField(
        max_length=50,
        choices=FUELTYPE_CHOICES,
    )
    transmission = models.CharField(
        max_length=50,
        choices=TRANSMISSIONTYPE_CHOICES,
    )

    price = models.FloatField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_available = models.BooleanField(default=True)

    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    brand = models.ForeignKey(
        Brand, on_delete=models.PROTECT, related_name='car_brand'
    )
    owner = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name='car_owner'
    )
