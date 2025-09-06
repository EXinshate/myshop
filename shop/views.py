from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import JsonResponse
from django.db import transaction
from django.utils import timezone
import uuid
from .models import *
from .forms import *

def index(request):
    categories = Category.objects.all()[:6]
    products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    return render(request, 'shop/index.html', {
        'categories': categories,
        'products': products
    })

def product_list(request, category_id=None):
    if category_id:
        category = get_object_or_404(Category, id=category_id)
        products = Product.objects.filter(category=category, is_active=True)
    else:
        category = None
        products = Product.objects.filter(is_active=True)
    
    categories = Category.objects.all()
    return render(request, 'shop/product_list.html', {
        'products': products,
        'categories': categories,
        'current_category': category
    })

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    related_products = Product.objects.filter(category=product.category, is_active=True).exclude(id=product.id)[:4]
    form = AddToCartForm()
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related_products': related_products,
        'form': form
    })

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, '登录成功！')
            return redirect('shop:index')
        else:
            messages.error(request, '用户名或密码错误')
    return render(request, 'shop/login.html')

def user_register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, '注册成功！')
            return redirect('shop:index')
    else:
        form = UserRegisterForm()
    return render(request, 'shop/register.html', {'form': form})

@login_required
def user_logout(request):
    logout(request)
    messages.info(request, '您已安全退出')
    return redirect('shop:index')

@login_required
def add_to_cart(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id, is_active=True)
        if product.stock <= 0:
            messages.error(request, '商品已售罄')
            return redirect('shop:product_detail', product_id=product_id)
        
        form = AddToCartForm(request.POST)
        if form.is_valid():
            quantity = form.cleaned_data['quantity']
            if quantity > product.stock:
                messages.error(request, f'库存不足，当前库存为 {product.stock}')
                return redirect('shop:product_detail', product_id=product_id)
            
            cart, created = Cart.objects.get_or_create(user=request.user)
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': quantity}
            )
            if not created:
                if cart_item.quantity + quantity > product.stock:
                    messages.error(request, f'加入购物车失败，库存不足')
                else:
                    cart_item.quantity += quantity
                    cart_item.save()
                    messages.success(request, f'已添加 {product.name} x {quantity} 到购物车')
            else:
                messages.success(request, f'已添加 {product.name} x {quantity} 到购物车')
        else:
            messages.error(request, '数量无效')
    return redirect('shop:product_detail', product_id=product_id)

@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    return render(request, 'shop/cart.html', {
        'cart': cart,
        'cart_items': cart_items
    })

@login_required
def update_cart_item(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        action = request.POST.get('action')
        
        if action == 'increase':
            if cart_item.quantity + 1 <= cart_item.product.stock:
                cart_item.quantity += 1
                cart_item.save()
                messages.success(request, '数量增加成功')
            else:
                messages.error(request, '库存不足')
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                messages.success(request, '数量减少成功')
            else:
                cart_item.delete()
                messages.success(request, '商品已从购物车移除')
        elif action == 'remove':
            cart_item.delete()
            messages.success(request, '商品已从购物车移除')
    
    return redirect('shop:cart')

@login_required
def checkout(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    if not cart_items.exists():
        messages.error(request, '购物车为空，无法结算')
        return redirect('shop:cart')
    
    addresses = Address.objects.filter(user=request.user)
    if not addresses.exists():
        messages.warning(request, '请先添加收货地址')
        return redirect('shop:address_list')
    
    if request.method == 'POST':
        form = CheckoutForm(request.user, request.POST)
        if form.is_valid():
            address = form.cleaned_data['address_id']
            try:
                with transaction.atomic():
                    # 创建订单
                    order_number = f"ORD{timezone.now().strftime('%Y%m%d%H%M%S')}{request.user.id}"
                    order = Order.objects.create(
                        user=request.user,
                        order_number=order_number,
                        total_amount=cart.total_price,
                        status='pending',
                        shipping_address=f"{address.province} {address.city} {address.district} {address.address_detail}",
                        receiver_name=address.receiver,
                        receiver_phone=address.phone
                    )
                    
                    # 创建订单项 & 扣减库存
                    for item in cart_items:
                        if item.product.stock < item.quantity:
                            raise Exception(f"{item.product.name} 库存不足")
                        
                        OrderItem.objects.create(
                            order=order,
                            product=item.product,
                            quantity=item.quantity,
                            price=item.product.price
                        )
                        
                        # 扣减库存
                        item.product.stock -= item.quantity
                        item.product.save()
                    
                    # 清空购物车
                    cart.items.all().delete()
                    
                    messages.success(request, f'订单创建成功！订单号：{order_number}')
                    return redirect('shop:order_detail', order_id=order.id)
                    
            except Exception as e:
                messages.error(request, f'下单失败：{str(e)}')
    else:
        form = CheckoutForm(request.user)
    
    return render(request, 'shop/checkout.html', {
        'cart': cart,
        'cart_items': cart_items,
        'form': form
    })

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product').order_by('-created_at')
    return render(request, 'shop/orders.html', {'orders': orders})

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    # 为每个订单项添加小计属性
    for item in order.items.all():
        item.subtotal = item.price * item.quantity
    return render(request, 'shop/order_detail.html', {'order': order})

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == 'pending':
        order.cancel()
        messages.success(request, '订单已取消')
    else:
        messages.error(request, '只有待支付订单可以取消')
    return redirect('shop:order_detail', order_id=order_id)

@login_required
def address_list(request):
    addresses = Address.objects.filter(user=request.user).order_by('-is_default', '-created_at')
    return render(request, 'shop/address_list.html', {'addresses': addresses})

@login_required
def address_create(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, '地址添加成功')
            return redirect('shop:address_list')
    else:
        form = AddressForm()
    return render(request, 'shop/address_form.html', {'form': form, 'title': '添加收货地址'})

@login_required
def address_edit(request, address_id):
    address = get_object_or_404(Address, id=address_id, user=request.user)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            messages.success(request, '地址修改成功')
            return redirect('shop:address_list')
    else:
        form = AddressForm(instance=address)
    return render(request, 'shop/address_form.html', {'form': form, 'title': '编辑收货地址'})

@login_required
def address_delete(request, address_id):
    address = get_object_or_404(Address, id=address_id, user=request.user)
    if request.method == 'POST':
        address.delete()
        messages.success(request, '地址删除成功')
        return redirect('shop:address_list')
    return render(request, 'shop/address_confirm_delete.html', {'address': address})

@login_required
def profile(request):
    return render(request, 'shop/profile.html')