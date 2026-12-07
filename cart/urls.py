from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('detail/', views.cart_detail, name='detail'),
    path('change<int:product_id>/', views.cart_change, name='change'),
    path('clear/', views.clear_cart, name='clear')
]