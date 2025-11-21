from django.contrib import admin
from django.utils.html import format_html
from django.templatetags.static import static
from import_export.admin import ImportExportModelAdmin
from adminsortable2.admin import SortableAdminMixin
from .models import Category, Product, Order, Comment, Contact


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'product', 'quantity', 'created_at']
    search_fields = ['name', 'phone', 'product__name']
    list_filter = ['product', 'created_at']


class ProductInline(admin.StackedInline):
    model = Product
    extra = 2

@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin):
    list_display = ['id', 'title', 'get_products_count']
    inlines = [ProductInline]

    def get_products_count(self, obj):
        return obj.products.count()
    get_products_count.short_description = 'All Products'



@admin.register(Product)
class ProductAdmin(SortableAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'price', 'category', 'is_stock', 'get_image']
    list_filter = ['category', 'updated_at']
    search_fields = ['name']

    def get_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="80" height="80" />', obj.image.url)
        return format_html('<img src="{}" width="80" height="80" />', static('app/images/not_found_image.avif'))
    get_image.short_description = 'Image'

    def is_stock(self, obj):
        return obj.stock > 0
    is_stock.boolean = True
    is_stock.short_description = 'In Stock'




@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'product', 'rating', 'is_handle', 'created_at']
    list_filter = ['rating', 'is_handle', 'created_at']
    search_fields = ['name', 'email', 'message']
    actions = ['mark_as_handled']

    def mark_as_handled(self, request, queryset):
        updated = queryset.update(is_handle=True)
        self.message_user(request, f"{updated} comment(s) marked as handled.")
    mark_as_handled.short_description = 'Mark selected comments as handled'


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'created_at']
    search_fields = ['name', 'email']
