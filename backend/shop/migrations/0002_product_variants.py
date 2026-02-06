from django.db import migrations, models
import django.db.models.deletion


def create_variants_and_backfill(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    ProductVariant = apps.get_model("shop", "ProductVariant")
    OrderItem = apps.get_model("shop", "OrderItem")

    product_variant_map = {}
    for product in Product.objects.all():
        variant = ProductVariant.objects.create(
            product=product,
            size=product.size or "عمومی",
            color=product.color or "بدون رنگ",
            stock=product.stock,
            price=product.price,
            is_active=product.is_active,
        )
        product_variant_map[product.id] = variant

    for item in OrderItem.objects.select_related("product"):
        variant = product_variant_map.get(item.product_id)
        if variant:
            item.variant_id = variant.id
            if not item.price:
                item.price = variant.price
            item.save(update_fields=["variant", "price"])


def reverse_variants(apps, schema_editor):
    ProductVariant = apps.get_model("shop", "ProductVariant")
    ProductVariant.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("shop", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="product",
            name="size",
            field=models.CharField(blank=True, max_length=30),
        ),
        migrations.AlterField(
            model_name="product",
            name="color",
            field=models.CharField(blank=True, max_length=30),
        ),
        migrations.CreateModel(
            name="ProductVariant",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("size", models.CharField(max_length=30)),
                ("color", models.CharField(max_length=30)),
                ("stock", models.PositiveIntegerField(default=0)),
                ("price", models.DecimalField(decimal_places=2, max_digits=10)),
                ("is_active", models.BooleanField(default=True)),
                ("product", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="variants", to="shop.product")),
            ],
            options={
                "unique_together": {("product", "size", "color")},
            },
        ),
        migrations.AddField(
            model_name="orderitem",
            name="variant",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="order_items",
                to="shop.productvariant",
            ),
        ),
        migrations.RunPython(create_variants_and_backfill, reverse_variants),
        migrations.AlterField(
            model_name="orderitem",
            name="variant",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="order_items",
                to="shop.productvariant",
            ),
        ),
        migrations.AlterUniqueTogether(
            name="orderitem",
            unique_together={("order", "variant")},
        ),
    ]
