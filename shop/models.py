from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

class Category(models.Model):
    name = models.CharField('分类名称', max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '商品分类'
        verbose_name_plural = '商品分类'

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField('商品名称', max_length=200)
    description = models.TextField('商品描述')
    price = models.DecimalField('价格', max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    stock = models.PositiveIntegerField('库存', default=0)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='分类')
    image = models.ImageField('商品图片', upload_to='products/', blank=True, null=True)
    is_active = models.BooleanField('上架', default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = '商品'
        verbose_name_plural = '商品'

    def __str__(self):
        return self.name

class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    receiver = models.CharField('收货人', max_length=50)
    phone = models.CharField('电话', max_length=11)
    province = models.CharField('省', max_length=20)
    city = models.CharField('市', max_length=20)
    district = models.CharField('区/县', max_length=50)
    address_detail = models.CharField('详细地址', max_length=200)
    is_default = models.BooleanField('设为默认', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '收货地址'
        verbose_name_plural = '收货地址'

    def __str__(self):
        return f"{self.receiver} - {self.phone}"

    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user).update(is_default=False)
        super().save(*args, **kwargs)

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='用户')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = '购物车'
        verbose_name_plural = '购物车'

    def __str__(self):
        return f"{self.user.username} 的购物车"

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE, verbose_name='购物车')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='商品')
    quantity = models.PositiveIntegerField('数量', default=1, validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = '购物车项'
        verbose_name_plural = '购物车项'
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    @property
    def subtotal(self):
        return self.product.price * self.quantity

ORDER_STATUS_CHOICES = (
    ('pending', '待支付'),
    ('paid', '已支付'),
    ('shipped', '已发货'),
    ('completed', '已完成'),
    ('cancelled', '已取消'),
)

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    order_number = models.CharField('订单号', max_length=50, unique=True)
    total_amount = models.DecimalField('总金额', max_digits=10, decimal_places=2)
    status = models.CharField('状态', max_length=20, choices=ORDER_STATUS_CHOICES, default='pending')
    shipping_address = models.TextField('收货地址')
    receiver_name = models.CharField('收货人', max_length=50)
    receiver_phone = models.CharField('联系电话', max_length=11)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '订单'
        verbose_name_plural = '订单'
        ordering = ['-created_at']

    def __str__(self):
        return f"订单 {self.order_number}"

    def cancel(self):
        if self.status == 'pending':
            self.status = 'cancelled'
            self.save()
            # 恢复库存
            for item in self.items.all():
                item.product.stock += item.quantity
                item.product.save()

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name='订单')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='商品')
    quantity = models.PositiveIntegerField('数量')
    price = models.DecimalField('单价', max_digits=10, decimal_places=2)  # 下单时快照价格

    class Meta:
        verbose_name = '订单项'
        verbose_name_plural = '订单项'

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"