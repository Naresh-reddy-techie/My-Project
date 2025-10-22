from django.shortcuts import render, get_object_or_404
from admin_dashboard.models import Product, Category
from collections import defaultdict

from admin_dashboard.models import CompanyInfo

from django.db.models import Q


def public_dashboard(request, category_slug=None):
    query = request.GET.get('q', '').strip()
    company_info = CompanyInfo.objects.first()
    categories = Category.objects.all()
    
    # Base product queryset (all in-stock)
    #products = Product.objects.filter(stock_available__gt=0)
    products = Product.objects.all() 


    selected_category = None
    selected_products = None
    category_product_map = None

    # 🔹 If category selected: filter by category
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)

    # 🔸 If query is given: filter products by search
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        ).distinct()

        # Show flat product list (not grouped)
        selected_products = products
    elif category_slug:
        # If only category selected, show its products
        selected_products = products
    else:
        # If no category and no search: group all by category
        category_product_map = defaultdict(list)
        for product in products:
            category_product_map[product.category].append(product)

    # 🛒 Cart count
    cart_count = 0
    if request.user.is_authenticated:
        from shop.models import CartItem
        cart_count = CartItem.objects.filter(user=request.user).count()

    return render(request, 'Public_view/dashboard.html', {
        'categories': categories,
        'selected_category': selected_category,
        'selected_products': selected_products,
        'category_product_map': category_product_map,
        'company_info': company_info,
        'cart_count': cart_count,
        'search_query': query,
    })

#----------my profile------------------------

# views.py
from django.shortcuts import render, redirect
from .forms import CustomerProfileForm
from .models import CustomerProfile
from django.contrib.auth.decorators import login_required

@login_required
def manage_profile(request):
    try:
        profile = request.user.customer_profile
    except CustomerProfile.DoesNotExist:
        profile = None

    if request.method == 'POST':
        form = CustomerProfileForm(request.POST, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            messages.success(request,"Profile updated successfully")
            return redirect('profile_view')  # redirect to profile view
        else:
            messages.error(request,"please Enter correct details.")
    else:
        form = CustomerProfileForm(instance=profile)

    return render(request, 'profile/manage_profile.html', {'form': form})


@login_required
def profile_view(request):
    try:
        profile = request.user.customer_profile
    except CustomerProfile.DoesNotExist:
        # Optional: redirect to profile creation if profile doesn't exist
        return redirect('manage_profile')

    context = {
        'user': request.user,
        'profile': profile,
    }
    return render(request, 'profile/profile_view.html', context)


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Address, CustomerProfile
from .forms import AddressForm
from django.contrib import messages

@login_required
def address_list(request):
    profile = get_object_or_404(CustomerProfile, user=request.user)
    addresses = Address.objects.filter(customer=profile)
    return render(request, 'address/address_list.html', {'addresses': addresses})

@login_required
def address_create(request):
    profile = get_object_or_404(CustomerProfile, user=request.user)
    if not profile.phone_number:
        messages.warning(request, "Please add your phone number before adding an address.")
        return redirect('customer_profile_update')  # your phone number edit page URL name
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.customer = profile
            if address.is_default:
                # Unset previous defaults
                Address.objects.filter(customer=profile, is_default=True).update(is_default=False)
            address.save()
            messages.success(request, 'Address added successfully.')
            return redirect('address_list')
        else:
            messages.error(request,'Please correct the errors below.')
    else:
        form = AddressForm()
    return render(request, 'address/address_form.html', {'form': form})

@login_required
def address_update(request, pk):
    profile = get_object_or_404(CustomerProfile, user=request.user)
    address = get_object_or_404(Address, pk=pk, customer=profile)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            updated_address = form.save(commit=False)
            if updated_address.is_default:
                Address.objects.filter(customer=profile, is_default=True).exclude(pk=pk).update(is_default=False)
            updated_address.save()
            messages.success(request, 'Address updated successfully.')
            return redirect('address_list')
    else:
        form = AddressForm(instance=address)
    return render(request, 'address/address_form.html', {'form': form, 'address': address})

@login_required
def address_delete(request, pk):
    profile = get_object_or_404(CustomerProfile, user=request.user)
    address = get_object_or_404(Address, pk=pk, customer=profile)
    if request.method == 'POST':
        address.delete()
        messages.success(request, 'Address deleted successfully.')
        return redirect('address_list')
    return render(request, 'address/address_confirm_delete.html', {'address': address})


#--------------------------------------------------------------------


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CartItem, WishlistItem
from django.utils import timezone


# -------------------------
# 🛒 CART VIEWS
# -------------------------

@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.total_price for item in cart_items)
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})



