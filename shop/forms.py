from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Order, Contact

FIELD_CLASS = {"class": "field py-2 w-full"}


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update(FIELD_CLASS)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "phone", "address", "city", "state", "pincode"]
        widgets = {
            "full_name": forms.TextInput(attrs=FIELD_CLASS),
            "phone": forms.TextInput(attrs=FIELD_CLASS),
            "address": forms.Textarea(attrs={**FIELD_CLASS, "rows": 3}),
            "city": forms.TextInput(attrs=FIELD_CLASS),
            "state": forms.TextInput(attrs=FIELD_CLASS),
            "pincode": forms.TextInput(attrs=FIELD_CLASS),
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs=FIELD_CLASS),
            "email": forms.EmailInput(attrs=FIELD_CLASS),
            "subject": forms.TextInput(attrs=FIELD_CLASS),
            "message": forms.Textarea(attrs={**FIELD_CLASS, "rows": 5}),
        }