from django.contrib import admin
from .models import *
 

admin.site.register(Sender)
admin.site.register(Recipient)
admin.site.register(Courier)
admin.site.register(Info)
admin.site.register(State)
admin.site.register(PricingRule)