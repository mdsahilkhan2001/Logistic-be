from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Document
from .serializers import DocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
	queryset = Document.objects.all().select_related('order', 'lead')
	serializer_class = DocumentSerializer
	permission_classes = [permissions.IsAuthenticated]
	filterset_fields = ['doc_type', 'order', 'lead']
	search_fields = ['title']
	ordering = ['-created_at']


class OrderDocumentView(generics.ListAPIView):
	serializer_class = DocumentSerializer
	permission_classes = [permissions.IsAuthenticated]

	def get_queryset(self):
		order_id = self.kwargs['order_id']
		return Document.objects.filter(order_id=order_id).order_by('-created_at')


class DocumentDownloadView(APIView):
	permission_classes = [permissions.IsAuthenticated]

	def get(self, request, doc_type, pk):
		normalized_type = doc_type.replace('-', '_')
		document = get_object_or_404(Document, doc_type=normalized_type, pk=pk)

		if document.file:
			return FileResponse(document.file.open('rb'), as_attachment=True, filename=document.file.name.split('/')[-1])

		content = document.body or 'Document is being prepared.'
		response = HttpResponse(content, content_type='text/plain')
		response['Content-Disposition'] = f'attachment; filename={document.filename}'
		return response


class LatestDocumentsSummary(APIView):
	permission_classes = [permissions.IsAuthenticated]

	def get(self, request):
		data = {
			doc_type: DocumentSerializer(
				Document.objects.filter(doc_type=doc_type).order_by('-created_at')[:5],
				many=True,
			).data
			for doc_type, _ in Document.DocType.choices
		}
		return Response(data)
