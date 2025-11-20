from django.contrib import admin

from .models import WhatsAppMessage


@admin.register(WhatsAppMessage)
class WhatsAppMessageAdmin(admin.ModelAdmin):
	list_display = ('phone_number', 'status', 'order', 'created_at')
	search_fields = ('phone_number', 'message')