@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, f"{product.name} added to cart.")
    return redirect('cart_view')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)
    item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect('cart_view')


# -------------------------
# 💚 WISHLIST VIEWS
# -------------------------

@login_required
def wishlist_view(request):
    wishlist_items = WishlistItem.objects.filter(user=request.user)
    return render(request, 'wishlist.html', {'wishlist_items': wishlist_items})


@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    WishlistItem.objects.get_or_create(user=request.user, product=product)
    messages.success(request, f"{product.name} added to wishlist.")
    return redirect('wishlist_view')


@login_required
def remove_from_wishlist(request, item_id):
    item = get_object_or_404(WishlistItem, id=item_id, user=request.user)
    item.delete()
    messages.success(request, "Item removed from wishlist.")
    return redirect('wishlist_view')

#=============================================================
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from shop.models import Product, Address, Order, OrderItem, CartItem, CustomerProfile
from payments.models import PaymentMethod, Payment
from shop.utils import calculate_shipping_cost, calculate_order_totals

@login_required
def buy_now(request, product_id):
    user = request.user
    product = get_object_or_404(Product, id=product_id)

    # Get CustomerProfile for the logged-in user
    try:
        customer_profile = user.customer_profile
    except CustomerProfile.DoesNotExist:
        messages.error(request, "Customer profile not found. Please complete your profile.")
        return redirect('address_create') 

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        address_id = request.POST.get('address')
        payment_method_id = request.POST.get('payment_method')

        try:
            address = Address.objects.get(id=address_id, customer=customer_profile)
        except Address.DoesNotExist:
            messages.error(request, "Invalid address selected.")
            return redirect('buy_now', product_id=product.id)

        try:
            payment_method = PaymentMethod.objects.get(id=payment_method_id, is_active=True)
            print("Payment method name raw:", payment_method.name)
            gateway_name = payment_method.name.strip().lower()
            print("Normalized gateway_name:", gateway_name)


        except PaymentMethod.DoesNotExist:
            messages.error(request, "Invalid payment method.")
            return redirect('buy_now', product_id=product.id)

        subtotal = product.price * quantity
        shipping_cost = calculate_shipping_cost(address)
        tax = 0  # Add tax calculation if needed
        total = subtotal + shipping_cost + tax

        order = Order.objects.create(
            user=user,
            address=address,
            subtotal=subtotal,
            tax=tax,
            shipping_cost=shipping_cost,
            total=total,
            status='pending',
        )

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=product.price
        )

        if gateway_name == 'cod':
            # Create Payment with status 'success' immediately for COD
            Payment.objects.create(
                order=order,
                method=payment_method,
                amount=total,
                currency='INR',
                status='success',
                reference_id=f'COD-{order.id}'
            )
            order.status = 'paid'
            order.save()
            messages.success(request, "Order placed successfully with Cash on Delivery.")
            return redirect('order_detail', order_id=order.id)
        else:
            # For other payment gateways, create pending payment and redirect to payment page
            Payment.objects.create(
                order=order,
                method=payment_method,
                amount=total,
                currency='INR',
                status='pending',
            )
            return redirect('payment', order_id=order.id)


    user_addresses = Address.objects.filter(customer=customer_profile)
    default_address = user_addresses.filter(is_default=True).first()

    payment_methods = PaymentMethod.objects.filter(is_active=True).order_by('sort_order')

    return render(request, 'checkout.html', {
        'product': product,
        'user_addresses': user_addresses,
        'default_address': default_address,
        'payment_methods': payment_methods,
    })



