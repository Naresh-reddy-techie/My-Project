from django.db import models
from django.contrib.auth.models import User
from admin_dashboard.models import Product

# Create your models here.

class CustomerProfile(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='customer_profile')
    phone_number = models.CharField(max_length=10)
   
    def __str__(self):
        return self.user.username


class Address(models.Model):
    customer = models.ForeignKey(CustomerProfile,on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    address_line_1 = models.CharField(max_length=255)
    address_line_2 = models.CharField(max_length=255,blank=True,null=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    pincode = models.CharField(max_length=6)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.user.username} - {self.address_line_1}, {self.city}"
    

class CartItem(models.Model):
    user = models.ForeignKey(User,on_delete = models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_on = models.DateTimeField(auto_now_add=True)

    @property
    def total_price(self):
        return self.product.price * self.quantity
    
    def __str__(self):
        return f"{self.user.username}-{self.product.name}x{self.quantity}"
    
class WishlistItem(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    product = models.ForeignKey(Product,on_delete=models.CASCADE)
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"

#===========================================================

from django.db import models
from django.contrib.auth.models import User
from admin_dashboard.models import Product  # Already used in other models

import uuid

def generate_order_number():
    return f"ORD-{uuid.uuid4().hex[:8].upper()}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    order_number = models.CharField(max_length=20, unique=True, default=generate_order_number)
    address = models.ForeignKey('Address', on_delete=models.SET_NULL, null=True)  # The selected shipping address
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Shipping cost for the order
    total = models.DecimalField(max_digits=10, decimal_places=2)  # Final total after adding all costs

    notes = models.TextField(blank=True, null=True)
    placed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    viewed_by = models.ManyToManyField(User, blank=True, related_name='viewed_orders')


    def __str__(self):
        return f"Order #{self.order_number} by {self.user.username if self.user else 'Guest'}"

    @property
    def is_paid(self):
        """ Check if the order has been paid by checking payment status """
        return self.payments.filter(status='success').exists()

    @property
    def update_total(self):
        """ Dynamically update the total cost based on subtotal, tax, and shipping cost """
        self.total = self.subtotal + self.tax + self.shipping_cost
        self.save()  # Save the updated total
        return self.total




class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)  # price at the time of order

    def get_total(self):
        return self.quantity * self.price

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

