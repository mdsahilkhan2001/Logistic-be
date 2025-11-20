from rest_framework import serializers

from .models import DesignAsset, Order, ProductionUpdate, QualityCheck, Shipment


class DesignAssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = DesignAsset
        fields = '__all__'
        read_only_fields = ['id', 'order', 'uploaded_by', 'uploaded_at']


class ProductionUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductionUpdate
        fields = '__all__'
        read_only_fields = ['id', 'order', 'updated_by', 'updated_at']


class QualityCheckSerializer(serializers.ModelSerializer):
    class Meta:
        model = QualityCheck
        fields = '__all__'
        read_only_fields = ['id', 'order', 'inspector', 'created_at']


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = '__all__'
        read_only_fields = ['id', 'order', 'created_at']


class OrderSerializer(serializers.ModelSerializer):
    design_assets = DesignAssetSerializer(many=True, read_only=True)
    production_updates = ProductionUpdateSerializer(many=True, read_only=True)
    quality_checks = QualityCheckSerializer(many=True, read_only=True)
    shipments = ShipmentSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']