@login_required
def create_order(request):
    user = request.user

    # Get CustomerProfile for the logged-in user
    try:
        customer_profile = user.customerprofile
    except CustomerProfile.DoesNotExist:
        messages.error(request, "Customer profile not found. Please complete your profile.")
        return redirect('profile')  # Or appropriate page

    if request.method == 'POST':
        address_id = request.POST.get('address_id')
        payment_method_id = request.POST.get('payment_method_id')

        try:
            address = Address.objects.get(id=address_id, customer=customer_profile)
        except Address.DoesNotExist:
            messages.error(request, "Invalid address selected.")
            return redirect('checkout')

        try:
            payment_method = PaymentMethod.objects.get(id=payment_method_id, is_active=True)
            print("Payment method name raw:", payment_method.name)
            gateway_name = payment_method.name.strip().lower()
            print("Normalized gateway_name:", gateway_name)


        except PaymentMethod.DoesNotExist:
            messages.error(request, "Invalid payment method selected.")
            return redirect('checkout')

        cart_items = CartItem.objects.filter(user=user)
        if not cart_items.exists():
            messages.error(request, "Your cart is empty!")
            return redirect('cart')

        totals = calculate_order_totals(cart_items, user_address=address)
        subtotal = totals['sub_total']
        shipping_cost = totals['shipping_cost']
        tax = totals['taxes']
        total = totals['final_total']

        try:
            with transaction.atomic():
                order = Order.objects.create(
                    user=user,
                    address=address,
                    subtotal=subtotal,
                    tax=tax,
                    shipping_cost=shipping_cost,
                    total=total,
                    status='pending',
                )

                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity,
                        price=item.product.price,
                    )

                cart_items.delete()

                if gateway_name == 'cod':
                    # Create Payment with status 'success' immediately for COD
                    Payment.objects.create(
                        order=order,
                        method=payment_method,
                        amount=total,
                        currency='INR',
                        status='success',
                        reference_id=f'COD-{order.id}'
                    )
                    order.status = 'paid'
                    order.save()
                    messages.success(request, "Order placed successfully with Cash on Delivery.")
                    return redirect('order_detail', order_id=order.id)
                else:
                    # For other payment gateways, create pending payment and redirect to payment page
                    Payment.objects.create(
                        order=order,
                        method=payment_method,
                        amount=total,
                        currency='INR',
                        status='pending',
                    )
                    return redirect('payment', order_id=order.id)


        except Exception as e:
            messages.error(request, f"Error creating order: {str(e)}")
            return redirect('checkout')

    cart_items = CartItem.objects.filter(user=user)
    addresses = Address.objects.filter(customer=customer_profile)
    payment_methods = PaymentMethod.objects.filter(is_active=True).order_by('sort_order')

    return render(request, 'shop/checkout.html', {
        'cart_items': cart_items,
        'addresses': addresses,
        'payment_methods': payment_methods,
    })

#==================================================================

from django.shortcuts import render, redirect
from .models import CartItem
from django.contrib import messages

def update_cart_quantity(request, cart_item_id):
    if request.method == 'POST':
        new_quantity = int(request.POST.get('quantity'))
        
        # Make sure the quantity is valid
        if new_quantity > 0:
            try:
                cart_item = CartItem.objects.get(id=cart_item_id)
                cart_item.quantity = new_quantity
                cart_item.save()
                messages.success(request, "Cart updated successfully.")
            except CartItem.DoesNotExist:
                messages.error(request, "Cart item not found.")
        else:
            messages.error(request, "Invalid quantity.")
    
    return redirect('cart_view')  # Or whatever view you want to redirect to after the update

#=======================================================================
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.decorators import login_required
import logging


from .forms import CheckoutForm


logger = logging.getLogger(__name__)



