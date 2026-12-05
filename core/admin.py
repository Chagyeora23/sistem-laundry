from django.contrib import admin

from .models import Customer, Order, Promo, Service

admin.site.register(Service)
admin.site.register(Customer)
admin.site.register(Promo)
admin.site.register(Order)
