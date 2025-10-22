from django.urls import path
from .import views


urlpatterns = [
    path('',views.dashboard,name='dashboard'),

    path('company-info/',views.company_info_update, name='company_info_update'),


    path('add_category/',views.add_category,name='add_category'),
    path('edit_category/<int:id>/,',views.edit_category,name='edit_category'),
    path('list_category/',views.list_category,name='list_category'),
    path('delete_category/<int:id>/',views.delete_category,name='delete_category'),

    path('add_product/',views.add_product,name='add_product'),
    path('list_product/',views.list_product,name='list_product'),
    path('edit_product/<slug:slug>/', views.edit_product, name='edit_product'),
    path('delete_product/<slug:slug>/', views.delete_product, name='delete_product'),

    path('hubs/', views.list_delivery_hubs, name='list_delivery_hubs'),
    path('hubs/add/', views.add_delivery_hub, name='add_delivery_hub'),
    path('hubs/edit/<int:pk>/', views.edit_delivery_hub, name='edit_delivery_hub'),
    path('hubs/delete/<int:pk>/', views.delete_delivery_hub, name='delete_delivery_hub'),

    path('list_serviceable_pincodes/', views.list_serviceable_pincodes, name='list_serviceable_pincodes'),
    path('pincodes/add/', views.add_serviceable_pincode, name='add_serviceable_pincode'),
    path('pincodes/edit/<int:pk>/', views.edit_serviceable_pincode, name='edit_serviceable_pincode'),
    path('pincodes/delete/<int:pk>/',views.delete_serviceable_pincode,name='delete_serviceable_pincode'),

    path('check-delivery/', views.check_pincode_delivery, name='check_delivery'),

    path('payment-methods/', views.payment_methods_list, name='payment_methods_list'),
    path('payment-methods/add/', views.payment_method_add, name='payment_method_add'),
    path('payment-methods/<int:pk>/edit/', views.payment_method_edit, name='payment_method_edit'),
    path('payment-methods/<int:pk>/delete/', views.payment_method_delete, name='payment_method_delete'),

    path('orders/json/', views.admin_order_list_json, name='admin_orders_json'),
    path('orders/', views.live_orders_admin, name='admin_orders'),

    path('orders/json/<str:order_number>/', views.admin_order_detail_json, name='admin_order_detail_json'),

    path('orders/mark-viewed/', views.mark_order_viewed, name='mark_order_viewed'),
    path('orders/print/<str:order_number>/', views.order_print_view, name='order_print'),



]

