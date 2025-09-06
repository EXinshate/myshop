from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Address, Product

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label='邮箱')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
        labels = {
            'username': '用户名',
            'password1': '密码',
            'password2': '确认密码',
        }

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['receiver', 'phone', 'province', 'city', 'district', 'address_detail', 'is_default']
        labels = {
            'receiver': '收货人',
            'phone': '手机号',
            'province': '省',
            'city': '市',
            'district': '区/县',
            'address_detail': '详细地址',
            'is_default': '设为默认地址',
        }
        widgets = {
            'address_detail': forms.Textarea(attrs={'rows': 3}),
        }

class AddToCartForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=1,
        initial=1,
        label='数量',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'style': 'width: 80px;'})
    )

class CheckoutForm(forms.Form):
    address_id = forms.ModelChoiceField(
        queryset=Address.objects.none(),
        label='选择收货地址',
        empty_label=None,
        widget=forms.RadioSelect
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['address_id'].queryset = Address.objects.filter(user=user)