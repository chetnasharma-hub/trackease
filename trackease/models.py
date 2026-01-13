from django.db import models
import datetime
from decimal import Decimal

class State(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    latitude = models.FloatField( null=True, blank=True)
    longitude = models.FloatField(
        null=True, blank=True)
    def __str__(self):
        return self.name



class Sender(models.Model):
    sender_name = models.CharField(max_length=100)
    sender_branch = models.ForeignKey(State,on_delete=models.PROTECT)
    sender_address = models.CharField(max_length=250)
    sender_contact =  models.EmailField(max_length=100)  
    sender_pincode = models.CharField(max_length=10)

    def __str__(self):
        return self.sender_name


class Recipient(models.Model):
    recipient_name = models.CharField(max_length=100)
    recipient_branch = models.ForeignKey(State,on_delete=models.PROTECT)
    recipient_address = models.CharField(max_length=250)
    recipient_contact =  models.EmailField(max_length=100)
    recipient_pincode = models.CharField(max_length=10)

    def __str__(self):
        return self.recipient_name

class Info(models.Model):
    
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=250)
    email = models.EmailField(max_length=100)
    name = models.CharField(max_length=100, null=True, blank=True, default='')
    profile_pic = models.ImageField(upload_to='pp_image/', null=True, blank=True)
    phone_number = models.CharField(max_length=15 , null=True, blank=True, default='') 
    def __str__(self):
        return self.username


class Courier(models.Model):

    title = models.CharField(max_length=100)
    courier_image = models.ImageField(upload_to='courier_image/', null=True, blank=True)

    description = models.CharField(max_length=1000)
    courier_ref_id = models.CharField(max_length=20, unique=True, blank=True)
    sender = models.ForeignKey(Sender, related_name='couriers', on_delete=models.PROTECT, null=False, blank=False)
    recipient = models.ForeignKey(Recipient, related_name='couriers', on_delete=models.PROTECT, null=False, blank=False)
    DELIVERY_TYPE_CHOICES = [
        ('standard', 'Standard'),
        ('express', 'Express'),
        ('same_day', 'Same Day'),
    ]

    delivery_type = models.CharField( max_length=20, choices=DELIVERY_TYPE_CHOICES, default='standard')
    STATUS_CHOICES = [
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('in_transit', 'In transit'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
    ]        
    
    weight = models.FloatField(help_text="Weight in KG")
    distance_km = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    total_price = models.DecimalField(max_digits=10, decimal_places=2,null=True, blank=True)
    current_location = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)                 
    updated_at = models.DateTimeField(auto_now=True)                     
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='processing')
    
    def save(self, *args, **kwargs):
        if not self.courier_ref_id:
            current_year = datetime.datetime.now().year

           
            last = Courier.objects.filter(
                courier_ref_id__startswith=f"REF{current_year}"
            ).order_by('-id').first()

           
            if last:
                last_num = int(last.courier_ref_id.split('-')[1])
                next_num = last_num + 1
            else:
                next_num = 1

            
            self.courier_ref_id = f"REF{current_year}-{next_num:03d}"

        super().save(*args, **kwargs)
    def status_icon(self):
        icon_map = {
        'processing': 'bi-hourglass-split',
        'shipped': 'bi-box-seam',
        'in_transit': 'bi-truck',
        'out_for_delivery': 'bi-bicycle',
        'delivered': 'bi-check-circle',
    }
        return icon_map.get(self.status, 'bi-hourglass-split')

    def __str__(self):
        return f"{self.courier_ref_id} - {self.title}"

class PricingRule(models.Model):
    DELIVERY_TYPE_CHOICES = [
        ('standard', 'Standard'),
        ('express', 'Express'),
        ('same_day', 'Same Day'),
    ]

    delivery_type = models.CharField(max_length=20, choices=DELIVERY_TYPE_CHOICES)
    base_price = models.DecimalField(max_digits=8, decimal_places=2)
    price_per_km = models.DecimalField(max_digits=6, decimal_places=2)
    price_per_kg = models.DecimalField(max_digits=6, decimal_places=2)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.delivery_type
