from django.shortcuts import render,redirect,get_object_or_404

# -------------- DASHBOARD -----------------------
from .models import CompanyInfo
def dashboard(request):
    last_login = request.user.last_login
    company_info= CompanyInfo.objects.first()
    return render(request,'admin_dashboard/dashboard.html',{'last_login':last_login, 'user': request.user ,'company_info':company_info})

#------------------------------------------------------------------

from .models import Category
from .forms import CategoryForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import user_passes_test

def superuser_required(view_func):
    decorated_view = login_required(user_passes_test(lambda u:u.is_superuser)(view_func))
    return decorated_view
#============================================================
from .models import CompanyInfo
from .forms import CompanyInfoForm

def company_info_update(request):
    # Try to get the first CompanyInfo object, or None if doesn't exist
    company_info = CompanyInfo.objects.first()

    if request.method == 'POST':
        form = CompanyInfoForm(request.POST, request.FILES, instance=company_info)
        if form.is_valid():
            form.save()
            messages.success(request, "Company information updated successfully.")
            return redirect('company_info_update')
    else:
        form = CompanyInfoForm(instance=company_info)

    context = {
        'form': form,
    }
    return render(request, 'admin_dashboard/company_info_form.html', context)



#------------ADD,EDIT,LIST,DELETE Categories---------------------
@superuser_required
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,'Category added succesfully...')
            return redirect('list_category')
    else:
        form = CategoryForm()
    return render(request,'Category/add_category.html',{'form':form})

def edit_category(request,id):
    category = get_object_or_404(Category,id=id)
    if request.method == 'POST':
        form = CategoryForm(request.POST,instance=category)
        if form.is_valid():
            form.save()
            messages.success(request,"Category updated successfully")
            return redirect('list_category')
    else:
        form = CategoryForm(instance=category)
    return render(request,'Category/edit_category.html',{'form':form})


def list_category(request):
    categories = Category.objects.all()
    return render(request,'Category/list_category.html',{'categories':categories})


def delete_category(request,id):
    category = get_object_or_404(Category,id=id)
    if request.method == 'POST':
        category.delete()
        messages.error(request,"Categroy deleted succesfully.")
        return redirect('list_category')
      

#-----------------------------------------------------------------

#---------------ADD,EDIT,DELETE,LIST Products--------------------

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.files.storage import default_storage

from .forms import ProductForm, ProductImageFormSet
from .models import Product, ProductImage

def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        formset = ProductImageFormSet(request.POST, request.FILES, queryset=ProductImage.objects.none())

        if form.is_valid() and formset.is_valid():
            product = form.save()

            # Save each image and link to the product
            for image_form in formset.cleaned_data:
                if image_form:
                    image = image_form['image']
                    ProductImage.objects.create(product=product, image=image)

            messages.success(request, 'Product added successfully.')
            return redirect('list_product')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm()
        formset = ProductImageFormSet(queryset=ProductImage.objects.none())

    context = {
        'form': form,
        'formset': formset,
    }
    return render(request, 'Product/add_product.html', context)


def edit_product(request, slug):
    product = get_object_or_404(Product, slug=slug)

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        formset = ProductImageFormSet(request.POST, request.FILES, queryset=product.product_images.all())

        if form.is_valid() and formset.is_valid():
            form.save()

            # Handle images
            # Delete images marked for deletion
            for form_img in formset.deleted_forms:
                if form_img.instance.pk:
                    form_img.instance.delete()

            # Save or update images
            for image_form in formset:
                if image_form.cleaned_data:
                    if image_form.instance.pk:
                        # Update existing image if needed
                        image_form.save()
                    else:
                        # New image
                        image = image_form.cleaned_data.get('image')
                        if image:
                            ProductImage.objects.create(product=product, image=image)

            # Validate at least one image remains after edits
            if product.product_images.count() < 1:
                messages.error(request, 'At least one image is required.')
                # Reload formset and render again with error
                formset = ProductImageFormSet(queryset=product.images.all())
                return render(request, 'Product/edit_product.html', {'form': form, 'formset': formset, 'product': product})

            messages.success(request, 'Product updated successfully.')
            return redirect('list_product')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm(instance=product)
        formset = ProductImageFormSet(queryset=product.product_images.all())

    return render(request, 'Product/edit_product.html', {
        'form': form,
        'formset': formset,
        'product': product,
    })


