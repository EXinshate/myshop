from django.contrib import admin
from .models import *

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'stock', 'category', 'is_active', 'created_at']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'description']
    list_editable = ['price', 'stock', 'is_active']

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'receiver', 'phone', 'is_default', 'created_at']
    list_filter = ['is_default']
    search_fields = ['receiver', 'phone', 'user__username']

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at']
    search_fields = ['user__username']

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'product', 'quantity', 'subtotal']
    search_fields = ['product__name', 'cart__user__username']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price', 'subtotal']
    
    def subtotal(self, obj):
        return obj.price * obj.quantity
    subtotal.short_description = '小计'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'total_amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order_number', 'user__username', 'receiver_name']
    readonly_fields = ['order_number', 'total_amount', 'created_at', 'updated_at']
    inlines = [OrderItemInline]
    actions = ['make_paid', 'make_shipped', 'make_completed']
    
    def make_paid(self, request, queryset):
        queryset.update(status='paid')
    make_paid.short_description = "标记为已支付"
    
    def make_shipped(self, request, queryset):
        queryset.update(status='shipped')
    make_shipped.short_description = "标记为已发货"
    
    def make_completed(self, request, queryset):
        queryset.update(status='completed')
    make_completed.short_description = "标记为已完成"