@login_required
def cart_checkout(request):
    # Fetch all items in the user's cart
    cart_items = request.user.cartitem_set.all()

    # If cart is empty, redirect to cart with an error message
    if not cart_items.exists():
        messages.error(request, "Your cart is empty! Please add some items to proceed.")
        return redirect('cart_view')

    # Get the user's addresses (via CustomerProfile)
    try:
        user_addresses = Address.objects.filter(customer__user=request.user)

        if not user_addresses.exists():
            messages.error(request, "Please add a shipping address before proceeding.")
            return redirect('address_list')

    except Exception as e:
        logger.error(f"Error fetching addresses: {str(e)}")
        messages.error(request, "Error retrieving your shipping addresses.")
        return redirect('address_list')

    # By default, select the user's default address or first address
    default_address = user_addresses.filter(is_default=True).first() or user_addresses.first()

    # Calculate order totals based on the default address (for initial GET page load)
    try:
        order_totals = calculate_order_totals(cart_items, default_address)
        subtotal = order_totals['sub_total']
        shipping_cost = order_totals['shipping_cost']
        tax = order_totals['taxes']
        total = order_totals['final_total']
    except Exception as e:
        logger.error(f"Error calculating order totals: {str(e)}")
        messages.error(request, "There was an issue calculating the total costs. Please try again.")
        return redirect('cart_view')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        # Dynamically set queryset for the address field to user addresses
        form.fields['address'].queryset = user_addresses

        if form.is_valid():
            selected_address = form.cleaned_data['address']
            payment_method = form.cleaned_data['payment_method']

            # Recalculate totals based on selected address (important!)
            order_totals = calculate_order_totals(cart_items, selected_address)
            subtotal = order_totals['sub_total']
            shipping_cost = order_totals['shipping_cost']
            tax = order_totals['taxes']
            total = order_totals['final_total']

            try:
                with transaction.atomic():
                    order = Order.objects.create(
                        user=request.user,
                        address=selected_address,
                        subtotal=subtotal,
                        shipping_cost=shipping_cost,
                        tax=tax,
                        total=total,
                        status='pending'
                    )
                    for item in cart_items:
                        OrderItem.objects.create(
                            order=order,
                            product=item.product,
                            quantity=item.quantity,
                            price=item.product.price
                        )
                    cart_items.delete()

                    gateway_name = payment_method.name.strip().lower()

                    if 'cod' in gateway_name:
                        # For COD, payment is successful immediately
                        Payment.objects.create(
                            order=order,
                            method=payment_method,
                            amount=total,
                            currency='INR',
                            status='success',
                            reference_id=f'COD-{order.id}'
                        )
                        order.status = 'paid'
                        order.save()
                        messages.success(request, "Your order has been successfully placed with Cash on Delivery!")
                        return redirect('order_detail', order_id=order.id)

                    else:
                        # For other payment methods, payment is pending and redirect to payment page
                        Payment.objects.create(
                            order=order,
                            method=payment_method,
                            amount=total,
                            currency='INR',
                            status='pending',
                        )
                        return redirect('payment', order_id=order.id)

            except Exception as e:
                logger.error(f"Error creating order: {str(e)}")
                messages.error(request, f"An error occurred while placing your order: {str(e)}")
                return redirect('cart_view')
        else:
            messages.error(request, "Please correct the errors below.")

    else:
        form = CheckoutForm()
        # Set address queryset for form in GET request as well
        form.fields['address'].queryset = user_addresses
        # Preselect the default address in form if available
        if default_address:
            form.initial['address'] = default_address

    context = {
        'cart_items': cart_items,
        'form': form,
        'shipping_cost': shipping_cost,
        'subtotal': subtotal,
        'total': total,
        'tax': tax,
        'user_addresses': user_addresses,
    }

    return render(request, 'checkout_cart.html', context)


#===========================================================

def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-placed_at')  # Assuming the user is authenticated
    order_items = OrderItem.objects.all()
    return render(request, 'order/order_list.html', {'orders': orders,'order_items': order_items,})

#==================================================================

from django.shortcuts import render, get_object_or_404
from .models import OrderItem  # Make sure to import OrderItem

def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = OrderItem.objects.filter(order=order)
    return render(request, 'order/order_detail.html', {
        'order': order,
        'order_items': order_items,
    })

#=========================================================
from django.shortcuts import render, get_object_or_404
from shop.models import Order

def order_success(request, order_id):
    """
    Display the order success page with details after the payment is successful.
    This page can display the order summary, confirmation message, etc.
    """
    # Retrieve the order by ID
    order = get_object_or_404(Order, id=order_id)
    
    # You can also check if the payment status is success before showing this page
    if order.status != 'paid':
        return redirect('payment_failed', order_id=order.id)

    return render(request, 'order/order_detail.html', {'order': order})
