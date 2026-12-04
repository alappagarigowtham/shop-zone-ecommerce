from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CategoryList, ProductViewSet, register, login, cart, add_cart_item, cart_item_detail, checkout, orders, health

router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")

urlpatterns = [
    path("health/", health),
    path("categories/", CategoryList.as_view()),
    path("register/", register),
    path("login/", login),
    path("cart/", cart),
    path("cart/items/", add_cart_item),
    path("cart/items/<int:pk>/", cart_item_detail),
    path("checkout/", checkout),
    path("orders/", orders),
    path("", include(router.urls)),
]
