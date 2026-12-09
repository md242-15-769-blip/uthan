from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import OrderForm, ProductForm
from .models import Order, Product

from django.db.models import Avg, Q
from .forms import OrderForm, ProductForm, ReviewForm
from .models import Order, Product, Review


def home(request):
    query = request.GET.get("q", "")
    category = request.GET.get("category", "")
    district = request.GET.get("district", "")

    products = Product.objects.all().order_by("-created_at")

    if query:
        products = products.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category:
        products = products.filter(category=category)
    if district:
        products = products.filter(district__icontains=district)

    return render(
        request,
        "home.html",
        {
            "products": products,
            "categories": Product.CATEGORY_CHOICES,
            "query": query,
            "selected_category": category,
            "selected_district": district,
        },
    )


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.all().order_by("-created_at")
    avg_rating = reviews.aggregate(avg=Avg("rating"))["avg"]

    if request.method == "POST" and request.user.is_authenticated:
        if product.seller != request.user:
            form = ReviewForm(request.POST)
            if form.is_valid():
                Review.objects.update_or_create(
                    product=product,
                    user=request.user,
                    defaults={
                        "rating": int(form.cleaned_data["rating"]),
                        "comment": form.cleaned_data["comment"],
                    },
                )
                return redirect("product_detail", pk=pk)
    else:
        form = ReviewForm()

    return render(
        request,
        "product_detail.html",
        {
            "product": product,
            "reviews": reviews,
            "avg_rating": avg_rating,
            "review_form": form,
        },
    )

@login_required
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            return redirect("home")
    else:
        form = ProductForm()
    return render(request, "add_product.html", {"form": form})


@login_required
def my_products(request):
    products = Product.objects.filter(seller=request.user)
    return render(request, "my_products.html", {"products": products})


@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect("my_products")
    else:
        form = ProductForm(instance=product)
    return render(request, "add_product.html", {"form": form, "editing": True})


@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    if request.method == "POST":
        product.delete()
    return redirect("my_products")


@login_required
def place_order(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.seller == request.user:
        return redirect("product_detail", pk=pk)

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if order.quantity > product.stock or product.stock == 0:
                form.add_error("quantity", f"Only {product.stock} items available in stock.")
            else:
                order.product = product
                order.buyer = request.user
                order.total_price = product.price * order.quantity
                order.save()

                product.stock -= order.quantity
                product.save()
                return redirect("my_orders")
    else:
        form = OrderForm(initial={"phone": getattr(request.user, "phone", "")})
    return render(request, "place_order.html", {"form": form, "product": product})


@login_required
def my_orders(request):
    buying_orders = Order.objects.filter(buyer=request.user).order_by("-created_at")
    selling_orders = Order.objects.filter(product__seller=request.user).order_by("-created_at")
    return render(
        request,
        "my_orders.html",
        {"buying_orders": buying_orders, "selling_orders": selling_orders},
    )


@login_required
def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk, product__seller=request.user)
    if request.method == "POST":
        new_status = request.POST.get("status")
        valid_statuses = dict(Order.STATUS_CHOICES).keys()
        if new_status in valid_statuses:
            if new_status == "CANCELLED" and order.status != "CANCELLED":
                order.product.stock += order.quantity
                order.product.save()
            order.status = new_status
            order.save()
    return redirect("my_orders")