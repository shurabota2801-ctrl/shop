from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .cart import get_cart
from products.models import Product

def cart_detail(request):
    cart = get_cart(request)
    return render(request, 'cart/detail.html', {'cart': cart})

@require_POST
def cart_change(request, product_id):
    cart = get_cart(request)
    product = get_object_or_404(Product, id=product_id, available=True)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1

    if quantity <= 0:
        cart.remove(product)
        return redirect('cart:detail')

    override = request.POST.get('override') == 'true'
    cart.add(product, quantity=quantity, override_quantity=override)
    return redirect(product.get_absolute_url())

@require_POST
def clear_cart(request):
    get_cart(request).clear()
    return redirect('cart:detail')
