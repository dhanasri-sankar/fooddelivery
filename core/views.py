from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Category, FoodItem, Order, OrderItem


def home(request):
    categories = Category.objects.all()
    featured = FoodItem.objects.filter(is_featured=True, is_available=True)[:6]
    return render(request, 'core/home.html', {
        'categories': categories,
        'featured': featured,
    })


def menu(request):
    categories = Category.objects.all()
    category_slug = request.GET.get('category')
    items = FoodItem.objects.filter(is_available=True)
    if category_slug:
        items = items.filter(category__slug=category_slug)
    return render(request, 'core/menu.html', {
        'categories': categories,
        'items': items,
        'selected_category': category_slug,
    })


@require_POST
def add_to_cart(request, item_id):
    item = get_object_or_404(FoodItem, id=item_id, is_available=True)
    cart = request.session.get('cart', {})
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    request.session['cart'] = cart
    messages.success(request, f'{item.name} added to your cart.')
    return redirect(request.POST.get('next', 'menu'))


@require_POST
def update_cart(request, item_id):
    cart = request.session.get('cart', {})
    quantity = int(request.POST.get('quantity', 1))
    if quantity > 0:
        cart[str(item_id)] = quantity
    else:
        cart.pop(str(item_id), None)
    request.session['cart'] = cart
    return redirect('cart')


@require_POST
def remove_from_cart(request, item_id):
    cart = request.session.get('cart', {})
    cart.pop(str(item_id), None)
    request.session['cart'] = cart
    return redirect('cart')


def cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    subtotal = Decimal('0')
    for item_id, quantity in cart.items():
        item = FoodItem.objects.filter(id=item_id, is_available=True).first()
        if item:
            line_total = item.price * quantity
            subtotal += line_total
            cart_items.append({'item': item, 'quantity': quantity, 'line_total': line_total})
    delivery_fee = Decimal('49.00') if cart_items else Decimal('0')
    total = subtotal + delivery_fee
    return render(request, 'core/cart.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'total': total,
    })


@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.info(request, 'Your cart is empty.')
        return redirect('menu')

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        if not all([customer_name, phone, address]):
            messages.error(request, 'Please complete all delivery details.')
        else:
            subtotal = Decimal('0')
            order = Order.objects.create(
                user=request.user,
                customer_name=customer_name,
                phone=phone,
                address=address,
                total=Decimal('0'),
            )
            for item_id, quantity in cart.items():
                item = FoodItem.objects.filter(id=item_id, is_available=True).first()
                if item:
                    quantity = int(quantity)
                    OrderItem.objects.create(order=order, food=item, quantity=quantity, price=item.price)
                    subtotal += item.price * quantity
            order.total = subtotal + Decimal('49.00')
            order.save()
            request.session['cart'] = {}
            messages.success(request, f'Order #{order.id} placed successfully!')
            return redirect('order_detail', order_id=order.id)

    subtotal = sum(
        (item.price * quantity for item_id, quantity in cart.items()
         for item in [FoodItem.objects.filter(id=item_id, is_available=True).first()] if item),
        Decimal('0'),
    )
    return render(request, 'core/checkout.html', {
        'subtotal': subtotal,
        'delivery_fee': Decimal('49.00'),
        'total': subtotal + Decimal('49.00'),
    })


@login_required
def orders(request):
    return render(request, 'core/orders.html', {'orders': request.user.orders.all()})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'core/order_detail.html', {'order': order})


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'core/auth.html', {'form': form, 'mode': 'register'})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect(request.GET.get('next', 'home'))
    else:
        form = AuthenticationForm()
    return render(request, 'core/auth.html', {'form': form, 'mode': 'login'})


def logout_view(request):
    logout(request)
    return redirect('home')
