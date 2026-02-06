from django.contrib.auth import get_user_model
from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, serializers, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Category, Order, OrderItem, Product, ProductVariant

User = get_user_model()


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    variants = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id",
            "category",
            "category_name",
            "name",
            "description",
            "price",
            "stock",
            "image",
            "size",
            "color",
            "is_active",
            "variants",
            "created_at",
            "updated_at",
        )

    def get_variants(self, obj: Product) -> list[dict]:
        variants = obj.variants.filter(is_active=True).order_by("size", "color")
        return [
            {
                "id": variant.id,
                "size": variant.size,
                "color": variant.color,
                "stock": variant.stock,
                "price": str(variant.price),
                "is_available": variant.stock > 0,
            }
            for variant in variants
        ]


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    variant_id = serializers.IntegerField(source="variant.id", read_only=True)
    variant_size = serializers.CharField(source="variant.size", read_only=True)
    variant_color = serializers.CharField(source="variant.color", read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = (
            "id",
            "order",
            "product",
            "variant",
            "product_name",
            "variant_id",
            "variant_size",
            "variant_color",
            "quantity",
            "price",
            "subtotal",
        )
        extra_kwargs = {
            "product": {"read_only": True},
        }

    def get_subtotal(self, obj: OrderItem) -> float:
        return obj.subtotal

    def validate_order(self, value: Order) -> Order:
        request = self.context.get("request")
        if request and value.user_id != request.user.id:
            raise serializers.ValidationError("این سفارش متعلق به این کاربر نیست.")
        return value

    def create(self, validated_data: dict) -> OrderItem:
        if "price" not in validated_data and "variant" in validated_data:
            validated_data["price"] = validated_data["variant"].price
        return super().create(validated_data)


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ("id", "user", "status", "created_at", "updated_at", "items", "total")
        read_only_fields = ("user",)

    def get_total(self, obj: Order) -> float:
        return obj.total


class OrderItemCreateSerializer(serializers.ModelSerializer):
    variant = serializers.PrimaryKeyRelatedField(
        queryset=ProductVariant.objects.filter(is_active=True, product__is_active=True)
    )
    quantity = serializers.IntegerField(min_value=1)

    class Meta:
        model = OrderItem
        fields = ("variant", "quantity")


class OrderCreateSerializer(serializers.ModelSerializer):
    items = OrderItemCreateSerializer(many=True)

    class Meta:
        model = Order
        fields = ("id", "status", "created_at", "items")
        read_only_fields = ("id", "status", "created_at")

    def validate_items(self, value: list[dict]) -> list[dict]:
        if not value:
            raise serializers.ValidationError("Order must include at least one item.")
        return value

    def create(self, validated_data: dict) -> Order:
        items_data = validated_data.pop("items", [])
        request = self.context.get("request")
        user = request.user if request else None
        quantities: dict[int, int] = {}
        for item in items_data:
            variant_id = item["variant"].id
            quantities[variant_id] = quantities.get(variant_id, 0) + item["quantity"]

        with transaction.atomic():
            variants = ProductVariant.objects.select_for_update().select_related(
                "product"
            ).filter(
                id__in=quantities.keys()
            )
            variant_map = {variant.id: variant for variant in variants}
            errors: dict[str, str] = {}
            for variant_id, quantity in quantities.items():
                variant = variant_map.get(variant_id)
                if not variant or not variant.is_active or not variant.product.is_active:
                    errors[str(variant_id)] = "Variant is unavailable."
                    continue
                if quantity > variant.stock:
                    errors[str(variant_id)] = (
                        f"Only {variant.stock} left in stock."
                    )
            if errors:
                raise serializers.ValidationError({"items": errors})

            order = Order.objects.create(user=user)
            for variant_id, quantity in quantities.items():
                variant = variant_map[variant_id]
                OrderItem.objects.create(
                    order=order,
                    product=variant.product,
                    variant=variant,
                    quantity=quantity,
                    price=variant.price,
                )
                variant.stock = max(0, variant.stock - quantity)
                variant.save(update_fields=["stock"])

        return order


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def create(self, validated_data: dict) -> User:
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"],
        )


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request) -> Response:
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserRegisterSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    permission_classes = [permissions.AllowAny]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["category", "variants__size", "variants__color"]
    search_fields = ["name", "description", "variants__color"]
    ordering_fields = ["price", "created_at"]

    def get_queryset(self):
        queryset = Product.objects.select_related("category").prefetch_related("variants").order_by("-created_at")
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(is_active=True)

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]


class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .prefetch_related("items__product", "items__variant")
            .order_by("-created_at")
        )

    def get_serializer_class(self):
        if self.action == "create":
            return OrderCreateSerializer
        return OrderSerializer

    def create(self, request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        output = OrderSerializer(order, context=self.get_serializer_context())
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class OrderItemViewSet(viewsets.ModelViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return OrderItem.objects.filter(order__user=self.request.user).select_related(
            "order", "product", "variant"
        )

    def perform_create(self, serializer: OrderItemSerializer) -> None:
        order = serializer.validated_data["order"]
        variant = serializer.validated_data["variant"]
        quantity = serializer.validated_data["quantity"]
        if order.user_id != self.request.user.id:
            raise serializers.ValidationError("Order does not belong to this user.")
        with transaction.atomic():
            variant = ProductVariant.objects.select_for_update().get(pk=variant.id)
            if quantity > variant.stock:
                raise serializers.ValidationError(
                    {"quantity": f"Only {variant.stock} left in stock."}
                )
            serializer.save(price=variant.price, product=variant.product, variant=variant)
            variant.stock = max(0, variant.stock - quantity)
            variant.save(update_fields=["stock"])
