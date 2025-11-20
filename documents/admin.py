from django.contrib import admin

from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
	list_display = ('title', 'doc_type', 'order', 'lead', 'created_at')
	list_filter = ('doc_type', 'created_at')
