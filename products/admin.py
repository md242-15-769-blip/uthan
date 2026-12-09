from django.contrib import admin
from .models import Order, Product, Review


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "seller", "category", "price", "stock", "district", "created_at")
    list_filter = ("category", "district", "created_at")
    search_fields = ("title", "description", "seller__username", "district")
    list_editable = ("price", "stock")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "buyer", "quantity", "total_price", "status", "phone", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("product__title", "buyer__username", "phone", "delivery_address")
    list_editable = ("status",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("product__title", "user__username", "comment")