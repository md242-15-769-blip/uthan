from bson import ObjectId
from bson.errors import InvalidId
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from .forms import OrderForm, ProductForm
from .models import Order, Product, Review


def _validate_object_id(pk):
    try:
        return ObjectId(pk)
    except (InvalidId, TypeError):
        raise Http404("Invalid ID")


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
    obj_id = _validate_object_id(pk)
    product = get_object_or_404(Product, pk=obj_id)

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "রিভিউ দেওয়ার জন্য আগে লগইন করুন।")
            return redirect("login")

        try:
            rating = int(request.POST.get("rating", 5))
        except (TypeError, ValueError):
            rating = 0

        comment = request.POST.get("comment", "").strip()

        if comment and 1 <= rating <= 5:
            Review.objects.create(
                product=product,
                user=request.user,
                rating=rating,
                comment=comment,
            )
            messages.success(request, "আপনার মূল্যবান রিভিউ সফলভাবে যুক্ত হয়েছে!")
            return redirect("product_detail", pk=product.pk)
        else:
            messages.error(request, "সঠিক রেটিং (১–৫) ও মন্তব্য প্রদান করুন।")

    return render(request, "product_detail.html", {"product": product})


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
    obj_id = _validate_object_id(pk)
    product = get_object_or_404(Product, pk=obj_id, seller=request.user)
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
    obj_id = _validate_object_id(pk)
    product = get_object_or_404(Product, pk=obj_id, seller=request.user)
    if request.method == "POST":
        product.delete()
    return redirect("my_products")


@login_required
def place_order(request, pk):
    obj_id = _validate_object_id(pk)
    product = get_object_or_404(Product, pk=obj_id)
    if product.seller == request.user:
        return redirect("product_detail", pk=pk)

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if order.quantity <= 0:
                form.add_error("quantity", "Quantity must be at least 1.")
            elif order.quantity > product.stock or product.stock == 0:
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
    obj_id = _validate_object_id(pk)
    order = get_object_or_404(Order, pk=obj_id, product__seller=request.user)
    if request.method == "POST":
        new_status = request.POST.get("status")
        valid_statuses = dict(Order.STATUS_CHOICES).keys()
        if new_status in valid_statuses:
            if new_status == "CANCELLED" and order.status != "CANCELLED":
                order.product.stock += order.quantity
                order.product.save()
            elif order.status == "CANCELLED" and new_status != "CANCELLED":
                if order.product.stock >= order.quantity:
                    order.product.stock -= order.quantity
                    order.product.save()
                else:
                    messages.error(request, "পর্যাপ্ত স্টক না থাকায় অর্ডারটি পুনরায় চালু করা সম্ভব নয়।")
                    return redirect("my_orders")
            order.status = new_status
            order.save()
    return redirect("my_orders")