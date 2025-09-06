# shop/migrations/0002_add_sample_data.py
from django.db import migrations
from django.core.files.base import ContentFile
import datetime

def add_sample_data(apps, schema_editor):
    # 获取模型
    Category = apps.get_model('shop', 'Category')
    Product = apps.get_model('shop', 'Product')
    
    # 创建分类
    electronics = Category.objects.create(name='电子产品')
    clothing = Category.objects.create(name='服装')
    books = Category.objects.create(name='图书')
    home = Category.objects.create(name='家居用品')
    
    # 创建商品
    products_data = [
        {
            'name': '智能手机',
            'description': '最新款智能手机，配备高性能处理器和高清摄像头',
            'price': 2999.99,
            'stock': 50,
            'category': electronics,
            'is_active': True
        },
        {
            'name': '笔记本电脑',
            'description': '轻薄便携笔记本，适合办公和娱乐',
            'price': 5999.99,
            'stock': 30,
            'category': electronics,
            'is_active': True
        },
        {
            'name': 'T恤衫',
            'description': '纯棉T恤，舒适透气，多种颜色可选',
            'price': 99.99,
            'stock': 100,
            'category': clothing,
            'is_active': True
        },
        {
            'name': '牛仔裤',
            'description': '经典款牛仔裤，修身版型，耐穿耐洗',
            'price': 199.99,
            'stock': 80,
            'category': clothing,
            'is_active': True
        },
        {
            'name': 'Python编程入门',
            'description': '从零开始学习Python编程的优秀教材',
            'price': 59.99,
            'stock': 200,
            'category': books,
            'is_active': True
        },
        {
            'name': 'Django实战',
            'description': '深入学习Django Web开发框架的实战指南',
            'price': 89.99,
            'stock': 150,
            'category': books,
            'is_active': True
        },
        {
            'name': '陶瓷马克杯',
            'description': '优质陶瓷制作，容量300ml，适合日常使用',
            'price': 29.99,
            'stock': 120,
            'category': home,
            'is_active': True
        },
        {
            'name': '台灯',
            'description': 'LED护眼台灯，可调节亮度和色温',
            'price': 129.99,
            'stock': 60,
            'category': home,
            'is_active': True
        }
    ]
    
    for product_data in products_data:
        Product.objects.create(**product_data)

def reverse_sample_data(apps, schema_editor):
    # 删除示例数据
    Category = apps.get_model('shop', 'Category')
    Product = apps.get_model('shop', 'Product')
    
    Product.objects.all().delete()
    Category.objects.all().delete()

class Migration(migrations.Migration):
    dependencies = [
        ('shop', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_sample_data, reverse_sample_data),
    ]