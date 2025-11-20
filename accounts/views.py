from django.contrib.auth import get_user_model
from rest_framework import permissions, status, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import (
	CustomTokenObtainPairSerializer,
	RegisterSerializer,
	UserSerializer,
)

User = get_user_model()


class RegisterView(APIView):
	permission_classes = [permissions.AllowAny]
	parser_classes = [JSONParser, FormParser, MultiPartParser]

	def post(self, request, *args, **kwargs):
		serializer = RegisterSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		user = serializer.save()
		return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class CustomTokenObtainPairView(TokenObtainPairView):
	serializer_class = CustomTokenObtainPairSerializer


class UserViewSet(viewsets.ModelViewSet):
	queryset = User.objects.all().order_by('-date_joined')
	serializer_class = UserSerializer
	permission_classes = [permissions.IsAdminUser]
	parser_classes = [JSONParser, FormParser, MultiPartParser]

	def get_permissions(self):
		if self.action == 'me':
			return [permissions.IsAuthenticated()]
		return super().get_permissions()

	@action(detail=False, methods=['get', 'patch'], url_path='me', permission_classes=[permissions.IsAuthenticated])
	def me(self, request):
		if request.method == 'PATCH':
			serializer = self.get_serializer(request.user, data=request.data, partial=True)
			serializer.is_valid(raise_exception=True)
			serializer.save()
		else:
			serializer = self.get_serializer(request.user)
		return Response(serializer.data)

	@action(detail=False, methods=['post'], url_path='change-password', permission_classes=[permissions.IsAuthenticated])
	def change_password(self, request):
		"""Endpoint for authenticated user to change password."""
		current_password = request.data.get('current_password')
		new_password = request.data.get('new_password')
		if not current_password or not new_password:
			return Response({'detail': 'current_password and new_password required'}, status=400)
		if not request.user.check_password(current_password):
			return Response({'detail': 'Current password incorrect'}, status=400)
		request.user.set_password(new_password)
		request.user.save()
		return Response({'detail': 'Password updated successfully'}, status=200)
