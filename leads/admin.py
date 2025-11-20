from django.contrib import admin

from .models import Costing, Lead, ProformaInvoice


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
	list_display = ('buyer_name', 'company_name', 'status', 'priority', 'created_at')
	list_filter = ('status', 'priority', 'created_at')
	search_fields = ('buyer_name', 'company_name', 'email')


@admin.register(Costing)
class CostingAdmin(admin.ModelAdmin):
	list_display = ('lead', 'currency', 'total_cost', 'created_at')


@admin.register(ProformaInvoice)
class PIAdmin(admin.ModelAdmin):
	list_display = ('pi_number', 'lead', 'total_amount', 'created_at')
