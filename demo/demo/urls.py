from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

import store.views
import store.api_views

urlpatterns = [
    path('api/v1/products/', store.api_views.ProductListAPI.as_view(), name='api-product-list'),
    path('api/v1/products/new', store.api_views.ProductCreateAPI.as_view(), name='api-product-create'),
    path('api/v1/products/<int:id>/delete', store.api_views.ProductDeleteAPI.as_view(), name='api-product-delete'),
    path('api/v1/products/<int:id>/', store.api_views.ProductDetailAPI.as_view(), name='api-product-detail'),
    path('api/v1/products/<int:id>/update', store.api_views.ProductUpdateAPI.as_view(), name='api-product-update'),
    path('api/v1/products/<int:id>/rud', store.api_views.ProductRetrieveUpdateDestroyAPI.as_view(), name='api-product-rud'),
    path('api/v1/products/<int:id>/stats', store.api_views.ProductStatsAPI.as_view(), name='api-product-stats'),

    path('admin/', admin.site.urls),
    path('products/<int:id>/', store.views.show, name='show-product'),
    path('cart/', store.views.cart, name='shopping-cart'),
    path('', store.views.index, name='list-products'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
