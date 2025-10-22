
from geopy.distance import geodesic
from admin_dashboard.models import DeliveryHub,ShippingCost



from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

def get_latitude_longitude(address):
    geolocator = Nominatim(user_agent="my_app")

    try:
        location = geolocator.geocode(address)
        if location:
            return location.latitude, location.longitude
        else:
            return None, None
    except GeocoderTimedOut:
        return get_latitude_longitude(address)  # Retry on timeout

def calculate_shipping_cost(address):
    """
    Calculate the shipping cost based on the user's address pincode and
    the nearest delivery hub's distance.
    """

    # Step 1: Get the latitude and longitude of the address
    full_address = f"{address.address_line_1}, {address.city}, {address.state}, {address.country}, {address.pincode}"
    address_latitude, address_longitude = get_latitude_longitude(full_address)

    if address_latitude is None or address_longitude is None:
        return 0  # Or handle the case when geocoding fails
    
    # Step 2: Get all delivery hubs
    delivery_hubs = DeliveryHub.objects.all()

    # Step 3: Loop through all delivery hubs and calculate distance
    for hub in delivery_hubs:
        hub_coords = (hub.latitude, hub.longitude)
        customer_coords = (address_latitude, address_longitude)

        # Step 4: Calculate the distance between address and hub
        distance = geodesic(customer_coords, hub_coords).km

        # Step 5: Find the applicable shipping cost range
        shipping_cost = ShippingCost.objects.filter(
            delivery_hub=hub,
            min_distance_km__lte=distance,
            max_distance_km__gte=distance
        ).first()

        if shipping_cost:
            return shipping_cost.cost  # Return the applicable shipping cost
    
    # Return 0 if no cost is found within any hub's range
    return 0


from admin_dashboard.models import ShippingCost

def calculate_order_totals(cart_items, user_address=None, discount_percentage=0, tax_percentage=0):
    """
    Calculate the total order amount including products, shipping cost, taxes, and any discounts.
    
    Args:
    - cart_items (QuerySet): The items in the cart, a list of `CartItem` objects.
    - user_address (Address): The user's address, to calculate shipping cost (optional).
    - discount_percentage (float): Percentage discount to be applied (optional).
    - tax_percentage (float): Percentage tax to be applied (optional).
    
    Returns:
    - dict: Contains `sub_total`, `shipping_cost`, `taxes`, `discount`, and `final_total`.
    """

    # Step 1: Calculate the subtotal (sum of all products in the cart)
    sub_total = sum([item.quantity * item.product.price for item in cart_items])
    
    # Step 2: Calculate the shipping cost based on the user's address
    shipping_cost = 0
    if user_address:
        shipping_cost = calculate_shipping_cost(user_address)

    # Step 3: Apply discounts if any
    discount = (discount_percentage / 100) * sub_total if discount_percentage > 0 else 0

    # Step 4: Calculate taxes (could be based on subtotal + shipping cost)
    taxes = (tax_percentage / 100) * (sub_total + shipping_cost) if tax_percentage > 0 else 0

    # Step 5: Calculate the final total
    final_total = sub_total + shipping_cost + taxes - discount

    # Return a dictionary of calculated values
    return {
        'sub_total': round(sub_total, 2),
        'shipping_cost': round(shipping_cost, 2),
        'taxes': round(taxes, 2),
        'discount': round(discount, 2),
        'final_total': round(final_total, 2)
    }

from django.db import transaction
from shop.models import Order, OrderItem

def create_order_helper(user, products_with_qty, address, payment_method):
    subtotal = sum(product.price * qty for product, qty in products_with_qty)
    shipping_cost = calculate_shipping_cost(address)  # Your existing function
    tax = 0  # Or calculate tax if needed
    total = subtotal + shipping_cost + tax

    with transaction.atomic():
        order = Order.objects.create(
            user=user,
            address=address,
            subtotal=subtotal,
            tax=tax,
            shipping_cost=shipping_cost,
            total=total,
            status='pending'
        )
        for product, qty in products_with_qty:
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty,
                price=product.price
            )

    return order
