from django.contrib import admin

from .models import DesignAsset, Order, ProductionUpdate, QualityCheck, Shipment


class DesignAssetInline(admin.TabularInline):
	model = DesignAsset
	extra = 0


class ProductionUpdateInline(admin.TabularInline):
	model = ProductionUpdate
	extra = 0


class ShipmentInline(admin.TabularInline):
	model = Shipment
	extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
	list_display = ('id', 'product_name', 'status', 'buyer', 'designer', 'progress', 'created_at')
	list_filter = ('status', 'created_at')
	search_fields = ('product_name', 'buyer__username', 'designer__username')
	inlines = [DesignAssetInline, ProductionUpdateInline, ShipmentInline]


@admin.register(QualityCheck)
class QualityCheckAdmin(admin.ModelAdmin):
	list_display = ('order', 'status', 'passed', 'created_at')


@admin.register(DesignAsset)
class DesignAssetAdmin(admin.ModelAdmin):
	list_display = ('order', 'uploaded_by', 'uploaded_at')


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
	list_display = ('order', 'shipping_partner', 'status', 'created_at')
