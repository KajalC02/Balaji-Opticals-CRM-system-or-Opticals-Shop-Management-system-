from django.contrib import admin

# Register your models here.
from opticalcrm.models import (contact_lens, lens_solution, customer_order,
                                customer_order_item, customer_prescription,
                                customer_notification)

admin.site.register(contact_lens)
admin.site.register(lens_solution)
admin.site.register(customer_order)
admin.site.register(customer_order_item)
admin.site.register(customer_prescription)
admin.site.register(customer_notification)
