from django.db import models


class Document(models.Model):
	class DocType(models.TextChoices):
		PI = 'pi', 'Proforma Invoice'
		INVOICE = 'invoice', 'Invoice'
		PACKING_LIST = 'packing_list', 'Packing List'
		QC = 'qc', 'Quality Check'

	order = models.ForeignKey(
		'orders.Order',
		on_delete=models.CASCADE,
		related_name='documents',
		null=True,
		blank=True,
	)
	lead = models.ForeignKey(
		'leads.Lead',
		on_delete=models.CASCADE,
		related_name='documents',
		null=True,
		blank=True,
	)
	title = models.CharField(max_length=255)
	doc_type = models.CharField(max_length=32, choices=DocType.choices)
	file = models.FileField(upload_to='documents/', blank=True, null=True)
	body = models.TextField(blank=True)
	metadata = models.JSONField(default=dict, blank=True)
	related_object_id = models.PositiveIntegerField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self) -> str:
		return f"{self.get_doc_type_display()} - {self.title}"

	@property
	def filename(self) -> str:
		return f"{self.doc_type}-{self.pk}.txt"

# Create your models here.
