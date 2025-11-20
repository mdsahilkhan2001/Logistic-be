from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
	class Roles(models.TextChoices):
		ADMIN = 'admin', 'Admin'
		BUYER = 'buyer', 'Buyer'
		DESIGNER = 'designer', 'Designer'
		SALESMAN = 'salesman', 'Sales'
		SELLER = 'seller', 'Seller'

	role = models.CharField(
		max_length=20,
		choices=Roles.choices,
		default=Roles.ADMIN,
	)
	phone = models.CharField(max_length=32, blank=True)
	company_name = models.CharField(max_length=255, blank=True)
	timezone = models.CharField(max_length=64, blank=True)
	address = models.TextField(blank=True)
	profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)

	def __str__(self) -> str:
		return f"{self.username} ({self.role})"

# Create your models here.
