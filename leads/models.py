from django.conf import settings
from django.db import models


class Lead(models.Model):
	class Status(models.TextChoices):
		NEW = 'new', 'New'
		CONTACTED = 'contacted', 'Contacted'
		QUALIFIED = 'qualified', 'Qualified'
		CONVERTED = 'converted', 'Converted'
		LOST = 'lost', 'Lost'

	class Priority(models.TextChoices):
		LOW = 'low', 'Low'
		MEDIUM = 'medium', 'Medium'
		HIGH = 'high', 'High'

	owner = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		related_name='leads',
		null=True,
		blank=True,
	)
	buyer_name = models.CharField(max_length=255)
	company_name = models.CharField(max_length=255, blank=True)
	email = models.EmailField(blank=True)
	phone = models.CharField(max_length=50, blank=True)
	status = models.CharField(max_length=32, choices=Status.choices, default=Status.NEW)
	priority = models.CharField(max_length=16, choices=Priority.choices, default=Priority.MEDIUM)
	product_interest = models.CharField(max_length=255, blank=True)
	quantity = models.PositiveIntegerField(default=0)
	target_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
	target_currency = models.CharField(max_length=8, default='USD')
	notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self) -> str:
		return f"{self.buyer_name} - {self.company_name}" if self.company_name else self.buyer_name


class Costing(models.Model):
	lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='costings')
	fabric_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	trims_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	labor_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	logistics_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	other_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	currency = models.CharField(max_length=8, default='USD')
	delivery_estimate = models.CharField(max_length=128, blank=True)
	remarks = models.TextField(blank=True)
	created_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		related_name='created_costings',
		null=True,
		blank=True,
	)
	created_at = models.DateTimeField(auto_now_add=True)

	@property
	def total_cost(self):
		return sum(
			value or 0
			for value in [
				self.fabric_cost,
				self.trims_cost,
				self.labor_cost,
				self.logistics_cost,
				self.other_cost,
			]
		)

	def __str__(self) -> str:
		return f"Costing for Lead #{self.lead_id}"


class ProformaInvoice(models.Model):
	lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='proforma_invoices')
	pi_number = models.CharField(max_length=64, unique=True)
	issue_date = models.DateField(auto_now_add=True)
	total_amount = models.DecimalField(max_digits=12, decimal_places=2)
	currency = models.CharField(max_length=8, default='USD')
	terms = models.TextField(blank=True)
	file = models.FileField(upload_to='pi/', blank=True, null=True)
	created_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		related_name='proforma_invoices',
		null=True,
		blank=True,
	)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self) -> str:
		return self.pi_number

# Create your models here.
