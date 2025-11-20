from rest_framework import permissions, status, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.decorators import action
from rest_framework.response import Response

from documents.models import Document
from .models import DesignAsset, Order
from .serializers import (
	DesignAssetSerializer,
	OrderSerializer,
	ProductionUpdateSerializer,
	QualityCheckSerializer,
	ShipmentSerializer,
)


class OrderViewSet(viewsets.ModelViewSet):
	queryset = Order.objects.all().select_related('buyer', 'designer', 'lead')
	serializer_class = OrderSerializer
	permission_classes = [permissions.IsAuthenticated]
	filterset_fields = ['status', 'designer']
	search_fields = ['product_name', 'buyer__username', 'id']
	ordering = ['-created_at']
	parser_classes = (JSONParser, FormParser, MultiPartParser)

	def get_queryset(self):
		queryset = super().get_queryset()
		user = self.request.user
		if getattr(user, 'role', None) == 'buyer':
			return queryset.filter(buyer=user)
		if getattr(user, 'role', None) == 'designer':
			return queryset.filter(designer=user)
		if getattr(user, 'role', None) == 'salesman':
			return queryset.filter(sales_rep=user)
		return queryset

	def perform_create(self, serializer):
		order = serializer.save(sales_rep=self.request.user)

		Document.objects.get_or_create(
			order=order,
			doc_type=Document.DocType.INVOICE,
			defaults={
				'lead': order.lead,
				'title': f"Invoice for Order #{order.pk}",
				'body': f"Invoice for {order.product_name} totaling {order.total_amount} {order.currency}.",
				'metadata': {
					'total_amount': str(order.total_amount),
					'currency': order.currency,
					'buyer': getattr(order.buyer, 'username', ''),
				},
			},
		)

		Document.objects.get_or_create(
			order=order,
			doc_type=Document.DocType.PACKING_LIST,
			defaults={
				'lead': order.lead,
				'title': f"Packing List Order #{order.pk}",
				'body': f"Packing list auto-generated for {order.quantity} units of {order.product_name}.",
				'metadata': {
					'quantity': order.quantity,
					'product_name': order.product_name,
				},
			},
		)

	@action(detail=False, methods=['get'], url_path='designer')
	def designer_orders(self, request):
		queryset = self.get_queryset().filter(designer=request.user)
		serializer = self.get_serializer(queryset, many=True)
		return Response(serializer.data)

	@action(detail=False, methods=['get'], url_path='my')
	def my_orders(self, request):
		queryset = self.get_queryset().filter(buyer=request.user)
		serializer = self.get_serializer(queryset, many=True)
		return Response(serializer.data)

	@action(detail=True, methods=['post'], url_path='upload-design')
	def upload_design(self, request, pk=None):
		order = self.get_object()
		serializer = DesignAssetSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		asset = serializer.save(order=order, uploaded_by=request.user)
		return Response(DesignAssetSerializer(asset).data, status=status.HTTP_201_CREATED)

	@action(detail=True, methods=['patch'], url_path='production')
	def update_production(self, request, pk=None):
		order = self.get_object()
		serializer = ProductionUpdateSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		update = serializer.save(order=order, updated_by=request.user)
		order.status = request.data.get('status', order.status)
		order.progress = request.data.get('progress', order.progress)
		order.save(update_fields=['status', 'progress', 'updated_at'])
		return Response(ProductionUpdateSerializer(update).data)

	@action(detail=True, methods=['post'], url_path='qc')
	def create_qc(self, request, pk=None):
		order = self.get_object()
		serializer = QualityCheckSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		qc = serializer.save(order=order, inspector=request.user)
		order.status = 'qc'
		order.save(update_fields=['status', 'updated_at'])
		Document.objects.create(
			order=order,
			lead=order.lead,
			title=f"QC Report Order #{order.pk}",
			doc_type=Document.DocType.QC,
			related_object_id=qc.id,
			metadata={'passed': qc.passed, 'status': qc.status},
			body=qc.issues_found or 'QC completed with no issues.',
		)
		return Response(QualityCheckSerializer(qc).data, status=status.HTTP_201_CREATED)

	@action(detail=True, methods=['post'], url_path='shipment')
	def create_shipment(self, request, pk=None):
		order = self.get_object()
		serializer = ShipmentSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		shipment = serializer.save(order=order)
		order.status = 'shipped'
		order.save(update_fields=['status', 'updated_at'])
		Document.objects.create(
			order=order,
			lead=order.lead,
			title=f"Packing List Order #{order.pk}",
			doc_type=Document.DocType.PACKING_LIST,
			related_object_id=shipment.id,
			metadata={'tracking_number': shipment.tracking_number},
			body=f"Shipment {shipment.tracking_number or 'TBD'} via {shipment.shipping_partner}.",
		)
		return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)