def delete_product(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully.')
        return redirect('list_product')
    return render(request, 'Product/delete_product.html', {'product': product})


def list_product(request):
    products = Product.objects.all()
    return render(request, 'Product/list_product.html', {'products': products})


#--------------------------------------------------------

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import DeliveryHub, ServiceablePincode
from .forms import DeliveryHubForm, ServiceablePincodeForm

def list_delivery_hubs(request):
    hubs = DeliveryHub.objects.all()
    return render(request, 'admin_dashboard/list_delivery_hubs.html', {'hubs': hubs})


def add_delivery_hub(request):
    if request.method == 'POST':
        form = DeliveryHubForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Delivery Hub added successfully.")
            return redirect('list_delivery_hubs')
        else:
            messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = DeliveryHubForm()

    return render(request, 'admin_dashboard/add_delivery_hub.html', {'form': form})


def edit_delivery_hub(request, pk):
    hub = get_object_or_404(DeliveryHub, pk=pk)

    if request.method == 'POST':
        form = DeliveryHubForm(request.POST, instance=hub)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Delivery Hub updated successfully.")
            return redirect('list_delivery_hubs')
        else:
            messages.error(request, "⚠️ Please fix the form errors.")
    else:
        initial = {
            'latitude': hub.latitude,
            'longitude': hub.longitude,
        }
        form = DeliveryHubForm(instance=hub, initial=initial)

    return render(request, 'admin_dashboard/edit_delivery_hub.html', {'form': form, 'hub': hub})

def delete_delivery_hub(request, pk):
    hub = get_object_or_404(DeliveryHub, pk=pk)

    if request.method == 'POST':
        hub.delete()
        messages.success(request, "🗑️ Delivery Hub deleted.")
        return redirect('list_delivery_hubs')

    return render(request, 'admin_dashboard/delete_delivery_hub.html', {'hub': hub})

def list_serviceable_pincodes(request):
    
    #pincodes = ServiceablePincode.objects.select_related('delivery_hub').all()
    pincodes = ServiceablePincode.objects.all()
    return render(request, 'admin_dashboard/list_serviceable_pincodes.html', {'pincode_list': pincodes})


def add_serviceable_pincode(request):
    if request.method == 'POST':
        form = ServiceablePincodeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Pincode added successfully.")
            return redirect('list_serviceable_pincodes')
        else:
            messages.error(request, "⚠️ Fix the errors in the form.")
    else:
        form = ServiceablePincodeForm()

    return render(request, 'admin_dashboard/add_serviceable_pincode.html', {'form': form})


def edit_serviceable_pincode(request, pk):
    pincode = get_object_or_404(ServiceablePincode, pk=pk)

    if request.method == 'POST':
        form = ServiceablePincodeForm(request.POST, instance=pincode)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Pincode updated successfully.")
            return redirect('list_serviceable_pincodes')
        else:
            messages.error(request, "⚠️ Please fix the form errors.")
    else:
        form = ServiceablePincodeForm(instance=pincode)

    return render(request, 'admin_dashboard/edit_serviceable_pincode.html', {'form': form, 'pincode': pincode})


def delete_serviceable_pincode(request, pk):
    pincode = get_object_or_404(ServiceablePincode, pk=pk)

    if request.method == 'POST':
        pincode.delete()
        messages.success(request, "🗑️ Pincode deleted successfully.")
        return redirect('list_serviceable_pincodes')

    return render(request, 'admin_dashboard/delete_serviceable_pincode.html', {'pincode': pincode})

from .utils import haversine
from .models import DeliveryHub
from .utils import haversine

def is_delivery_available(customer_lat, customer_lng):
    hubs = DeliveryHub.objects.all()
    for hub in hubs:
        distance = haversine(
            float(customer_lat),
            float(customer_lng),
            float(hub.latitude),
            float(hub.longitude)
        )
        if distance <= hub.max_delivery_radius_km:
            return True
    return False



def check_pincode_delivery(request):
    delivery_available = None

    if request.method == 'POST':
        customer_lat = float(request.POST.get('latitude'))
        customer_lng = float(request.POST.get('longitude'))
        delivery_available = is_delivery_available(customer_lat, customer_lng)

    return render(request, 'admin_dashboard/check_delivery.html', {
        'delivery_available': delivery_available,
    })

#----------------------------------------------------------------
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.urls import reverse
from payments.models import PaymentMethod
from .forms import PaymentMethodForm

@superuser_required
def payment_methods_list(request):
    methods = PaymentMethod.objects.all().order_by('sort_order', 'name')
    return render(request, 'admin_dashboard/payment_methods_list.html', {'payment_methods': methods})

@superuser_required
def payment_method_add(request):
    if request.method == 'POST':
        form = PaymentMethodForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse('payment_methods_list'))
    else:
        form = PaymentMethodForm()
    context ={
        'form':form,
        'title':'Add Payment Method',
        'basic_fields':['name','display_name','is_active','sort_order'],
    }
    return render(request, 'admin_dashboard/payment_method_form.html',context)
    
