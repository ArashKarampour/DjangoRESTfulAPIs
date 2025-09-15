from django.contrib import admin

# Register your models here.
from store.models import Product, ShoppingCart, ShoppingCartItem

admin.site.register(Product)
admin.site.register(ShoppingCart)
admin.site.register(ShoppingCartItem)