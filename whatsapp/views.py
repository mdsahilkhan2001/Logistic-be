from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WhatsAppMessage
from .serializers import WhatsAppMessageSerializer


class WhatsAppSendMessageView(APIView):
	permission_classes = [permissions.IsAuthenticated]

	def post(self, request):
		payload = {
			'phone_number': request.data.get('phone_number'),
			'message': request.data.get('message'),
			'order': request.data.get('order_id'),
			'status': 'sent',
			'response_payload': {'provider': 'mock', 'status': 'queued'},
		}
		serializer = WhatsAppMessageSerializer(data=payload)
		serializer.is_valid(raise_exception=True)
		message = serializer.save()
		return Response(WhatsAppMessageSerializer(message).data, status=status.HTTP_201_CREATED)


class WhatsAppSendDocumentView(APIView):
	permission_classes = [permissions.IsAuthenticated]

	def post(self, request):
		payload = {
			'phone_number': request.data.get('phone_number'),
			'message': request.data.get('message') or 'Document shared via dashboard',
			'order': request.data.get('order_id'),
			'document_url': request.data.get('document_url'),
			'filename': request.data.get('filename'),
			'status': 'sent',
			'response_payload': {'provider': 'mock', 'status': 'queued'},
		}
		serializer = WhatsAppMessageSerializer(data=payload)
		serializer.is_valid(raise_exception=True)
		message = serializer.save()
		return Response(WhatsAppMessageSerializer(message).data, status=status.HTTP_201_CREATED)


class WhatsAppHistoryView(generics.ListAPIView):
	serializer_class = WhatsAppMessageSerializer
	permission_classes = [permissions.IsAuthenticated]

	def get_queryset(self):
		order_id = self.kwargs.get('order_id')
		queryset = WhatsAppMessage.objects.all().order_by('-created_at')
		if order_id:
			queryset = queryset.filter(order_id=order_id)
		return queryset
