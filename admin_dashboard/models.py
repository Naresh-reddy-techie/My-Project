from django.db import models
from django.utils.text import slugify
# Create your models here.


from django.db import models

class CompanyInfo(models.Model):
    name = models.CharField(max_length=255, help_text="Company name")
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    tagline = models.CharField(max_length=255, blank=True, null=True)
    address_line_1 = models.CharField(max_length=255, blank=True, null=True)
    address_line_2 = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    pincode = models.CharField(max_length=20, blank=True, null=True)
    phone = models.CharField(max_length=30, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # For multi-company support, you could add:
    # company_code = models.CharField(max_length=50, unique=True, blank=True, null=True)

    def __str__(self):
        return self.name



class Category(models.Model):
    name = models.CharField(max_length=100,unique=True)
    slug = models.SlugField(unique=True,blank=True,null=True)

    def save(self,*args,**kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args,**kwargs)

    def __str__(self):
        return self.name
    
    
from django.urls import reverse

class Product(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    category = models.ForeignKey(Category,on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=8,decimal_places=2)
    size = models.CharField(max_length=50, default='N/A', help_text='e.g. 500 ml, 1 kg, 1 piece')
    stock_available = models.PositiveIntegerField(default=0)
    slug = models.SlugField(unique=True,blank=True,null=True)
    is_active = models.BooleanField(default=True)
    discount_price = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.name
    
    def save(self,*args,**kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args,**kwargs)

    def get_absolute_url(self):
        return reverse('edit_product', kwargs={'slug': self.slug})


class ProductImage(models.Model):
    product = models.ForeignKey(Product,on_delete=models.CASCADE,related_name='product_images' )
    image = models.ImageField(upload_to='product_images/')

    def __str__(self):
        return f"{self.product.name} Image"
#============================================================


from django.db import models

class ServiceablePincode(models.Model):
    pin = models.CharField(max_length=6, unique=True)
    area_name = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.pin} - {self.area_name}" if self.area_name else self.pin


class DeliveryHub(models.Model):
    name = models.CharField(max_length=100)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    max_delivery_radius_km = models.PositiveIntegerField(default=60)  # in kilometers

    def __str__(self):
        return self.name

class ShippingCost(models.Model):
    delivery_hub = models.ForeignKey(DeliveryHub, related_name='shipping_costs', on_delete=models.CASCADE)
    min_distance_km = models.PositiveIntegerField()  # Minimum distance in km (e.g., 0 km)
    max_distance_km = models.PositiveIntegerField()  # Maximum distance in km (e.g., 10 km)
    cost = models.DecimalField(max_digits=10, decimal_places=2)  # Shipping cost for this range (e.g., ₹20)

    class Meta:
        unique_together = ('delivery_hub', 'min_distance_km', 'max_distance_km')

    def __str__(self):
        return f"Shipping cost for {self.min_distance_km}-{self.max_distance_km} km: ₹{self.cost}"

#=========================================================================
