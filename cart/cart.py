from django.conf import settings
from products.models import Product
from .base import BaseCart
from .models import Cart, CartItem
from decimal import Decimal


class SessionCart(BaseCart):
    """Корзина, которая живет в сессии пользователя"""
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, product, quantity=1, override_quantity=False):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 0,
                'price': str(product.price),
            }
        if override_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity

        self.save()

    def save(self):
        self.session[settings.CART_SESSION_ID] = self.cart
        self.session.modified = True

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def clear(self):
        del self.session[settings.CART_SESSION_ID]
        self.cart = {}
        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()
        for product in products:
            cart[str(product.id)]['product'] = product

        for item in cart.values():
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

class DBCart(BaseCart):
    """Корзина для авторизованных пользователей. Адаптер."""
    def __init__(self, user):
        self.user = user
        self._cart, _ = Cart.objects.get_or_create(user=user)

    def add(self, product, quantity=1, override_quantity=False):
        item, created = CartItem.objects.get_or_create(
            cart = self._cart,
            product = product,
            defaults={'quantity': quantity},
        )
        if not created:
            if override_quantity:
                item.quantity = quantity
            else:
                item.quantity += quantity
            item.save(update_fields=['quantity'])
    
    def remove(self, product):
        item = CartItem.objects.filter(cart=self._cart, product=product)
        item.delete()

    def clear(self):
        cart = self._cart.items.all()
        cart.delete()

    def __iter__(self):
        for item in self._cart.items.select_related('product'):
            yield {
                'product': item.product,
                'quantity': item.quantity,
                'price': item.product.price,
                'total_price': item.total_price,
            }


def get_cart(request):
    if request.user.is_authenticated:
        return DBCart(request.user)
    return SessionCart(request)

# Реализовать создание бд корзины из сессионной. Добавить обработку во вьюхах регистрации и авторизации

def ensure_db_cart(user):
    DBCart(user)

def merge_session_cart_to_user(request):
    session_cart = SessionCart(request)
    if not session_cart.cart:
        return

    products = Product.objects.in_bulk(list(session_cart.cart.keys()))
    db_cart = DBCart(request.user)
    for product_id, item in session_cart.cart.items():
        product = products.get(int(product_id))
        if product is None:
            continue
        db_cart.add(
            product,
            quantity=item['quantity']
            override_quantity=False
        )
    session_cart.clear()
    