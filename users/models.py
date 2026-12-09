from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        BUYER = "BUYER", "Buyer"
        SELLER = "SELLER", "Seller"

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.BUYER,
    )
    phone = models.CharField(
        max_length=15,
        unique=True,
        null=True,
        blank=True,
        default=None,
        help_text="Bangladeshi phone/WhatsApp number (e.g., 017XXXXXXXX)",
    )
    district = models.CharField(
        max_length=50,
        default="Dhaka",
        help_text="District in Bangladesh (e.g., Dhaka, Khulna, Chattogram)",
    )

    def is_seller(self):
        return self.role == self.Role.SELLER

    def __str__(self):
        return f"{self.username} ({self.get_role_display()} - {self.district})"