from django import forms
from .models import Category,Product,ServiceablePincode,CompanyInfo

class CompanyInfoForm(forms.ModelForm):
    class Meta:
        model = CompanyInfo
        fields = [
            'name',
            'logo',
            'tagline',
            'address_line_1',
            'address_line_2',
            'city',
            'state',
            'country',
            'pincode',
            'phone',
            'email',
            'website',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company Name'}),
            'logo': forms.ClearableFileInput(attrs={'class': 'form-control-file'}),
            'tagline': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Tagline / Slogan'}),
            'address_line_1': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Address Line 1'}),
            'address_line_2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Address Line 2'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pincode / ZIP'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'website': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Website URL'}),
        }

        def __init__(self, *args, **kwargs):
            super(CompanyInfoForm, self).__init__(*args, **kwargs)
            # You can add custom validation or initial logic if needed
            # Example: If there is an existing logo, show it in the form
            if self.instance and self.instance.logo:
                self.fields['logo'].initial = self.instance.logo


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields=['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter category name'}),
        }

from django import forms
from django.forms import modelformset_factory
from .models import Product, ProductImage

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'description', 'category', 'price',
            'stock_available', 'size', 'is_active', 'discount_price'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Product Name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Product Description'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price in ₹'}),
            'size': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 500 ml, 1 kg, 1 piece'}),
            'stock_available': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Available Quantity'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'discount_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Discounted Price (optional)'}),
        }

from django import forms
from .models import ProductImage

class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image']
        widgets = {
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'})
        }

# Define the formset here
ProductImageFormSet = modelformset_factory(
    ProductImage,
    form=ProductImageForm,
    extra=5,
    max_num=5,
    validate_max=True,
    can_delete=True,
)
#==========================================================

from django import forms
from .models import ServiceablePincode, DeliveryHub

class ServiceablePincodeForm(forms.ModelForm):
    class Meta:
        model = ServiceablePincode
        fields = ['pin', 'area_name', 'is_active']
        widgets = {
            'pin': forms.TextInput(attrs={'class': 'form-control'}),
            'area_name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class DeliveryHubForm(forms.ModelForm):
    class Meta:
        model = DeliveryHub
        fields = ['name', 'latitude', 'longitude', 'max_delivery_radius_km']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control'}),
            'max_delivery_radius_km': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class ShippingCostForm(forms.Form):
    pincode = forms.CharField(max_length=6, widget=forms.TextInput(attrs={'class': 'form-control'}))
    shipping_cost = forms.DecimalField(widget=forms.NumberInput(attrs={'class': 'form-control', 'readonly': 'readonly'}))
    delivery_hub = forms.ChoiceField(choices=[], widget=forms.Select(attrs={'class': 'form-control'}))

    def __init__(self, *args, **kwargs):
        hubs = kwargs.pop('hubs', [])
        super().__init__(*args, **kwargs)
        self.fields['delivery_hub'].choices = [(hub.id, hub.name) for hub in hubs]

    def set_shipping_cost(self, cost):
        self.fields['shipping_cost'].initial = cost



from django import forms
from payments.models import PaymentMethod
from django.conf import settings

class PaymentMethodForm(forms.ModelForm):
    PAYMENT_METHOD_CHOICES = [(k, k.capitalize()) for k in settings.PAYMENT_GATEWAY_CONFIG_FIELDS.keys()]
    
    name = forms.ChoiceField(choices=PAYMENT_METHOD_CHOICES)

    class Meta:
        model = PaymentMethod
        fields = ['name', 'display_name', 'is_active', 'sort_order']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Dynamically add config fields from settings
        all_config_fields = set()
        for fields in settings.PAYMENT_GATEWAY_CONFIG_FIELDS.values():
            all_config_fields.update(fields)

        for field in sorted(all_config_fields):
            self.fields[field] = forms.CharField(
                required=False,
                label=field.replace('_', ' ').title()
            )

        # Pre-fill config values when editing
        if self.instance and self.instance.config:
            for key, value in self.instance.config.items():
                if key in self.fields:
                    self.fields[key].initial = value

    def clean(self):
        cleaned_data = super().clean()
        method_name = cleaned_data.get("name")

        allowed_fields = settings.PAYMENT_GATEWAY_CONFIG_FIELDS.get(method_name, [])
        config = {}

        for field in allowed_fields:
            config[field] = cleaned_data.get(field)

        cleaned_data['config'] = config
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.config = self.cleaned_data.get('config', {})
        if commit:
            instance.save()
        return instance