@superuser_required
def payment_method_edit(request, pk):
    method = get_object_or_404(PaymentMethod, pk=pk)
    if request.method == 'POST':
        form = PaymentMethodForm(request.POST, instance=method)
        if form.is_valid():
            form.save()
            return redirect(reverse('payment_methods_list'))
    else:
        form = PaymentMethodForm(instance=method)
    return render(request, 'admin_dashboard/payment_method_form.html', {
        'form': form,
        'title': 'Edit Payment Method',
    })

@superuser_required
def payment_method_delete(request, pk):
    method = get_object_or_404(PaymentMethod, pk=pk)
    if request.method == 'POST':
        method.delete()
        return redirect(reverse('payment_methods_list'))
    return render(request, 'admin_dashboard/payment_method_confirm_delete.html', {'object': method})

#===============================================================
from django.http import JsonResponse
from shop.models import Order

def admin_order_list_json(request):
    orders = Order.objects.select_related('user', 'address').prefetch_related('items__product').order_by('-placed_at')[:20]

    data = []
    for order in orders:
        data.append({
            'order_number': order.order_number,
            'customer': order.user.username if order.user else 'Guest',
            'status': order.status,
            'total': float(order.total),
            'placed_at': order.placed_at.strftime('%Y-%m-%d %H:%M'),
            'viewed': request.user in order.viewed_by.all(),

            'items': [
                {
                    'product': item.product.name,
                    'quantity': item.quantity,
                    'price': float(item.price),
                } for item in order.items.all()
            ]
        })

    return JsonResponse({'orders': data})

from django.contrib.admin.views.decorators import staff_member_required


@staff_member_required
def live_orders_admin(request):
    return render(request, 'admin_dashboard/orders.html')


from django.http import JsonResponse, Http404
from django.shortcuts import get_object_or_404

@staff_member_required
def admin_order_detail_json(request, order_number):
    order = get_object_or_404(Order.objects.select_related('user', 'address').prefetch_related('items__product'), order_number=order_number)

    # Format address nicely (assuming you have these fields on Address)
    address = order.address
    address_data = {
        'address_line': f"{address.address_line_1}, {address.address_line_2}" if address.address_line_2 else address.address_line_1,
        'city': address.city,
        'state': address.state,
        'zip_code': address.pincode,  # use pincode here
        'country': address.country,
    } if address else {}


    data = {
        'order_number': order.order_number,
        'customer': order.user.username if order.user else 'Guest',
        'status': order.status,
        'total': float(order.total),
        'placed_at': order.placed_at.strftime('%Y-%m-%d %H:%M'),
        'items': [
            {
                'product': item.product.name,
                'quantity': item.quantity,
                'price': float(item.price),
            } for item in order.items.all()
        ],
        'address': address_data,
    }

    return JsonResponse(data)

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

@require_POST
@login_required
def mark_order_viewed(request):
    order_number = request.POST.get('order_number')
    try:
        order = Order.objects.get(order_number=order_number)
        order.viewed_by.add(request.user)
        return JsonResponse({'success': True})
    except Order.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Order not found'}, status=404)


def order_print_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'admin_dashboard/order_print.html', {'order': order})
