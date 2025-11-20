from rest_framework import serializers

from .models import Costing, Lead, ProformaInvoice


class CostingSerializer(serializers.ModelSerializer):
    total_cost = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = Costing
        fields = '__all__'
        read_only_fields = ['id', 'lead', 'created_at', 'created_by', 'total_cost']


class ProformaInvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProformaInvoice
        fields = '__all__'
        read_only_fields = ['id', 'lead', 'issue_date', 'created_at', 'created_by']


class LeadSerializer(serializers.ModelSerializer):
    costings = CostingSerializer(many=True, read_only=True)
    proforma_invoices = ProformaInvoiceSerializer(many=True, read_only=True)

    class Meta:
        model = Lead
        fields = '__all__'
        read_only_fields = ['id', 'owner', 'created_at', 'updated_at']
