from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Lead
from .serializers import CostingSerializer, LeadSerializer, ProformaInvoiceSerializer


class LeadViewSet(viewsets.ModelViewSet):
	queryset = Lead.objects.all().select_related('owner')
	serializer_class = LeadSerializer
	permission_classes = [permissions.IsAuthenticated]
	filterset_fields = ['status', 'priority']
	search_fields = ['buyer_name', 'company_name', 'email', 'phone']
	ordering = ['-created_at']

	def get_queryset(self):
		queryset = super().get_queryset()
		user = self.request.user
		if getattr(user, 'role', None) == 'buyer':
			return queryset.filter(owner=user)
		return queryset

	def perform_create(self, serializer):
		serializer.save(owner=self.request.user)

	@action(detail=True, methods=['post'])
	def costing(self, request, pk=None):
		lead = self.get_object()
		serializer = CostingSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		costing = serializer.save(lead=lead, created_by=request.user)
		return Response(CostingSerializer(costing).data, status=status.HTTP_201_CREATED)

	@action(detail=True, methods=['post'], url_path='generate-pi')
	def generate_pi(self, request, pk=None):
		from documents.models import Document

		lead = self.get_object()
		data = request.data.copy()
		data.setdefault('total_amount', lead.target_price or 0)
		data.setdefault('currency', lead.target_currency)
		data['pi_number'] = data.get('pi_number') or f"PI-{lead.id}-{timezone.now().strftime('%Y%m%d%H%M%S')}"

		serializer = ProformaInvoiceSerializer(data=data)
		serializer.is_valid(raise_exception=True)
		pi = serializer.save(lead=lead, created_by=request.user)

		Document.objects.create(
			lead=lead,
			title=f"Proforma Invoice {pi.pi_number}",
			doc_type=Document.DocType.PI,
			related_object_id=pi.id,
			metadata={'currency': pi.currency, 'total_amount': str(pi.total_amount)},
			body=(
				f"Proforma Invoice {pi.pi_number}\n"
				f"Buyer: {lead.buyer_name}\n"
				f"Amount: {pi.total_amount} {pi.currency}\n"
				f"Terms: {pi.terms}"
			),
		)

		return Response(ProformaInvoiceSerializer(pi).data, status=status.HTTP_201_CREATED)
