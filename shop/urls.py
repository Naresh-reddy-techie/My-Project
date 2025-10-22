from django.urls import path
from .import views

urlpatterns = [
    path('public_dashboard/',views.public_dashboard,name='public_dashboard'),
    
     # Using slug instead of id
    path('category/<slug:category_slug>/', views.public_dashboard, name='public_dashboard_by_category'), 

    path('manage_profile/',views.manage_profile,name='manage_profile'),
    path('profile_view/',views.profile_view,name='profile_view'),  
    path('addresses/', views.address_list, name='address_list'),
    path('address_create/', views.address_create, name='address_create'),
    path('addresses/<int:pk>/edit/', views.address_update, name='address_update'),
    path('addresses/<int:pk>/delete/', views.address_delete, name='address_delete'), 

    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),

    # Wishlist
    path('wishlist/', views.wishlist_view, name='wishlist_view'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),

    # URL for the "Buy Now" functionality
    path('buy-now/<int:product_id>/', views.buy_now, name='buy_now'),
    path('update_cart_quantity/<int:cart_item_id>/', views.update_cart_quantity, name='update_cart_quantity'),

    # URL for cart checkout
    path('cart_checkout/', views.cart_checkout, name='cart_checkout'),

    # URL for creating an order (can be used for general checkout, not just "Buy Now")
    path('checkout/create/', views.create_order, name='create_order'),
    path('orders/', views.order_list, name='orders_list'),
    path('orders/<int:order_id>/details/', views.order_detail, name='order_detail'),
    # URL for order success (after successful payment or order completion)
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),
   

]   