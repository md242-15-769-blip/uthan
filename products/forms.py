from django import forms
from .models import Order, Product, Review

INPUT_STYLE = "mt-1 w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-emerald-600 bg-white"


class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": INPUT_STYLE})


class ProductForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = ("title", "category", "description", "price", "stock", "district", "image")


class OrderForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ("quantity", "phone", "delivery_address")


class ReviewForm(StyledFormMixin, forms.ModelForm):
    RATING_CHOICES = [
        (5, "★★★★★ (5 - Excellent)"),
        (4, "★★★★☆ (4 - Good)"),
        (3, "★★★☆☆ (3 - Average)"),
        (2, "★★☆☆☆ (2 - Poor)"),
        (1, "★☆☆☆☆ (1 - Very Bad)"),
    ]
    rating = forms.ChoiceField(choices=RATING_CHOICES, widget=forms.Select())

    class Meta:
        model = Review
        fields = ("rating", "comment")