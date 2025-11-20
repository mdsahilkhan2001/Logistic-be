from django.db import models


class WhatsAppMessage(models.Model):
	order = models.ForeignKey(
		'orders.Order',
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='whatsapp_messages',
	)
	phone_number = models.CharField(max_length=32)
	message = models.TextField()
	document_url = models.URLField(blank=True)
	filename = models.CharField(max_length=255, blank=True)
	status = models.CharField(max_length=32, default='sent')
	response_payload = models.JSONField(default=dict, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self) -> str:
		return f"WhatsApp to {self.phone_number} at {self.created_at:%Y-%m-%d %H:%M}"

# Create your models here.
