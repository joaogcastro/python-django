from django.shortcuts import render, get_object_or_404, redirect
from .models import Product
from django.views.decorators.http import require_POST

def product_list(request):
    latest_product_list = Product.objects.order_by("-pub_date")[:5]
    context = {"latest_product_list": latest_product_list}
    return render(request, "store/index.html", context)

def product_detail(request, product_id):
    product = get_object_or_404(Product, pk=product_id)

    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))
        return redirect('cart_add', product_id=product.id)

    return render(request, "store/detail.html", {"product": product})

@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    quantity = int(request.POST.get("quantity", 1))
    
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += quantity
    else:
        cart[str(product_id)] = quantity

    # Opcional: garantir que a quantidade não ultrapasse o estoque
    if cart[str(product_id)] > product.stock:
        cart[str(product_id)] = product.stock

    request.session['cart'] = cart
    request.session.modified = True

    return redirect('cart_detail')

def cart_detail(request):
    cart = request.session.get('cart', {})
    products = Product.objects.filter(id__in=cart.keys())

    cart_items = []
    total_price = 0
    for product in products:
        qty = cart.get(str(product.id), 0)
        total = product.price * qty
        total_price += total
        cart_items.append({
            'product': product,
            'quantity': qty,
            'total': total,
        })

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
    }
    return render(request, "store/cart.html", context)

def cart_remove(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session['cart'] = cart
        request.session.modified = True

    return redirect('cart_detail')
