"""
URL configuration for logistic_be project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from accounts.views import CustomTokenObtainPairView, RegisterView, UserViewSet
from catalog.urls import urlpatterns as catalog_urls
from documents.views import (
    DocumentDownloadView,
    DocumentViewSet,
    LatestDocumentsSummary,
    OrderDocumentView,
)
from leads.views import LeadViewSet
from orders.views import OrderViewSet
from whatsapp.views import (
    WhatsAppHistoryView,
    WhatsAppSendDocumentView,
    WhatsAppSendMessageView,
)

router = DefaultRouter()
router.register('users', UserViewSet, basename='user')
router.register('leads', LeadViewSet, basename='lead')
router.register('orders', OrderViewSet, basename='order')
router.register('documents', DocumentViewSet, basename='document')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/', include(catalog_urls)),
    path('api/register/', RegisterView.as_view(), name='register'),
    # Conventional SimpleJWT login endpoint (/api/token/) plus existing /api/login/ for compatibility
    path('api/login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('api/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/documents/order/<int:order_id>/', OrderDocumentView.as_view(), name='documents-by-order'),
    path('api/documents/<str:doc_type>/<int:pk>/download/', DocumentDownloadView.as_view(), name='document-download'),
    path('api/documents/summary/', LatestDocumentsSummary.as_view(), name='documents-summary'),
    path('api/whatsapp/send/', WhatsAppSendMessageView.as_view(), name='whatsapp-send'),
    path('api/whatsapp/send-document/', WhatsAppSendDocumentView.as_view(), name='whatsapp-send-document'),
    path('api/whatsapp/history/<int:order_id>/', WhatsAppHistoryView.as_view(), name='whatsapp-history'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
