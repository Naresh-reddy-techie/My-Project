from .models import CustomerProfile,Address
from django import forms

class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = CustomerProfile
        fields = ['phone_number']
        widgets = {
            'phone_number':forms.NumberInput(attrs={'class':'form-control','placeholder':'Enter Mobile Number'}),
        }

from django import forms
from .models import Address
from admin_dashboard.models import ServiceablePincode

class AddressForm(forms.ModelForm):
    COUNTRY_CHOICES = [('India', 'India')]
    STATE_CHOICES = [('Andhra Pradesh', 'Andhra Pradesh')]

    country = forms.ChoiceField(
        choices=COUNTRY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        initial='India',
        disabled=True,  # Optional: disable because fixed country
    )
    state = forms.ChoiceField(
        choices=STATE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        initial='Andhra Pradesh',
        disabled=True,  # Optional: disable because fixed state
    )
    pincode = forms.ChoiceField(
        choices=[
            ('',''),
            ],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Pin'
    )

    class Meta:
        model = Address
        fields = ['full_name','address_line_1', 'address_line_2', 'city', 'state', 'country', 'pincode', 'is_default']
        widgets = {
            'full_name':forms.TextInput(attrs={'class':'form-control','placeholder':'Enter Full Name'}),
            'address_line_1': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Address Line 1'}),
            'address_line_2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Address Line 2'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City/Town/Village'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        pincodes = ServiceablePincode.objects.all().order_by('pin')
        choices = [('', 'Select your delivery area')]  # <-- placeholder option
        choices += [(p.pin, f"{p.pin} - {p.area_name}") for p in pincodes]
        self.fields['pincode'].choices = choices

# =======================================================
# shop/forms.py
from django import forms
from .models import Order
from payments.models import PaymentMethod  # Importing PaymentMethod for payment choices

class CheckoutForm(forms.ModelForm):
    # Custom field for selecting a payment method
    payment_method = forms.ModelChoiceField(
        queryset=PaymentMethod.objects.filter(is_active=True),  # Only active payment methods
        empty_label=None,
        widget=forms.RadioSelect
    )
    
    # Custom field for adding an order note
    notes = forms.CharField(widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Additional instructions...'}), required=False)
    
    class Meta:
        model = Order
        fields = ['address', 'payment_method', 'notes']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # You can dynamically set the queryset for addresses if needed
        # self.fields['address'].queryset = Address.objects.filter(user=kwargs['user'])
