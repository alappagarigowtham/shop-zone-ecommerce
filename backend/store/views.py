from decimal import Decimal
from django.db import transaction
from django.db.models import F, Q
from rest_framework import generics, permissions, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Category, Product, CartItem, Order, OrderItem
from .serializers import CategorySerializer, ProductSerializer, RegisterSerializer, CartItemSerializer, OrderSerializer

class CategoryList(generics.ListAPIView):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer
    queryset = Product.objects.filter(is_active=True).select_related("category").order_by("name")
    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.query_params.get("search")
        category = self.request.query_params.get("category")
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))
        if category:
            qs = qs.filter(category__slug=category)
        return qs

@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "username": user.username}, status=status.HTTP_201_CREATED)

@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login(request):
    from django.contrib.auth import authenticate
    user = authenticate(username=request.data.get("username"), password=request.data.get("password"))
    if not user:
        return Response({"detail": "Invalid username or password."}, status=400)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "username": user.username})

@api_view(["GET"])
def cart(request):
    items = CartItem.objects.filter(user=request.user).select_related("product", "product__category")
    return Response(CartItemSerializer(items, many=True).data)

@api_view(["POST"])
def add_cart_item(request):
    product_id = request.data.get("product_id")
    try:
        quantity = int(request.data.get("quantity", 1))
        if quantity < 1: raise ValueError()
        product = Product.objects.get(pk=product_id, is_active=True)
    except (ValueError, TypeError, Product.DoesNotExist):
        return Response({"detail": "Valid product_id and positive quantity are required."}, status=400)
    if quantity > product.stock:
        return Response({"detail": "Requested quantity exceeds available stock."}, status=400)
    item, created = CartItem.objects.get_or_create(user=request.user, product=product, defaults={"quantity": quantity})
    if not created:
        item.quantity += quantity
        if item.quantity > product.stock:
            return Response({"detail": "Requested quantity exceeds available stock."}, status=400)
        item.save()
    return Response(CartItemSerializer(item).data, status=201 if created else 200)

@api_view(["PATCH", "DELETE"])
def cart_item_detail(request, pk):
    try: item = CartItem.objects.get(pk=pk, user=request.user)
    except CartItem.DoesNotExist: return Response(status=404)
    if request.method == "DELETE":
        item.delete()
        return Response(status=204)
    try: quantity = int(request.data.get("quantity"))
    except (TypeError, ValueError): return Response({"detail": "Quantity must be a positive integer."}, status=400)
    if quantity < 1: return Response({"detail": "Quantity must be positive."}, status=400)
    if quantity > item.product.stock: return Response({"detail": "Quantity exceeds stock."}, status=400)
    item.quantity = quantity
    item.save()
    return Response(CartItemSerializer(item).data)

@api_view(["POST"])
def checkout(request):
    address = str(request.data.get("shipping_address", "")).strip()
    if len(address) < 10:
        return Response({"detail": "Provide a complete shipping_address (at least 10 characters)."}, status=400)
    items = list(CartItem.objects.filter(user=request.user).select_related("product"))
    if not items: return Response({"detail": "Your cart is empty."}, status=400)
    with transaction.atomic():
        for item in items:
            product = Product.objects.select_for_update().get(pk=item.product_id)
            if product.stock < item.quantity:
                return Response({"detail": f"Insufficient stock for {product.name}."}, status=400)
        order = Order.objects.create(
            user=request.user, shipping_address=address,
            payment_method="demo", payment_status="paid_demo",
            total=sum((i.product.price * i.quantity for i in items), Decimal("0.00"))
        )
        for item in items:
            product = Product.objects.select_for_update().get(pk=item.product_id)
            product.stock = F("stock") - item.quantity
            product.save(update_fields=["stock"])
            OrderItem.objects.create(order=order, product=product, product_name=product.name,
                                     unit_price=product.price, quantity=item.quantity)
        CartItem.objects.filter(user=request.user).delete()
    return Response(OrderSerializer(order).data, status=201)

@api_view(["GET"])
def orders(request):
    qs = Order.objects.filter(user=request.user).prefetch_related("items").order_by("-created_at")
    return Response(OrderSerializer(qs, many=True).data)

@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def health(request):
    return Response({"status": "ok", "service": "shopzone-api"})
