from django.conf import settings
from django.db import models

from leads.models import Lead


class Order(models.Model):
	class Status(models.TextChoices):
		PENDING = 'pending', 'Pending'
		PRODUCTION = 'production', 'Production'
		QC = 'qc', 'Quality Check'
		SHIPPED = 'shipped', 'Shipped'
		DELIVERED = 'delivered', 'Delivered'

	lead = models.ForeignKey(Lead, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
	buyer = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='buyer_orders',
	)
	designer = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='designer_orders',
	)
	sales_rep = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='sales_orders',
	)
	product_name = models.CharField(max_length=255)
	quantity = models.PositiveIntegerField(default=0)
	total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
	currency = models.CharField(max_length=8, default='USD')
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
	progress = models.PositiveIntegerField(default=0)
	delivery_date = models.DateField(null=True, blank=True)
	notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self) -> str:
		return f"Order #{self.pk} - {self.product_name}"


class DesignAsset(models.Model):
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='design_assets')
	file = models.FileField(upload_to='designs/', blank=True, null=True)
	design_url = models.URLField(blank=True)
	description = models.CharField(max_length=255, blank=True)
	uploaded_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		related_name='design_assets',
	)
	uploaded_at = models.DateTimeField(auto_now_add=True)


class ProductionUpdate(models.Model):
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='production_updates')
	stage = models.CharField(max_length=255)
	progress = models.PositiveIntegerField(default=0)
	details = models.TextField(blank=True)
	updated_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		related_name='production_updates',
	)
	updated_at = models.DateTimeField(auto_now=True)


class QualityCheck(models.Model):
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='quality_checks')
	inspector = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		related_name='qc_reports',
	)
	status = models.CharField(max_length=50, default='pending')
	issues_found = models.TextField(blank=True)
	passed = models.BooleanField(default=False)
	report_url = models.URLField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)


class Shipment(models.Model):
	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='shipments')
	shipping_partner = models.CharField(max_length=255)
	tracking_number = models.CharField(max_length=128, blank=True)
	departure_date = models.DateField(null=True, blank=True)
	arrival_date = models.DateField(null=True, blank=True)
	status = models.CharField(max_length=50, default='preparing')
	documents_url = models.URLField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
