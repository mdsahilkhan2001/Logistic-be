from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, WishlistViewSet

router = DefaultRouter()
router.register('products', ProductViewSet, basename='product')
router.register('wishlist', WishlistViewSet, basename='wishlist')

urlpatterns = router.urls