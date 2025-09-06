# shop/tests.py
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import *

class ShopTestCase(TestCase):
    def setUp(self):
        # 创建测试用户
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        
        # 创建测试分类
        self.category = Category.objects.create(
            name='测试分类'
        )
        
        # 创建测试商品
        self.product = Product.objects.create(
            name='测试商品',
            description='这是一个测试商品',
            price=99.99,
            stock=10,
            category=self.category,
            is_active=True
        )
        
        # 创建测试客户端
        self.client = Client()

    def test_index_view(self):
        """测试首页视图"""
        response = self.client.get(reverse('shop:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '欢迎来到我的商城')

    def test_product_list_view(self):
        """测试商品列表视图"""
        response = self.client.get(reverse('shop:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '测试商品')

    def test_product_detail_view(self):
        """测试商品详情视图"""
        response = self.client.get(reverse('shop:product_detail', args=[self.product.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '测试商品')

    def test_user_registration(self):
        """测试用户注册"""
        response = self.client.post(reverse('shop:register'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        })
        self.assertEqual(response.status_code, 302)  # 重定向表示成功
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_user_login(self):
        """测试用户登录"""
        response = self.client.post(reverse('shop:login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)  # 重定向表示成功
        self.assertRedirects(response, '/')

    def test_add_to_cart_authenticated_user(self):
        """测试登录用户添加商品到购物车"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('shop:add_to_cart', args=[self.product.id]), {
            'quantity': 2
        })
        self.assertEqual(response.status_code, 302)  # 重定向表示成功
        cart = Cart.objects.get(user=self.user)
        self.assertTrue(cart.items.filter(product=self.product).exists())

    def test_category_creation(self):
        """测试分类创建"""
        category = Category.objects.create(name='新分类')
        self.assertEqual(category.name, '新分类')

    def test_product_creation(self):
        """测试商品创建"""
        product = Product.objects.create(
            name='新产品',
            description='新产品描述',
            price=199.99,
            stock=5,
            category=self.category
        )
        self.assertEqual(product.name, '新产品')
        self.assertEqual(product.price, 199.99)

    def test_cart_creation(self):
        """测试购物车创建"""
        cart = Cart.objects.create(user=self.user)
        self.assertEqual(cart.user, self.user)

    def test_cart_item_creation(self):
        """测试购物车项创建"""
        cart = Cart.objects.create(user=self.user)
        cart_item = CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=3
        )
        self.assertEqual(cart_item.subtotal, 99.99 * 3)

    def test_order_creation(self):
        """测试订单创建"""
        order = Order.objects.create(
            user=self.user,
            order_number='ORD123456',
            total_amount=99.99,
            shipping_address='测试地址',
            receiver_name='测试收货人',
            receiver_phone='13800138000'
        )
        self.assertEqual(order.order_number, 'ORD123456')
        self.assertEqual(order.status, 'pending')

    def tearDown(self):
        # 清理测试数据
        User.objects.all().delete()
        Category.objects.all().delete()
        Product.objects.all().delete()